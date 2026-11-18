/** Deploy the authenticated backend only. It never enables a public Worker URL. */
import fs from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=new URL('./',import.meta.url);
const metadata=JSON.parse(await fs.readFile(new URL('worker-metadata.json',root),'utf8'));
const config=JSON.parse(await fs.readFile(new URL('../pages/config.json',root),'utf8'));
const token=process.env.CLOUDFLARE_API_TOKEN;
if(!token)throw Error('Set CLOUDFLARE_API_TOKEN, or deploy through the connected Cloudflare app.');
async function api(path,{method='GET',body}={}){
 const headers={Authorization:`Bearer ${token}`};
 if(body&&!(body instanceof FormData)){headers['Content-Type']='application/json';body=JSON.stringify(body)}
 const response=await fetch(`https://api.cloudflare.com/client/v4/accounts/${config.account_id}${path}`,{method,headers,body});
 const data=await response.json();if(!response.ok||!data.success)throw Error(JSON.stringify(data.errors));return data.result;
}
const gate=await api(`/access/apps/${config.internal.access_application_id}`);
if(gate.aud!==metadata.bindings.find(b=>b.name==='POLICY_AUD')?.text)throw Error('Internal audience does not match Access.');
let prepared=false;
for(let i=0;i<90;i++){
 const result=await api('/containers/image-preparations',{method:'POST',body:{image:metadata.containers[0].images.base}});
 if(result.status==='ready'){prepared=true;break}
 if(result.status!=='pending')throw Error(JSON.stringify(result));
 if(i%10===0)console.log('Preparing private container image…');
 await new Promise(r=>setTimeout(r,2000));
}
if(!prepared)throw Error('Image still preparing; retry later.');
execFileSync('npm',['run','build:internal'],{cwd:fileURLToPath(new URL('../',root)),stdio:'inherit'});
const form=new FormData();form.append('metadata',new Blob([JSON.stringify(metadata)],{type:'application/json'}));
form.append('worker.mjs',new Blob([await fs.readFile(new URL('dist/worker.mjs',root))],{type:'application/javascript+module'}),'worker.mjs');
const worker=config.internal.service;
const upload=await api(`/workers/scripts/${worker}`,{method:'PUT',body:form});
await api(`/workers/scripts/${worker}/subdomain`,{method:'POST',body:{enabled:false,previews_enabled:false}});
const settings=await api(`/workers/scripts/${worker}/settings`);
const namespace=settings.bindings.find(b=>b.name==='INTERNAL')?.namespace_id;
const apps=await api('/containers/applications'),existing=apps.find(a=>a.name===worker);
if(existing&&existing.durable_objects?.namespace_id!==namespace)throw Error('Unexpected private namespace; no application change performed.');
if(!existing)await api('/containers/applications',{method:'POST',body:{name:worker,scheduling_policy:'durable_object',durable_objects:{namespace_id:namespace},observability:{logs:{enabled:true}}}});
console.log(JSON.stringify({worker,deployment_id:upload.deployment_id,namespace_id:namespace,public_worker_url:false},null,2));
