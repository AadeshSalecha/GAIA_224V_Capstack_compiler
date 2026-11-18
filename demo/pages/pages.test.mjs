import {test} from 'node:test';
import assert from 'node:assert/strict';
import publicEntry from './public/_worker.js';
import privateEntry from './internal/_worker.js';
test('public entry forwards only to its configured public service',async()=>{
 let url;
 const r=await publicEntry.fetch(new Request('https://gaia-224v.pages.dev/api/options'),{GAIA:{fetch:async req=>{url=req.url;return new Response('public')}}});
 assert.equal(await r.text(),'public');assert.equal(url,'https://gaia-224v.pages.dev/api/options');
});
test('public internal shortcut redirects to the fixed gated host',async()=>{
 const r=await publicEntry.fetch(new Request('https://gaia-224v.pages.dev/internal?redirect=https://attacker.invalid'),{});
 assert.equal(r.status,302);assert.equal(r.headers.get('location'),'https://gaia-capital-stack.pages.dev/');
});
for(const path of ['/','/static/app.js','/api/health','/api/match'])test(`internal entry denies an unsigned request to ${path} before invoking its backend`,async()=>{
 let calls=0;const r=await privateEntry.fetch(new Request('https://gaia-capital-stack.pages.dev'+path),{GAIA:{fetch:()=>{calls++;return new Response('private')}}});
 assert.equal(r.status,401);assert.equal(calls,0);assert.equal(r.headers.get('Cache-Control'),'no-store');
});
test('internal entry preserves the signed assertion for backend verification',async()=>{
 let assertion;
 await privateEntry.fetch(new Request('https://gaia-capital-stack.pages.dev/',{headers:{'Cf-Access-Jwt-Assertion':'opaque-signed-assertion'}}),{GAIA:{fetch:async req=>{assertion=req.headers.get('Cf-Access-Jwt-Assertion');return new Response('backend-still-verifies')}}});
 assert.equal(assertion,'opaque-signed-assertion');
});
