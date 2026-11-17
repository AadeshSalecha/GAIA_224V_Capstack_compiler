/** Reproducible API deployment for the digest-pinned demo. Never prints credentials. */
import fs from 'node:fs/promises';
const root=new URL('./',import.meta.url);
const metadata=JSON.parse(await fs.readFile(new URL('worker-metadata.json',root),'utf8'));
const account=process.env.CLOUDFLARE_ACCOUNT_ID||'901763c0a6f9e041084fd13ce3dacf69';
const token=process.env.CLOUDFLARE_API_TOKEN;
if(!token)throw Error('Set CLOUDFLARE_API_TOKEN with Workers Scripts and Containers write permissions, or deploy through the connected Cloudflare app.');
const image=process.argv[2]||metadata.containers[0].images.base;
if(!/^registry\.cloudflare\.com\/[^/]+\/[^@]+@sha256:[a-f0-9]{64}$/.test(image))throw Error('Pass a digest-pinned private Cloudflare image.');
metadata.containers[0].images.base=image;
async function api(path,{method='GET',body}={}){
 const headers={Authorization:`Bearer ${token}`};
 if(body&&!(body instanceof FormData)){headers['Content-Type']='application/json';body=JSON.stringify(body)}
 const response=await fetch(`https://api.cloudflare.com/client/v4/accounts/${account}${path}`,{method,headers,body});
 const data=await response.json();
 if(!response.ok||!data.success)throw Error(`${method} ${path}: ${JSON.stringify(data.errors)}`);
 return data.result;
}
let prepared=false;
for(let n=0;n<90;n++){
 const result=await api('/containers/image-preparations',{method:'POST',body:{image}});
 if(result.status==='ready'){prepared=true;break}
 if(result.status!=='pending')throw Error(`Image preparation failed: ${JSON.stringify(result)}`);
 if(n%10===0)console.log('Preparing container image…');
 await new Promise(r=>setTimeout(r,2000));
}
if(!prepared)throw Error('Image preparation is still pending; retry later.');
await import('./build-assets.mjs');
const form=new FormData();form.append('metadata',new Blob([JSON.stringify(metadata)],{type:'application/json'}));
for(const name of ['worker.mjs','assets.mjs'])form.append(name,new Blob([await fs.readFile(new URL(name,root))],{type:'application/javascript+module'}),name);
const upload=await api('/workers/scripts/gaia-224v-demo',{method:'PUT',body:form});
const settings=await api('/workers/scripts/gaia-224v-demo/settings');
const namespace=settings.bindings.find(b=>b.name==='DEMO')?.namespace_id;
if(!namespace)throw Error('Demo namespace was not provisioned');
const apps=await api('/containers/applications');
const app=apps.find(a=>a.name==='gaia-224v-demo');
if(app&&app.durable_objects?.namespace_id!==namespace)throw Error('Existing application belongs to a different namespace; no changes made to it.');
if(!app)await api('/containers/applications',{method:'POST',body:{name:'gaia-224v-demo',scheduling_policy:'durable_object',durable_objects:{namespace_id:namespace},observability:{logs:{enabled:true}}}});
await api('/workers/scripts/gaia-224v-demo/subdomain',{method:'POST',body:{enabled:true,previews_enabled:false}});
console.log(JSON.stringify({worker:'gaia-224v-demo',deployment_id:upload.deployment_id,image,namespace_id:namespace},null,2));
