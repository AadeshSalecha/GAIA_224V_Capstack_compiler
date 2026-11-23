"""Service-only document/intake/matching compute; browser auth lives at the edge.

This service never receives raw SQL, user-selected data connections, or model tools.
It has no persistent opportunity store: app state belongs to private R2/D1.
"""
from __future__ import annotations

import hmac
import json
import logging
import os
from pathlib import Path
import threading
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from analyst.documents import DocumentError, MAX_UPLOAD_BYTES, extract_documents
from analyst.intake import IntakeContextError, build_prompt, validate_intake
from analyst.models import Intake
from analyst.knowledge import KnowledgeUnavailable
from analyst.matching import match_live

ROOT = Path(__file__).resolve().parent
VOCAB = json.loads((ROOT / 'vocabulary.json').read_text())
MAX_JSON_BYTES = 16 * 1024 * 1024
COMPUTE_TOKEN = os.environ.get('COMPUTE_SHARED_TOKEN', '')
REQUIRE_AUTH = os.environ.get('ANALYST_REQUIRE_COMPUTE_AUTH', '1') == '1'
_compute_lock = threading.Lock()
log = logging.getLogger('gaia.analyst.compute')
app = FastAPI(title='GAIA analyst private compute', docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware('http')
async def service_guard(request: Request, call_next):
    supplied = request.headers.get('X-Compute-Token', '')
    if (REQUIRE_AUTH and not COMPUTE_TOKEN) or (COMPUTE_TOKEN and not hmac.compare_digest(supplied, COMPUTE_TOKEN)):
        return JSONResponse({'detail': 'Unauthorized compute request.'}, status_code=401, headers={'Cache-Control': 'no-store'})
    # Enforce the actual stream size rather than trusting Content-Length.
    limit = MAX_UPLOAD_BYTES if request.url.path == '/compute/extract' else MAX_JSON_BYTES
    content_length = request.headers.get('content-length')
    if content_length:
        try:
            if int(content_length) > limit:
                return JSONResponse({'detail': 'Request exceeds the compute size limit.'}, status_code=413)
        except ValueError:
            return JSONResponse({'detail': 'Invalid Content-Length.'}, status_code=400)
    total = 0
    chunks = []
    async for chunk in request.stream():
        total += len(chunk)
        if total > limit:
            return JSONResponse({'detail': 'Request exceeds the compute size limit.'}, status_code=413)
        chunks.append(chunk)
    request._body = b''.join(chunks)
    response = await call_next(request)
    response.headers.update({'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'})
    return response


class StrictRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')


class IntakeRequest(StrictRequest):
    documents: list[dict[str, Any]] = Field(default_factory=list, max_length=100)
    analyst_messages: list[dict[str, Any]] = Field(default_factory=list, max_length=80)
    previous_intake: dict[str, Any] | None = None


class ValidateRequest(IntakeRequest):
    model_output: dict[str, Any] | str


class MatchRequest(StrictRequest):
    deal: dict[str, Any]
    weights: dict[str, float] | None = None
    force_refresh: bool = False


@app.get('/compute/health')
def health():
    return {
        'ready': True,
        'knowledge_configured': bool(os.environ.get('SUPABASE_READONLY_DB_URL')),
        'knowledge': {
            'source': 'supabase', 'project_id': 'mpraefffesshegofgfbr',
            'status': 'configured_not_yet_checked' if os.environ.get('SUPABASE_READONLY_DB_URL') else 'not_configured',
            'diagnostic': None if os.environ.get('SUPABASE_READONLY_DB_URL') else 'Configure a dedicated SELECT-only SUPABASE_READONLY_DB_URL for live GAIA knowledge.',
        },
        'vocab': VOCAB,
        'taxonomy_source': 'GAIA Supabase kb.vocab_term export, 2026-11-23; live table compatibility checked at match time',
        'capabilities': {'pdf': True, 'docx': True, 'xlsx': True, 'zip': True, 'image_ocr': bool(__import__('shutil').which('tesseract'))},
        'upload_limits': {'file_bytes': MAX_UPLOAD_BYTES, 'json_bytes': MAX_JSON_BYTES},
    }


@app.post('/compute/extract')
async def extract(request: Request, filename: str):
    # CPU-heavy parsing runs outside the event loop; model calls never occur here.
    from starlette.concurrency import run_in_threadpool
    body = await request.body()
    if not body:
        raise HTTPException(400, 'Upload a non-empty document.')
    try:
        docs = await run_in_threadpool(extract_documents, filename, body)
    except DocumentError as exc:
        raise HTTPException(400, str(exc)) from None
    except Exception:
        log.warning('document_extraction_failed')
        raise HTTPException(422, 'The document could not be extracted safely. Try a text PDF, DOCX, XLSX, or plain-text file.') from None
    return {'documents': docs}


@app.post('/compute/intake/prompt')
def intake_prompt(req: IntakeRequest):
    try:
        messages = build_prompt(req.documents, req.analyst_messages, VOCAB, previous_intake=req.previous_intake)
    except IntakeContextError as exc:
        raise HTTPException(422, str(exc)) from None
    except (ValueError, KeyError, TypeError):
        raise HTTPException(422, 'The extracted sources or analyst answers are invalid.') from None
    return {'messages': messages, 'schema': Intake.model_json_schema()}


@app.post('/compute/intake/validate')
def intake_validate(req: ValidateRequest):
    try:
        result = validate_intake(req.model_output, req.documents, req.analyst_messages, VOCAB, previous_intake=req.previous_intake)
        # Preserve context omissions even when the model does not mention them.
        prompt = build_prompt(req.documents, req.analyst_messages, VOCAB, previous_intake=req.previous_intake)
        context = json.loads(prompt[-1]['content'])
        omitted = sum(row['omitted_blocks'] for row in context['omitted_source_blocks'])
        if omitted:
            result['warnings'] = result.get('warnings', [])[:59] + [f'Model context omitted {omitted} whole source blocks to fit its size budget. Open the source documents to inspect the remaining material.']
        return result
    except IntakeContextError as exc:
        raise HTTPException(422, str(exc)) from None
    except (ValidationError, ValueError, KeyError, TypeError):
        raise HTTPException(422, 'The intake response could not be evidence-validated. Please retry synthesis or review the source documents.') from None


@app.post('/compute/match')
def match(req: MatchRequest):
    if not _compute_lock.acquire(blocking=False):
        raise HTTPException(429, 'The matching engine is busy. The job can retry shortly.')
    try:
        # Connections, source schemas and local scratch ownership are all server-side.
        result = match_live(req.deal, req.weights, force_refresh=req.force_refresh)
        return json.loads(json.dumps(result, default=str))
    except KnowledgeUnavailable as exc:
        raise HTTPException(503, str(exc)) from None
    except (ValueError, ValidationError):
        raise HTTPException(422, 'The confirmed intake contains unsupported vocabulary or invalid financing values.') from None
    except Exception as exc:
        # Driver exception text may contain connection or opportunity details.
        log.error('matching_failed kind=%s', type(exc).__name__)
        raise HTTPException(500, 'The matching run failed. Its scratch transaction was rolled back; retry or inspect server logs.') from None
    finally:
        _compute_lock.release()
