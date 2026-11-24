/**
 * Internal analyst deployment only. No change is made to the public demo,
 * Pages, Access policies, Supabase, or DNS.
 *
 * Copy deployment.example.json outside the repository, then set an immutable
 * pushed image digest and the exact approved model. Resource IDs start blank.
 *
 * node analyst/deploy.mjs --config /tmp/analyst-deployment.json --validate
 * node analyst/deploy.mjs --config /tmp/analyst-deployment.json --provision
 * node analyst/deploy.mjs --config /tmp/analyst-deployment.json --preflight
 * node analyst/deploy.mjs --config /tmp/analyst-deployment.json --deploy
 *
 * --validate is local and read-only. --preflight only reads Cloudflare state.
 * --provision explicitly creates app-owned resources, applies the local D1
 * schema, and records only their public identifiers in the supplied config.
 * --deploy requires all runtime credentials before changing the Worker.
 * Credentials come from the process environment or existing Worker secrets;
 * they are never written to this config, generated files, or console output.
 */
import fs from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {randomBytes} from 'node:crypto';
import {fileURLToPath} from 'node:url';

const HERE=new URL('./',import.meta.url);
const EXPECTED={
  account:'901763c0a6f9e041084fd13ce3dacf69',
  worker:'gaia-capital-stack-internal',
  namespace:'deba4a303bf94519ae1f21f7b9ea8449',
  app:'632a4e85-62ed-4138-bbcf-8ec5174d155c',
  aud:'ed5d6dddcf1df2743f697b75311a5aafa8aeebb9bd534d03f17dfcd1e61df935',
  team:'bitter-paper-e746.cloudflareaccess.com',
  hostname:'gaia-capital-stack.pages.dev',
  pages:'gaia-capital-stack',
  policies:['ca60c625-1e9b-47d8-9a44-ae318d89e996','6bd4fc58-d921-482b-80fd-3717e02db443'],
};
// Names are ordered exactly as the runtime resolves them. Existing secrets are
// discovered by name only; the API never reveals their values. Plain-text DB
// variables do not satisfy this check and must first be migrated to a secret.
const DB_SECRETS=['SUPABASE_READONLY_DB_URL','SUPABASE_DB_URL'];
const MODEL_SECRETS={anthropic:['ANTHROPIC_API_KEY','CLAUDE_API_KEY'],openai:['OPENAI_API_KEY'],openrouter:['OPENROUTER_API_KEY']};
// Delivery retries also cover a crashed consumer's still-live D1 lease. They
// must not exhaust before that lease expires. Actual processing attempts are
// capped separately by the application; retries do not multiply model calls.
const QUEUE_SETTINGS={batch_size:1,max_concurrency:1,max_retries:40,max_wait_time_ms:1000,retry_delay:30};
const CRON='19 2 * * *';
const args=process.argv.slice(2),configAt=args.indexOf('--config');
const modes=args.filter(x=>['--validate','--provision','--preflight','--deploy'].includes(x));
if(configAt<0||!args[configAt+1]||modes.length!==1||args.length!==3)throw Error('Usage: node analyst/deploy.mjs --config /outside/repo/config.json --validate|--provision|--preflight|--deploy');
const mode=modes[0],configPath=args[configAt+1];
let config;
try{config=JSON.parse(await fs.readFile(configPath,'utf8'));}catch{throw Error('The deployment config could not be read as JSON. Its contents are not printed.');}
function requireValue(condition,message){if(!condition)throw Error(message);}
function configured(value){return typeof value==='string'&&!!value.trim()&&!/REPLACE|SET_EXACT|PLACEHOLDER/i.test(value);}
function validateConfig({runtime=true,ids=true}={}){
  function keysOnly(object,keys){requireValue(object&&typeof object==='object'&&!Array.isArray(object)&&Object.keys(object).every(key=>keys.includes(key)),'Deployment config accepts only the documented identifier fields; never add credentials.');}
  keysOnly(config,['version','account_id','worker','namespace_id','image','resources','llm']);
  keysOnly(config.resources,['bucket_name','database_name','database_id','queue_name','queue_id']);
  keysOnly(config.llm,['provider','model']);
  requireValue(config.version===1,'Unsupported deployment config version.');
  requireValue(config.account_id===EXPECTED.account&&config.worker===EXPECTED.worker&&config.namespace_id===EXPECTED.namespace,'This script only deploys the recorded internal Worker and Durable Object namespace.');
  requireValue(config.resources&&typeof config.resources==='object','Configure app resources.');
  const r=config.resources;
  for(const key of ['bucket_name','database_name','queue_name'])requireValue(/^gaia-capital-stack-analyst-[a-z0-9-]+$/.test(r[key]||''),'App-owned resource names must start with gaia-capital-stack-analyst-.');
  if(ids){requireValue(/^[a-f0-9-]{32,36}$/.test(r.database_id||''),'Provision the analyst D1 database first.');requireValue(/^[a-f0-9]{32}$/.test(r.queue_id||''),'Provision the analyst Queue first.');}
  if(runtime){
    requireValue(new RegExp('^registry\\.cloudflare\\.com/'+EXPECTED.account+'/'+EXPECTED.worker+'@sha256:[a-f0-9]{64}$').test(config.image||''),'Use the immutable digest of the pushed analyst container image.');
    requireValue(['anthropic','openai','openrouter','workers-ai'].includes(config.llm?.provider),'Choose an implemented LLM provider.');
    requireValue(configured(config.llm?.model)&&config.llm.model.length<=200&&!/[\x00-\x1f]/.test(config.llm.model),'Set the exact approved LLM model; no model is selected automatically.');
  }
}
validateConfig({runtime:mode!=='--provision',ids:!['--validate','--provision'].includes(mode)});
if(mode==='--validate'){console.log('Local config is valid. Cloudflare state and runtime credentials have not been checked.');process.exit(0);}
const token=process.env.CLOUDFLARE_API_TOKEN;
requireValue(token,'Set CLOUDFLARE_API_TOKEN, or reconnect Cloudflare and perform these same reviewed API steps through the app.');
const base='https://api.cloudflare.com/client/v4/accounts/'+EXPECTED.account;
async function api(path,{method='GET',body,allow404=false}={}){
  const headers={Authorization:'Bearer '+token};
  if(body!==undefined&&!(body instanceof FormData)){headers['Content-Type']='application/json';body=JSON.stringify(body);}
  let response;
  try{response=await fetch(base+path,{method,headers,body,signal:AbortSignal.timeout(60000)});}catch{throw Error(`Cloudflare ${method} ${path} failed before receiving a response.`);}
  let value;try{value=await response.json();}catch{throw Error(`Cloudflare ${method} ${path} returned an invalid response (${response.status}).`);}
  if(allow404&&response.status===404)return null;
  if(!response.ok||value.success!==true){const codes=(value.errors||[]).map(x=>Number(x.code)).filter(Number.isFinite).join(',');throw Error(`Cloudflare ${method} ${path} failed (${response.status}; codes ${codes||'none'}). No credential-bearing response is printed.`);}
  if(path.endsWith('/query'))requireValue(Array.isArray(value.result)&&value.result.every(x=>x.success!==false),'The app-owned D1 query did not succeed.');
  return value.result;
}
async function listAll(path){
  const result=[];
  for(let page=1;page<=100;page++){
    const delimiter=path.includes('?')?'&':'?',items=await api(path+delimiter+'per_page=100&page='+page);
    requireValue(Array.isArray(items),'Unexpected paginated Cloudflare resource response.');result.push(...items);if(items.length<100)return result;
  }
  throw Error('Resource listing exceeded the safety bound.');
}
async function frontDoor(){
  const [app,policies,pages,settings,subdomain,schedules,containers]=await Promise.all([
    api('/access/apps/'+EXPECTED.app),api('/access/apps/'+EXPECTED.app+'/policies'),
    api('/pages/projects/'+EXPECTED.pages),api('/workers/scripts/'+EXPECTED.worker+'/settings'),
    api('/workers/scripts/'+EXPECTED.worker+'/subdomain'),api('/workers/scripts/'+EXPECTED.worker+'/schedules'),api('/containers/applications'),
  ]);
  requireValue(app.aud===EXPECTED.aud,'Access audience changed; no deployment performed.');
  const destinations=app.destinations?.map(x=>x.uri)||[];
  requireValue(destinations.includes(EXPECTED.hostname)&&destinations.includes('*.'+EXPECTED.hostname),'Access must cover the internal hostname and every Pages preview.');
  requireValue(Array.isArray(policies)&&policies.length===EXPECTED.policies.length&&policies.every(x=>EXPECTED.policies.includes(x.id)&&x.decision==='allow'),'Access policies differ from the recorded Hyfin and owner allow policies. Review Access before deploying.');
  for(const policy of policies){
    const include=policy.include||[],hyfin=policy.id===EXPECTED.policies[0];
    requireValue(include.length===1&&(hyfin?include[0].email_domain?.domain==='hyfin.earth':include[0].email?.email==='aadeshsalecha@gmail.com'),'An internal allow policy no longer restricts access to the recorded Hyfin domain or owner address.');
  }
  for(const name of ['production','preview']){
    requireValue(pages.deployment_configs?.[name]?.services?.GAIA?.service===EXPECTED.worker,'Internal Pages service binding changed.');
    requireValue(pages.deployment_configs[name].fail_open===false,'Pages must fail closed.');
  }
  requireValue(subdomain.enabled===false&&subdomain.previews_enabled===false,'The internal Worker must have workers.dev and preview URLs disabled before deployment.');
  const binding=settings.bindings?.find(x=>x.name==='INTERNAL');
  requireValue(binding?.namespace_id===EXPECTED.namespace,'Existing internal Durable Object namespace does not match.');
  const apps=Array.isArray(containers)?containers:containers?.applications;
  requireValue(Array.isArray(apps)&&apps.some(x=>x.name===EXPECTED.worker&&x.durable_objects?.namespace_id===EXPECTED.namespace),'Existing internal container application does not match.');
  const cron=schedules?.schedules||[];
  requireValue(cron.every(x=>x.cron===CRON),'Unexpected existing cron; refusing to replace another schedule.');
  return settings;
}
async function privateBucket(){
  const name=config.resources.bucket_name;
  const [bucket,managed,custom]=await Promise.all([api('/r2/buckets/'+name),api('/r2/buckets/'+name+'/domains/managed'),api('/r2/buckets/'+name+'/domains/custom')]);
  requireValue(bucket.name===name,'The R2 bucket does not match.');
  requireValue(managed.enabled===false,'The analyst R2 bucket has a public development URL. Disable it before deploying.');
  const domains=Array.isArray(custom)?custom:custom?.domains;
  requireValue(Array.isArray(domains)&&domains.length===0,'The analyst R2 bucket must have no public custom domain.');
}
async function resources({deployed=false}={}){
  const r=config.resources;
  const [,database,queue,consumers]=await Promise.all([privateBucket(),api('/d1/database/'+r.database_id),api('/queues/'+r.queue_id),api('/queues/'+r.queue_id+'/consumers')]);
  requireValue(database.name===r.database_name,'D1 ID/name mismatch.');
  requireValue(queue.queue_name===r.queue_name,'Queue ID/name mismatch.');
  requireValue(Array.isArray(consumers)&&consumers.length<=1&&consumers.every(x=>x.type==='worker'&&x.script_name===EXPECTED.worker),'The analyst Queue has another consumer.');
  if(deployed)requireValue(queue.settings?.delivery_paused===false&&consumers.length===1&&consumers[0].settings?.batch_size===1&&consumers[0].settings?.max_concurrency===1,'Queue delivery, batch size or concurrency does not match the deployed contract.');
  return {queue,consumers};
}
function safeDbUrl(value){
  let url;try{url=new URL(value);}catch{throw Error('SUPABASE_READONLY_DB_URL is not a valid PostgreSQL URL.');}
  requireValue(['postgres:','postgresql:'].includes(url.protocol),'The live source must be PostgreSQL.');
  const direct=url.hostname==='db.mpraefffesshegofgfbr.supabase.co';
  const pooler=/^[a-z0-9.-]+\.pooler\.supabase\.com$/.test(url.hostname)&&decodeURIComponent(url.username).endsWith('.mpraefffesshegofgfbr');
  requireValue(direct||pooler,'The runtime source must be the GAIA Supabase project.');
  requireValue(!/^(postgres|service_role|supabase_admin|supabase_auth_admin)(\.|$)/i.test(decodeURIComponent(url.username)),'Use a dedicated SELECT-only database role, not a privileged role.');
  requireValue(url.searchParams.get('sslmode')==='require'||url.searchParams.get('sslmode')==='verify-full','Require TLS in the Supabase connection URL.');
}
async function credentials(){
  const listed=await api('/workers/scripts/'+EXPECTED.worker+'/secrets');
  requireValue(Array.isArray(listed),'Unexpected Worker secret listing.');
  const existing=new Set(listed.filter(x=>x.type==='secret_text').map(x=>x.name));
  const set={};
  for(const names of credentialGroups()){
    const name=names.find(candidate=>process.env[candidate]||existing.has(candidate));
    requireValue(name,'Set '+names.join(' or ')+' as a Worker secret or process environment variable before deployment.');
    const value=process.env[name];
    if(value){requireValue(value.length>=8&&value.length<20000,'Invalid runtime credential length.');if(DB_SECRETS.includes(name))safeDbUrl(value);set[name]=value;}
  }
  if(process.env.COMPUTE_SHARED_TOKEN){requireValue(process.env.COMPUTE_SHARED_TOKEN.length>=32,'COMPUTE_SHARED_TOKEN must contain at least 32 characters.');set.COMPUTE_SHARED_TOKEN=process.env.COMPUTE_SHARED_TOKEN;}
  else if(!existing.has('COMPUTE_SHARED_TOKEN'))set.COMPUTE_SHARED_TOKEN=randomBytes(32).toString('hex');
  return set;
}
function credentialGroups(){return [DB_SECRETS,...(MODEL_SECRETS[config.llm.provider]?[MODEL_SECRETS[config.llm.provider]]:[])];}

