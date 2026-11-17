import json,urllib.request,urllib.error,sys
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8080'
def post(path,obj):
 r=urllib.request.Request(base+path,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0 (compatible; GAIA-demo-smoke-test)'})
 try:
  with urllib.request.urlopen(r,timeout=60) as response:return response.status,json.load(response)
 except urllib.error.HTTPError as e:return e.code,e.read().decode()
status,result=post('/api/match',{'deal':{'name':'Test','country':'geo:vietnam','sectors':['sector:power_ci_solar'],'slots':[{'instrument':'instr:senior_debt','amount_usd':12000000,'tenor_years':7}]}})
assert status==200,(status,result)
assert len(result['slots'][0]['results'])==36
assert not any(r['verdict']=='ineligible' for r in result['slots'][0]['results'])
assert post('/api/validate',{'clause_id':1,'validated_by':'test'})[0]==404
assert post('/api/match',{'deal':{'slots':[{'instrument':'instr:equity','amount_usd':-5}]}})[0]==422
assert post('/api/match',{'deal':{'country':'unknown','slots':[{'instrument':'instr:equity'}]}})[0]==400
print('Live matching, missing-evidence behavior, disabled validation and input validation passed.')
