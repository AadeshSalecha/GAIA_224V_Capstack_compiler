"""Local web app. Run: .venv/bin/uvicorn capstack.app:app --port 8000   then open http://localhost:8000"""
import json, os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from .db import connect, ROOT, Vocab
from . import pipeline, verdict

app = FastAPI(title="Capital-stack compiler")


def _save_validations(conn):
    import sys
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import validations
    validations.save(conn)


class MatchRequest(BaseModel):
    brief: str
    llm_explain: bool = True
    show: int = 300         # the page re-ranks in the browser when weights change, so it needs every judged provider
    weights: dict[str, float] | None = None


class ValidateRequest(BaseModel):
    clause_id: int
    validated_by: str
    valid: bool = True


@app.get("/")
def index():
    return FileResponse(os.path.join(ROOT, "web", "index.html"))


@app.get("/api/demo")
def demo():
    """A saved /api/match response, for screenshots: open /?demo=1 (add &open=0 to expand the first row, &weights=1
    to open the weights panel). Create it with scripts/make_screenshots.sh."""
    path = os.path.join(ROOT, "data", "private", "demo_run.json")
    if not os.path.exists(path):
        raise HTTPException(404, "No saved demo run.")
    return FileResponse(path, media_type="application/json")


@app.get("/api/health")
def health():
    with connect() as c:
        n, k = c.execute("select (select count(*) from gaia.provider where is_capital_provider), "
                         "(select count(*) from kb.mandate_clause_current)").fetchone()
        snap = c.execute("select taken_at from gaia.snapshot order by snapshot_id desc limit 1").fetchone()
    return {"providers": n, "clauses": k, "snapshot": str(snap[0]) if snap else None,
            "llm": bool(os.environ.get("ANTHROPIC_API_KEY")), "weights": verdict.field_weights()}


@app.post("/api/match")
def match(req: MatchRequest):
    if not req.brief.strip():
        raise HTTPException(400, "Paste a deal brief first.")
    try:
        res = pipeline.run(brief=req.brief, llm_explain=req.llm_explain,
                           config={"weights": req.weights} if req.weights else None)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"{type(e).__name__}: {e}")
    for s in res["slots"]:
        s["results"] = s["results"][:req.show]
    return json.loads(json.dumps(res, default=str))


@app.get("/api/provider/{canonical_id}")
def provider(canonical_id: str):
    with connect() as c:
        cur = c.cursor()
        row = cur.execute("""select p.canonical_id, p.name, p.category, p.home_market, p.is_global, p.website, p.description,
                                    p.mandate_text, p.in_focus_cohort, p.merged_from
                             from gaia.provider p join gaia.provider_id_map m on m.canonical_id = p.canonical_id
                             where m.source_canonical_id = %s""", (canonical_id,)).fetchone()
        if not row:
            raise HTTPException(404, "No such provider.")
        cols = ["canonical_id", "name", "category", "home_market", "is_global", "website", "description", "mandate_text",
                "in_focus_cohort", "merged_from"]
        out = dict(zip(cols, row))
        vocab = Vocab(cur)
        ccols = ["clause_id", "field", "polarity", "value_term", "value_min", "value_max", "value_text", "slot", "state",
                 "as_of", "confidence", "source_kind", "evidence_quote", "evidence_url", "validated_by", "validated_at"]
        out["clauses"] = [dict(zip(ccols, r)) for r in cur.execute(
            f"select {', '.join(ccols)} from kb.mandate_clause_current where canonical_id = %s order by field, polarity desc, confidence",
            (out["canonical_id"],)).fetchall()]
        for cl in out["clauses"]:
            cl["label"] = vocab.name(cl["value_term"]) if cl["value_term"] else None
        out["aliases"] = [r[0] for r in cur.execute("select alias from gaia.provider_alias where canonical_id = %s", (out["canonical_id"],)).fetchall()]
    return json.loads(json.dumps(out, default=str))


@app.post("/api/validate")
def validate(req: ValidateRequest):
    """A human confirms (or un-confirms) a clause. Only validated `only` / `excludes` clauses can eliminate a provider."""
    if not req.validated_by.strip():
        raise HTTPException(400, "Give your initials.")
    with connect() as c:
        if req.valid:
            n = c.execute("update kb.mandate_clause set validated_by = %s, validated_at = now() where clause_id = %s",
                          ("human:" + req.validated_by.strip(), req.clause_id)).rowcount
        else:
            n = c.execute("update kb.mandate_clause set validated_by = null, validated_at = null where clause_id = %s",
                          (req.clause_id,)).rowcount
        if not n:
            raise HTTPException(404, "No such clause.")
        _save_validations(c)      # also kept in data/curation/validations.csv, so a rebuild does not lose it
    return {"ok": True}
