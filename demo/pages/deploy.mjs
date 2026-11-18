/** Publish exactly one Pages front door; never accept an arbitrary service binding. */
import fs from 'node:fs/promises';
const root=new URL('./',import.meta.url),config=JSON.parse(await fs.readFile(new URL('config.json',root),'utf8'));
const target=process.argv[2];
if(!['public','internal'].includes(target))throw Error('Usage: node demo/pages/deploy.mjs public|internal');
const site=config[target],token=process.env.CLOUDFLARE_API_TOKEN;
if(!token)throw Error('Set CLOUDFLARE_API_TOKEN or deploy through the connected Cloudflare app.');
async function api(path,options={}){
 const response=await fetch(`https://api.cloudflare.com/client/v4/accounts/${config.account_id}${path}`,{...options,headers:{Authorization:`Bearer ${token}`}});
 const data=await response.json();if(!response.ok||!data.success)throw Error(JSON.stringify(data.errors));return data.result;
}
const project=await api(`/pages/projects/${site.project}`);
for(const environment of ['production','preview']) {
 if(project.deployment_configs[environment]?.services?.GAIA?.service!==site.service)throw Error(`Unexpected ${environment} binding; no deployment performed.`);
 if(project.deployment_configs[environment]?.fail_open!==false)throw Error('Pages must fail closed.');
}
if(target==='internal'){
 const access=await api(`/access/apps/${site.access_application_id}`);
 if(access.aud!==site.access_audience||!access.destinations.some(d=>d.uri==='gaia-capital-stack.pages.dev')||!access.destinations.some(d=>d.uri==='*.gaia-capital-stack.pages.dev'))throw Error('Internal Access application does not match the recorded gate.');
}
const form=new FormData();form.append('manifest','{}');form.append('branch',config.production_branch);
form.append('_worker.js',new Blob([await fs.readFile(new URL(`${target}/_worker.js`,root))],{type:'application/javascript+module'}),'_worker.js');
const result=await api(`/pages/projects/${site.project}/deployments`,{method:'POST',body:form});
console.log(JSON.stringify({id:result.id,url:result.url,status:result.latest_stage},null,2));
