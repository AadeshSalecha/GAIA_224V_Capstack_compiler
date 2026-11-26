/** Build only the internal workspace; the public demo is independent. */
import fs from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=new URL('./',import.meta.url),assets={};
for(const [route,name,mime] of [['/','index.html','text/html; charset=utf-8'],['/static/app.js','app.js','application/javascript; charset=utf-8'],['/static/style.css','style.css','text/css; charset=utf-8'],['/review','review.html','text/html; charset=utf-8'],['/static/review.js','review.js','application/javascript; charset=utf-8'],['/static/review.css','review.css','text/css; charset=utf-8']]){
  assets[route]=[await fs.readFile(new URL('web/'+name,root),'utf8'),mime];
}
await fs.writeFile(new URL('edge/assets.mjs',root),'export default '+JSON.stringify(assets)+';\n');
await fs.mkdir(new URL('dist/',root),{recursive:true});
execFileSync(fileURLToPath(new URL('../demo/node_modules/.bin/esbuild',root)),[fileURLToPath(new URL('edge/worker.mjs',root)),'--bundle','--minify','--format=esm','--platform=browser','--target=es2022','--external:cloudflare:*','--outfile='+fileURLToPath(new URL('dist/worker.mjs',root))],{stdio:'inherit',cwd:fileURLToPath(new URL('../demo/',root))});