await frontDoor();
if(mode==='--provision'){
  // Only app-owned resource names can be adopted; no unrelated resource mutates.
  const r=config.resources;
  const bucket=await api('/r2/buckets/'+r.bucket_name,{allow404:true});
  if(!bucket){await api('/r2/buckets',{method:'POST',body:{name:r.bucket_name}});console.log('Created private analyst R2 bucket.');}
  await privateBucket();
  const databases=await listAll('/d1/database');
  let database=databases.find(x=>x.name===r.database_name);
  if(r.database_id)requireValue(database?.uuid===r.database_id,'D1 config ID does not match the named app database.');
  if(!database){database=await api('/d1/database',{method:'POST',body:{name:r.database_name}});console.log('Created analyst D1 database.');}
  r.database_id=database.uuid;
  requireValue(/^[a-f0-9-]{32,36}$/.test(r.database_id||''),'D1 creation did not return a valid UUID.');
  // Current initial schema is idempotent. Existing app schemas must already
  // have the lease columns; this refuses an unplanned destructive migration.
  await api('/d1/database/'+r.database_id+'/query',{method:'POST',body:{sql:await fs.readFile(new URL('edge/schema.sql',HERE),'utf8')}});
  const queues=await listAll('/queues');
  let queue=queues.find(x=>x.queue_name===r.queue_name);
  if(r.queue_id)requireValue(queue?.queue_id===r.queue_id,'Queue config ID does not match the named app queue.');
  // Queue creation accepts only name/jurisdiction. Configure delivery through
  // PATCH after creation, while no producer or consumer has been attached.
  if(!queue){queue=await api('/queues',{method:'POST',body:{queue_name:r.queue_name}});console.log('Created analyst Queue.');}
  r.queue_id=queue.queue_id;
  requireValue(/^[a-f0-9]{32}$/.test(r.queue_id||''),'Queue creation did not return a valid ID.');
  const beforeConsumers=await api('/queues/'+r.queue_id+'/consumers');
  requireValue(Array.isArray(beforeConsumers)&&beforeConsumers.length===0,'Provisioning will not change an analyst Queue with an attached consumer. Use --preflight and --deploy for an existing installation.');
  await api('/queues/'+r.queue_id,{method:'PATCH',body:{settings:{delivery_paused:true,message_retention_period:86400}}});
  const [pausedQueue,afterConsumers]=await Promise.all([api('/queues/'+r.queue_id),api('/queues/'+r.queue_id+'/consumers')]);
  requireValue(pausedQueue.queue_name===r.queue_name&&pausedQueue.settings?.delivery_paused===true&&pausedQueue.settings?.message_retention_period===86400&&Array.isArray(afterConsumers)&&afterConsumers.length===0,'Provisioned Queue must be paused, retain messages for one day, and have no consumer before deployment.');
  await fs.writeFile(configPath,JSON.stringify(config,null,2)+'\n',{mode:0o600});
  console.log('Provisioning complete. Resource identifiers saved in the supplied config; no Worker deployment performed.');
  process.exit(0);
}
const resourceState=await resources();
const secretUpdates=await credentials();
const schema=await api('/d1/database/'+config.resources.database_id+'/query',{method:'POST',body:{sql:'PRAGMA table_info(analyst_jobs);'}});
requireValue(schema?.[0]?.results?.some(x=>x.name==='lease_owner')&&schema[0].results.some(x=>x.name==='lease_until'),'Analyst D1 schema has not been provisioned with the current job lease columns.');
if(mode==='--preflight'){
  console.log(JSON.stringify({preflight:'passed',worker:EXPECTED.worker,immutable_image:config.image,model:config.llm,private_bucket:true,access_gate_verified:true,secret_names_to_set:Object.keys(secretUpdates),queue:QUEUE_SETTINGS,note:'Runtime database grants, model response quality and live UI have not been exercised.'},null,2));
  process.exit(0);
}
// Do every read-only safety check before changing secrets or the live Worker.
execFileSync(process.execPath,[fileURLToPath(new URL('build.mjs',HERE))],{stdio:'inherit'});
let ready=false;
for(let i=0;i<90;i++){
  const preparation=await api('/containers/image-preparations',{method:'POST',body:{image:config.image}});
  if(preparation.status==='ready'){ready=true;break;}
  requireValue(preparation.status==='pending','The immutable image could not be prepared.');
  if(i%10===0)console.log('Preparing private analyst compute image…');
  await new Promise(resolve=>setTimeout(resolve,2000));
}
requireValue(ready,'Image is still preparing. Retry deployment later.');
for(const [name,text]of Object.entries(secretUpdates))await api('/workers/scripts/'+EXPECTED.worker+'/secrets',{method:'PUT',body:{name,text,type:'secret_text'}});
const r=config.resources;
// A fresh instance per rollout prevents a still-running old image or rotated
// compute credential from serving new Worker code. The old instance idles out.
const instanceName='analyst-compute-'+randomBytes(8).toString('hex');
const bindings=[
  {name:'INTERNAL',type:'durable_object_namespace',namespace_id:EXPECTED.namespace,class_name:'InternalContainer'},
  {name:'ANALYST_FILES',type:'r2_bucket',bucket_name:r.bucket_name},
  {name:'ANALYST_DB',type:'d1',database_id:r.database_id},
  {name:'ANALYST_JOBS',type:'queue',queue_name:r.queue_name},
  ...Object.entries({TEAM_DOMAIN:EXPECTED.team,POLICY_AUD:EXPECTED.aud,ANALYST_REQUIRE_COMPUTE_AUTH:'1',ANALYST_INSTANCE:instanceName,LLM_PROVIDER:config.llm.provider,LLM_MODEL:config.llm.model}).map(([name,text])=>({name,type:'plain_text',text})),
];
if(config.llm.provider==='workers-ai')bindings.push({name:'AI',type:'ai'});
const metadata={main_module:'worker.mjs',compatibility_date:'2026-11-23',bindings,keep_bindings:['secret_text'],exports:{InternalContainer:{type:'durable-object',storage:'sqlite',container:EXPECTED.worker}},containers:[{name:EXPECTED.worker,class_name:'InternalContainer',images:{base:config.image}}],observability:{enabled:true,redact_query_string:true,traces:{enabled:true}}};
const multipart=new FormData();multipart.append('metadata',new Blob([JSON.stringify(metadata)],{type:'application/json'}));
multipart.append('worker.mjs',new Blob([await fs.readFile(new URL('dist/worker.mjs',HERE))],{type:'application/javascript+module'}),'worker.mjs');
const uploaded=await api('/workers/scripts/'+EXPECTED.worker,{method:'PUT',body:multipart});
await api('/workers/scripts/'+EXPECTED.worker+'/subdomain',{method:'POST',body:{enabled:false,previews_enabled:false}});
const consumer=resourceState.consumers[0];
await api('/queues/'+r.queue_id+'/consumers'+(consumer?'/'+consumer.consumer_id:''),{method:consumer?'PUT':'POST',body:{type:'worker',script_name:EXPECTED.worker,settings:QUEUE_SETTINGS}});
await api('/workers/scripts/'+EXPECTED.worker+'/schedules',{method:'PUT',body:[{cron:CRON}]});
await api('/queues/'+r.queue_id,{method:'PATCH',body:{settings:{delivery_paused:false}}});
const finalSettings=await frontDoor();await resources({deployed:true});
for(const binding of bindings){const actual=finalSettings.bindings?.find(x=>x.name===binding.name);requireValue(actual&&actual.type===binding.type,'A deployed binding is missing or has the wrong type.');}
const finalSecrets=await api('/workers/scripts/'+EXPECTED.worker+'/secrets');
for(const names of [...credentialGroups(),['COMPUTE_SHARED_TOKEN']])requireValue(finalSecrets.some(x=>x.type==='secret_text'&&names.includes(x.name)),'A required runtime secret was not retained by the upload.');
console.log(JSON.stringify({deployed:true,worker:EXPECTED.worker,deployment_id:uploaded.deployment_id,url:'https://'+EXPECTED.hostname+'/',image:config.image,model:config.llm,workers_dev:false,previews:false,retention_cron_utc:CRON,queue:QUEUE_SETTINGS,walkthrough:'https://'+EXPECTED.hostname+'/help/walkthrough',next:'Run authenticated live end-to-end verification and publish its private video before marking the rollout verified.'},null,2));

// Worker push consumers do not accept visibility_timeout_ms (that setting is
// HTTP-pull only). Processing is awaited and protected by the app's D1 lease.
// API shapes checked against cloudflare/api-schemas openapi.yaml, 2026-11-23.
