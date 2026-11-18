import {test} from 'node:test';
import assert from 'node:assert/strict';
import {generateKeyPair,SignJWT,createLocalJWKSet,exportJWK} from 'jose';
import {authorize} from './auth.mjs';
const env={TEAM_DOMAIN:'bitter-paper-e746.cloudflareaccess.com',POLICY_AUD:'internal-app-audience'};
const {privateKey,publicKey}=await generateKeyPair('RS256');
const jwk=await exportJWK(publicKey);jwk.kid='test-key';
const key=createLocalJWKSet({keys:[jwk]});
async function token(overrides={}) {
  const claims={sub:'test-user',email:'staff@hyfin.earth',iat:Math.floor(Date.now()/1000),exp:Math.floor(Date.now()/1000)+60,iss:`https://${env.TEAM_DOMAIN}`,aud:env.POLICY_AUD,...overrides};
  return new SignJWT(claims).setProtectedHeader({alg:'RS256',kid:'test-key'}).sign(privateKey);
}
const request=t=>new Request('https://gaia-capital-stack.pages.dev/api/match',{headers:t?{'Cf-Access-Jwt-Assertion':t}:{}});
test('allows a signed, current Hyfin identity for this application',async()=>assert.equal(await authorize(request(await token()),env,key),true));
test('allows only the exact owner email as the email-code exception',async()=>assert.equal(await authorize(request(await token({email:'aadeshsalecha@gmail.com'})),env,key),true));
for(const [name,claims]of [['external institution',{email:'person@ifc.org'}],['similar-looking domain',{email:'person@hyfin.earth.example.com'}],['wrong audience',{aud:'portfolio-monitor-audience'}],['wrong issuer',{iss:'https://other.cloudflareaccess.com'}],['expired token',{exp:1}],['missing email',{email:undefined}],['missing expiry',{exp:undefined}]])test(`rejects ${name}`,async()=>assert.equal(await authorize(request(await token(claims)),env,key),false));
test('rejects missing, malformed and forged assertions',async()=>{for(const t of [null,'not-a-jwt',(await token()).slice(0,-8)+'forged00'])assert.equal(await authorize(request(t),env,key),false)});
test('fails closed with missing or invalid environment configuration',async()=>{for(const e of [{},{...env,POLICY_AUD:''},{...env,TEAM_DOMAIN:'attacker.invalid'}])assert.equal(await authorize(request(await token()),e,key),false)});
