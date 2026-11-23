"""Bounded document extraction. Uploaded content is data, never executable instructions.

No macros, formulas, document links, embedded scripts or external XML entities are run.
Numbers in DOCX/XLSX pages are logical blocks; ``location`` is the citation label.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import mimetypes
import os
from pathlib import PurePosixPath, Path
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile
from xml.etree import ElementTree

MAX_UPLOAD_BYTES = 40 * 1024 * 1024
MAX_EXPANDED_BYTES = 120 * 1024 * 1024
MAX_ARCHIVE_FILES = 100
MAX_COMPRESSION_RATIO = 120
MAX_TEXT_CHARS = 800_000
MAX_PAGES = 250
MAX_XLSX_CELLS = 100_000
MAX_IMAGE_PIXELS = 24_000_000
MAX_TOTAL_TEXT_CHARS = 1_500_000
MAX_TOTAL_SOURCE_BLOCKS = 10_000
MAX_EXTRACTED_JSON_BYTES = 8 * 1024 * 1024
SUPPORTED = {'.pdf', '.docx', '.xlsx', '.txt', '.md', '.csv', '.jpg', '.jpeg', '.png'}
_CREDENTIAL = re.compile(r'\b(?:password|passwd|api[ _-]?key|secret[ _-]?(?:key|token)?|private[ _-]?key|access[ _-]?token|refresh[ _-]?token|login|log[ -]?in|username|credentials?)\b', re.I)
_CONTACT = re.compile(r'^\s*(?:contacts?|e-?mail|tel(?:ephone)?|mobile|whatsapp|decision[ -]?maker)\s*[:|]', re.I)
_EMAIL = re.compile(r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b', re.I)
_URL_SECRET = re.compile(r'(https?://)[^\s/@:]+:[^\s/@]+@|([?&](?:token|password|secret|api_key|access_token)=)[^\s&]+', re.I)


class DocumentError(ValueError):
    """A safe, user-facing ingestion error without leaked document contents."""


def normalize_text(value: str) -> str:
    return re.sub(r'\s+', ' ', str(value).replace('\u00a0', ' ')).strip()


def _safe_name(name: str) -> str:
    if not isinstance(name, str) or '\x00' in name or len(name) > 500:
        raise DocumentError('Invalid document filename.')
    name = name.replace('\\', '/')
    p = PurePosixPath(name)
    if p.is_absolute() or any(x == '..' for x in p.parts) or re.match(r'^[A-Za-z]:', name):
        raise DocumentError('Archive contains an unsafe path.')
    return str(p)


def _hidden(name: str) -> bool:
    return any(x.startswith('.') or x == '__MACOSX' for x in PurePosixPath(name).parts) or PurePosixPath(name).name.lower() == 'desktop.ini'


def _redact(text: str) -> tuple[str, bool]:
    """Exclude credential/contact rows before model context, retaining the rest verbatim."""
    changed = False
    lines = []
    for line in str(text).splitlines():
        if _CREDENTIAL.search(line) or _CONTACT.search(line):
            lines.append('[REDACTED: credential or contact row]')
            changed = True
            continue
        clean, n = _EMAIL.subn('[REDACTED: email]', line)
        clean, m = _URL_SECRET.subn('[REDACTED: URL credential]', clean)
        changed = changed or bool(n or m)
        lines.append(clean)
    return '\n'.join(lines), changed


def _inspect_zip(data: bytes, *, office=False) -> zipfile.ZipFile:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        members = z.infolist()
    except (zipfile.BadZipFile, OSError):
        raise DocumentError('The uploaded archive or Office document is invalid.') from None
    max_files = 1200 if office else MAX_ARCHIVE_FILES
    if len(members) > max_files:
        z.close()
        raise DocumentError('The archive contains too many files.')
    total = 0
    for member in members:
        _safe_name(member.filename)
        if stat.S_ISLNK(member.external_attr >> 16):
            z.close()
            raise DocumentError('Archive symbolic links are not supported.')
        if member.flag_bits & 1:
            z.close()
            raise DocumentError('Encrypted archives are not supported.')
        total += member.file_size
        if total > MAX_EXPANDED_BYTES or member.file_size > MAX_UPLOAD_BYTES:
            z.close()
            raise DocumentError('The archive exceeds the expanded-size limit.')
        if member.file_size > 1024 and member.file_size / max(member.compress_size, 1) > MAX_COMPRESSION_RATIO:
            z.close()
            raise DocumentError('The archive compression ratio exceeds the safety limit.')
        if office and member.filename.lower().endswith(('.xml', '.rels')):
            if member.file_size > 16 * 1024 * 1024:
                z.close()
                raise DocumentError('The Office document contains an oversized XML part.')
            xml = z.read(member)
            if b'<!DOCTYPE' in xml.upper() or b'<!ENTITY' in xml.upper():
                z.close()
                raise DocumentError('External XML entities are not supported.')
    return z


def _ocr_image(data: bytes) -> tuple[str, list[str]]:
    if not shutil.which('tesseract'):
        return '', ['Image-only attachment: OCR is unavailable. It has not contributed facts to the intake.']
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as image:
            if image.width * image.height > MAX_IMAGE_PIXELS:
                return '', ['Image exceeds the OCR pixel limit. Upload a smaller image or a text document.']
            image.verify()
        with tempfile.TemporaryDirectory(prefix='gaia-ocr-') as directory:
            source = Path(directory) / 'source-image'
            source.write_bytes(data)
            result = subprocess.run(
                ['tesseract', str(source), 'stdout', '-l', 'eng', '--psm', '6'],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=20,
                check=False, env={**os.environ, 'OMP_THREAD_LIMIT': '1'},
            )
            if result.returncode:
                return '', ['OCR could not read this image. No image facts were extracted.']
            text = result.stdout.decode('utf-8', errors='replace')[:MAX_TEXT_CHARS]
            return text, ['OCR text may contain recognition errors; verify financial amounts against the image.']
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return '', ['OCR could not finish safely. No image facts were extracted.']


def _pdf(data: bytes) -> tuple[list[dict], list[str]]:
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data), strict=False)
        if reader.is_encrypted:
            raise DocumentError('Password-protected PDFs are not supported. Upload an unencrypted copy.')
        if len(reader.pages) > MAX_PAGES:
            raise DocumentError(f'PDFs are limited to {MAX_PAGES} pages per file.')
        pages, warnings = [], []
        empty = []
        count = 0
        for i, page in enumerate(reader.pages, 1):
            text = page.extract_text() or ''
            count += len(text)
            if count > MAX_TEXT_CHARS:
                raise DocumentError('The document exceeds the extracted-text limit.')
            if not text.strip():
                empty.append(i)
            pages.append({'number': i, 'location': f'Page {i}', 'text': text, 'extraction': 'text'})
        if empty:
            warnings.append('Some PDF pages have no extractable text; scanned pages require OCR and have not contributed facts.')
        return pages, warnings
    except DocumentError:
        raise
    except Exception:
        raise DocumentError('The PDF could not be parsed safely.') from None


def _docx(data: bytes) -> tuple[list[dict], list[str]]:
    with _inspect_zip(data, office=True) as z:
        has_images = any(x.startswith('word/media/') for x in z.namelist())
    try:
        from docx import Document
        from docx.table import Table
        from docx.text.paragraph import Paragraph
        doc = Document(io.BytesIO(data))
        pages = []
        paragraph, table = 0, 0
        for block in doc.iter_inner_content():
            if isinstance(block, Paragraph):
                paragraph += 1
                if block.text.strip():
                    pages.append({'number': len(pages) + 1, 'location': f'Paragraph {paragraph}', 'text': block.text, 'extraction': 'text'})
            elif isinstance(block, Table):
                table += 1
                for row_no, row in enumerate(block.rows, 1):
                    text = ' | '.join(cell.text for cell in row.cells)
                    if text.strip(' |'):
                        pages.append({'number': len(pages) + 1, 'location': f'Table {table}, row {row_no}', 'text': text, 'extraction': 'text'})
        warnings = ['DOCX citations use paragraph/table locations, not physical page numbers.']
        if has_images:
            warnings.append('Embedded Word images were not OCR processed; only paragraphs and tables contributed text.')
        return pages, warnings
    except DocumentError:
        raise
    except Exception:
        raise DocumentError('The Word document could not be parsed safely. Use a valid .docx file.') from None


def _cell(value) -> str:
    if isinstance(value, (dt.datetime, dt.date)):
        return value.isoformat()
    if isinstance(value, float):
        return format(value, '.12g')
    return str(value)


def _xlsx(data: bytes) -> tuple[list[dict], list[str]]:
    with _inspect_zip(data, office=True) as archive:
        # Budget real cell nodes before openpyxl allocates its workbook graph.
        # Declared dimensions are not a safe proxy: a formatted blank last row
        # is common in legitimate financial models.
        cells = 0
        for member in archive.infolist():
            if not (member.filename.startswith('xl/worksheets/') and member.filename.endswith('.xml')):
                continue
            try:
                with archive.open(member) as xml:
                    for _, node in ElementTree.iterparse(xml, events=('end',)):
                        if node.tag.rsplit('}', 1)[-1] == 'c':
                            cells += 1
                            if cells > MAX_XLSX_CELLS:
                                raise DocumentError('The spreadsheet exceeds the stored-cell limit.')
                        node.clear()
            except ElementTree.ParseError:
                raise DocumentError('The spreadsheet contains invalid XML.') from None
    try:
        from openpyxl import load_workbook
        from openpyxl.utils import get_column_letter
        values = load_workbook(io.BytesIO(data), read_only=False, data_only=True, keep_links=False)
        formulas = load_workbook(io.BytesIO(data), read_only=False, data_only=False, keep_links=False)
        pages, count, uncached = [], 0, 0
        warnings = ['Spreadsheet formulas and macros are never executed. Only stored/cached values are read.']
        for sheet in values.worksheets:
            if sheet.sheet_state != 'visible':
                warnings.append('Hidden worksheets were excluded from intake context.')
                continue
            # XLSX dimensions often include a styled blank row at 1,048,576.
            # Inspect stored cells only, never materialize the rectangular range.
            stored = sheet._cells
            count += len(stored)
            if count > MAX_XLSX_CELLS:
                raise DocumentError('The spreadsheet exceeds the stored-cell limit.')
            rows = {}
            for (row_no, col_no), cell in sorted(stored.items()):
                formula_cell = formulas[sheet.title]._cells.get((row_no, col_no))
                if formula_cell is not None and formula_cell.data_type == 'f' and cell.value is None:
                    uncached += 1
                if cell.value is not None:
                    rows.setdefault(row_no, []).append(f'{get_column_letter(col_no)}: {_cell(cell.value)}')
            for row_no, bits in rows.items():
                pages.append({'number': len(pages) + 1, 'location': f"Sheet '{sheet.title}', row {row_no}", 'text': ' | '.join(bits), 'extraction': 'cached_spreadsheet'})
        values.close()
        formulas.close()
        if uncached:
            warnings.append(f'{uncached} formula cells had no stored result and were left unresolved.')
        return pages, list(dict.fromkeys(warnings))
    except DocumentError:
        raise
    except Exception:
        raise DocumentError('The spreadsheet could not be parsed safely. Use a valid .xlsx file.') from None


def _one(filename: str, data: bytes) -> dict:
    ext = PurePosixPath(filename).suffix.lower()
    if ext not in SUPPORTED:
        raise DocumentError('Unsupported document type. Use PDF, DOCX, XLSX, text, PNG or JPEG.')
    sha = hashlib.sha256(data).hexdigest()
    warnings = []
    if ext == '.pdf':
        pages, warnings = _pdf(data)
        kind = 'pdf'
    elif ext == '.docx':
        pages, warnings = _docx(data)
        kind = 'docx'
    elif ext == '.xlsx':
        pages, warnings = _xlsx(data)
        kind = 'xlsx'
    elif ext in {'.png', '.jpg', '.jpeg'}:
        text, warnings = _ocr_image(data)
        pages = [{'number': 1, 'location': 'Image OCR', 'text': text, 'extraction': 'ocr'}] if text.strip() else []
        kind = 'image'
    else:
        text = data.decode('utf-8-sig', errors='replace')
        if '\x00' in text:
            raise DocumentError('The text file appears to contain binary data.')
        pages = [{'number': 1, 'location': 'Text', 'text': text, 'extraction': 'text'}]
        kind = 'text'
    total, redacted = 0, False
    for page in pages:
        page['text'], changed = _redact(page['text'])
        redacted = redacted or changed
        total += len(page['text'])
    if total > MAX_TEXT_CHARS:
        raise DocumentError('The document exceeds the extracted-text limit.')
    if redacted:
        warnings.append('Credential/contact rows or email addresses were excluded from the extracted text and model context.')
    text = '\n\n'.join(p['text'] for p in pages)
    if not normalize_text(text):
        warnings.append('No usable text was extracted; this file has not contributed intake facts.')
    return {
        'id': 'doc_' + sha[:24], 'name': filename,
        'mime_type': mimetypes.guess_type(filename)[0] or 'application/octet-stream',
        'size_bytes': len(data), 'sha256': sha, 'kind': kind, 'pages': pages,
        'text': text, 'warnings': list(dict.fromkeys(warnings)),
        'text_sha256': hashlib.sha256(normalize_text(text).lower().encode()).hexdigest(),
    }


def extract_documents(filename: str, data: bytes) -> list[dict]:
    """Extract a file or a bounded data-room ZIP; never extract paths to disk.

    All supported records are retained. Text duplicates have ``duplicate_of`` and
    ``sources`` so the LLM sees one copy while source/download references survive.
    """
    filename = _safe_name(filename)
    if not isinstance(data, bytes) or not data:
        raise DocumentError('Upload a non-empty file.')
    if len(data) > MAX_UPLOAD_BYTES:
        raise DocumentError('Uploads are limited to 40 MiB each.')
    if PurePosixPath(filename).suffix.lower() == '.zip':
        docs, skipped, total_chars, total_blocks = [], 0, 0, 0
        with _inspect_zip(data) as archive:
            for member in archive.infolist():
                if member.is_dir() or _hidden(member.filename):
                    continue
                name = _safe_name(member.filename)
                suffix = PurePosixPath(name).suffix.lower()
                if suffix == '.zip':
                    raise DocumentError('Nested ZIP archives are not supported.')
                if suffix not in SUPPORTED:
                    skipped += 1
                    continue
                doc = _one(name, archive.read(member))
                total_chars += len(doc['text'])
                total_blocks += len(doc['pages'])
                if total_chars > MAX_TOTAL_TEXT_CHARS or total_blocks > MAX_TOTAL_SOURCE_BLOCKS:
                    raise DocumentError('The data room exceeds the extracted-text budget. Split it into smaller uploads or remove unnecessary files.')
                doc['archive_member'] = name
                doc['archive_name'] = filename
                docs.append(doc)
        if not docs:
            raise DocumentError('The ZIP contains no supported documents.')
        if skipped:
            docs[0]['warnings'].append(f'{skipped} unsupported archive entries were skipped.')
    else:
        docs = [_one(filename, data)]
        if len(docs[0]['pages']) > MAX_TOTAL_SOURCE_BLOCKS:
            raise DocumentError('The document contains too many source blocks. Split it into smaller files.')
    seen = {}
    for doc in docs:
        fingerprint = doc['text_sha256'] if normalize_text(doc['text']) else None
        if fingerprint and fingerprint in seen:
            source = seen[fingerprint]
            doc['duplicate_of'] = source['id']
            doc['warnings'].append('Duplicate extracted text: intake uses the first copy and retains both source references.')
            source.setdefault('sources', []).append({'document_id': doc['id'], 'name': doc['name']})
        elif fingerprint:
            seen[fingerprint] = doc
            doc['sources'] = [{'document_id': doc['id'], 'name': doc['name']}]
    # Budget the actual wire format, including duplicated pages/text, Unicode,
    # evidence locations and metadata before an edge Worker attempts JSON.parse.
    wire_bytes = 0
    for chunk in json.JSONEncoder(ensure_ascii=False).iterencode(docs):
        wire_bytes += len(chunk.encode('utf-8'))
        if wire_bytes > MAX_EXTRACTED_JSON_BYTES:
            raise DocumentError('The extracted response exceeds the safe processing budget. Split the data room into smaller uploads.')
    return docs
