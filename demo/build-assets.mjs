import fs from 'node:fs/promises';
const root=new URL('./',import.meta.url),assets={};
for(const [route,name,mime]of [['/','index.html','text/html; charset=utf-8'],['/static/style.css','style.css','text/css; charset=utf-8'],['/static/app.js','app.js','application/javascript; charset=utf-8']])assets[route]=[await fs.readFile(new URL('static/'+name,root),'utf8'),mime];
await fs.writeFile(new URL('assets.mjs',root),'export default '+JSON.stringify(assets)+';\n');
