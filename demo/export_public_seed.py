"""Export a bounded, public-source-only demo seed. Never exports private documents or deals."""
import json,re
from pathlib import Path
from urllib.parse import urlparse
import psycopg
from psycopg.rows import dict_row
BASE=Path(__file__).resolve().parent
with psycopg.connect('postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v',row_factory=dict_row) as c:
    clauses=c.execute("""select m.canonical_id,m.field,m.polarity,m.value_term,m.value_min,m.value_max,m.value_text,m.slot,m.state,m.as_of,m.confidence,m.source_kind,m.evidence_quote,m.evidence_url from kb.mandate_clause_current m where m.source_kind='stated_mandate' and m.extractor like '%:web' and m.evidence_url like 'https://%' and m.evidence_quote is not null and m.field<>'exclusion'""").fetchall()
    # Only published mandate text; no email addresses or telephone contact strings.
    clauses=[x for x in clauses if '@' not in x['evidence_quote'] and not re.search(r'(?:\+\d[\d ()-]{8,}\d)',x['evidence_quote']) and urlparse(x['evidence_url']).hostname not in ('docs.google.com','drive.google.com','notion.so')]
    counts={}
    for x in clauses: counts[x['canonical_id']]=counts.get(x['canonical_id'],0)+1
    ids=sorted(counts,key=lambda x:(-counts[x],x))[:36]
    providers=c.execute("select canonical_id,name,category,home_market,is_global,website from gaia.provider where canonical_id=any(%s) order by name",(ids,)).fetchall()
    mapping={p['canonical_id']:f'DEMO-{i+1:03d}' for i,p in enumerate(providers)}
    for p in providers: p['canonical_id']=mapping[p['canonical_id']]
    clauses=[{**x,'canonical_id':mapping[x['canonical_id']]} for x in clauses if x['canonical_id'] in mapping]
    tables={t:c.execute('select * from '+t).fetchall() for t in ['kb.vocab_term','kb.vocab_ancestor']}
seed={'notice':'Public-source demonstration subset; extracted clauses are not human validated. No private deal rooms, contacts, historical deals, registry notes, or evaluation data.', 'providers':providers,'clauses':clauses,**tables}
(BASE/'public_seed.json').write_text(json.dumps(seed,default=str,ensure_ascii=False,indent=2)+'\n')
print(len(providers),'providers;',len(clauses),'published mandate clauses')
