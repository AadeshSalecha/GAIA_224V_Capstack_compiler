import json,os
from pathlib import Path
import psycopg
from psycopg import sql
p=Path(__file__).resolve().parent
seed=json.loads((p/'public_seed.json').read_text())
with psycopg.connect(os.environ['LOCAL_DB_URL']) as c:
 if c.execute("select to_regclass('gaia.provider')").fetchone()[0]: raise RuntimeError('Refusing to seed an existing database')
 c.execute((p.parent/'db/schema.sql').read_text())
 for table in ['kb.vocab_term','kb.vocab_ancestor']:
  for r in seed[table]:
   if table=='kb.vocab_term': r={**r,'gaia_label_id':None,'notes':None}
   c.execute(sql.SQL('insert into {} ({}) values ({})').format(sql.SQL(table),sql.SQL(',').join(map(sql.Identifier,r)),sql.SQL(',').join(sql.Placeholder() for _ in r)),list(r.values()))
 sid=c.execute("insert into gaia.snapshot (taken_at,source,notes) values (now(),'public-demo-subset',%s) returning snapshot_id",(seed['notice'],)).fetchone()[0]
 for r in seed['providers']:
  c.execute('''insert into gaia.provider (canonical_id,name,category,home_market,is_global,website,scope_reason,captured_at,snapshot_id) values (%s,%s,%s,%s,%s,%s,'curated_new',now(),%s)''',(*[r[k] for k in ['canonical_id','name','category','home_market','is_global','website']],sid))
  c.execute("insert into gaia.provider_id_map values (%s,%s,'self',null,null)",(r['canonical_id'],r['canonical_id']))
 for r in seed['clauses']:
  c.execute(sql.SQL("insert into kb.mandate_clause ({},captured_at,extractor) values ({},now(),'demo:published-mandate')").format(sql.SQL(',').join(map(sql.Identifier,r)),sql.SQL(',').join(sql.Placeholder() for _ in r)),list(r.values()))
 print('Public demo database seeded.')
