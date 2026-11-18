// Adapted from GAIA_Portfolio_Monitor/app/src/worker/auth.ts.
import {createRemoteJWKSet, jwtVerify} from 'jose';
const keySets = new Map(); // Public signing keys only; never tokens or identities.
export async function authorize(request, env, testKey) {
  if (!env.TEAM_DOMAIN || !env.POLICY_AUD) return false;
  if (!/^[a-z0-9-]+\.cloudflareaccess\.com$/.test(env.TEAM_DOMAIN)) return false;
  const token = request.headers.get('Cf-Access-Jwt-Assertion');
  if (!token) return false;
  try {
    const issuer = `https://${env.TEAM_DOMAIN}`;
    let key = testKey || keySets.get(issuer);
    if (!key) {
      key = createRemoteJWKSet(new URL(`${issuer}/cdn-cgi/access/certs`), {timeoutDuration: 5000});
      keySets.set(issuer, key);
    }
    const {payload} = await jwtVerify(token, key, {
      algorithms: ['RS256'], issuer, audience: env.POLICY_AUD,
      requiredClaims: ['exp', 'iat', 'email', 'sub'],
    });
    if (typeof payload.email !== 'string') return false;
    return /^[^@\s]+@hyfin\.earth$/i.test(payload.email)
      || payload.email.toLowerCase() === 'aadeshsalecha@gmail.com';
  } catch {
    return false;
  }
}
