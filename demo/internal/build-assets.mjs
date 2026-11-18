import fs from 'node:fs/promises';
const root=new URL('../',import.meta.url),assets={};
for(const [route,name,mime]of [['/','index.html','text/html; charset=utf-8'],['/static/style.css','style.css','text/css; charset=utf-8'],['/static/app.js','app.js','application/javascript; charset=utf-8']]) {
  let text=await fs.readFile(new URL('static/'+name,root),'utf8');
  if(name==='index.html') text=text
    .replace('Capital-stack compiler · CS224V demo','GAIA capital stack · Internal workspace')
    .replace('CS224V · RESEARCH DEMO','INTERNAL · READ-ONLY')
    .replace('<div class="tag">INTERNAL · READ-ONLY</div>','<div class="tag">INTERNAL · READ-ONLY · <a href="/cdn-cgi/access/logout">Sign out</a></div>')
    .replace('This is a research prototype in development. Illustrative deals and a limited public-evidence subset demonstrate the workflow; they are not financing offers, current appetite, or investment advice. The full research evaluation uses a separate, larger dataset.','Authenticated internal workspace on the evaluated GAIA database. Illustrative examples are starting points; edit the fields to screen your own financing structures. These results are not financing commitments or investment advice. Human validation and database editing are disabled.')
    .replace('Live pipeline. Public evidence.','Live pipeline. Private workspace.')
    .replace('WHAT THIS DEMO SHOWS','INTERNAL WORKSPACE')
    .replace('CAPITAL-STACK COMPILER / CS224V','CAPITAL-STACK COMPILER / INTERNAL');
  if(name==='app.js') text=text
    .replace('This demo contains ${h.providers} institutions and ${h.clauses} clauses extracted from published mandate sources. It excludes private deal rooms, personal contacts, historical deal records, and grading data. None of its restrictions have been human-validated.','Internal matching uses the evaluated GAIA database: ${h.providers} provider records and ${h.clauses} mandate clauses. Matches are rolled back. This interface exposes no contact tables, raw document downloads, validation or editing controls.');
  assets[route]=[text,mime];
}
await fs.writeFile(new URL('internal/assets.mjs',root),'export default '+JSON.stringify(assets)+';\n');
