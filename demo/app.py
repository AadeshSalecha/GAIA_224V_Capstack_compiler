"""Public demo adapter. Real matching code; structured intake; rollback every request."""
import json,threading,os
from pathlib import Path
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,ConfigDict
from capstack import pipeline,verdict
from capstack.db import connect
P=Path(__file__).resolve().parent
app=FastAPI(title='Capital-stack compiler demo',docs_url=None,redoc_url=None,openapi_url=None)
app.mount('/static',StaticFiles(directory=P/'static'),name='static')
lock=threading.Lock()
INTERNAL=os.getenv('GAIA_INTERNAL')=='1'
class Slot(BaseModel):
 model_config=ConfigDict(extra='forbid')
 instrument:str
 amount_usd:float|None=Field(None,gt=0,le=1e10)
 tenor_years:float|None=Field(None,gt=0,le=50)
 currency:str|None=None
class Deal(BaseModel):
 model_config=ConfigDict(extra='forbid')
 name:str=Field(default='Demo deal',max_length=120)
 country:str|None=None
 sectors:list[str]=Field(default_factory=list,max_length=3)
 slots:list[Slot]=Field(min_length=1,max_length=3)
class Match(BaseModel):
 model_config=ConfigDict(extra='forbid')
 deal:Deal
 weights:dict[str,float]|None=None
@app.middleware('http')
async def protect(request:Request,call_next):
 if int(request.headers.get('content-length','0'))>16000: return __import__('fastapi').responses.JSONResponse({'detail':'Request too large'},status_code=413)
 response=await call_next(request)
 response.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Cache-Control':'no-store'})
 return response
@app.get('/')
def index():return FileResponse(P/'static/index.html')
@app.get('/api/health')
def health():
 with connect() as c:
  n,k=c.execute('select (select count(*) from gaia.provider),(select count(*) from kb.mandate_clause)').fetchone()
 return {'ok':True,'providers':n,'clauses':k,'mode':'internal-evaluated-database' if INTERNAL else 'public-evidence-subset','weights':verdict.field_weights()}
@app.get('/api/options')
def options():
 with connect() as c:
  rows=c.execute("select term_id,label,kind from kb.vocab_term where kind in ('geography','sector','instrument','currency') order by label").fetchall()
 return {k:[{'value':t,'label':l} for t,l,kind in rows if kind==k] for k in ['geography','sector','instrument','currency']}
@app.post('/api/match')
def match(req:Match):
 if not lock.acquire(blocking=False):raise HTTPException(429,'Another match is running. Try again in a moment.')
 try:
  result=pipeline.run(deal=req.deal.model_dump(exclude_none=True),llm_explain=False,top_k=300 if INTERNAL else 36,commit=False,config={'weights':req.weights} if req.weights else {})
  result['demo_notice']=('Internal live SQL/Z3 run on the evaluated provider database. Requests are rolled back; validation and editing are disabled.' if INTERNAL else 'Live SQL/Z3 run on a public-evidence subset. Unknown fields remain assumptions. No human validations are applied.')
  return json.loads(json.dumps(result,default=str))
 except ValueError as e:raise HTTPException(400,str(e))
 finally:lock.release()
