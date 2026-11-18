// Adapted from GAIA Portfolio Monitor's authenticated Pages service-binding entry.
export default {
  async fetch(request, env) {
    if (!request.headers.get('Cf-Access-Jwt-Assertion')) {
      return new Response('Unauthorized', {status: 401, headers: {'Cache-Control': 'no-store'}});
    }
    // The backend also verifies signature, issuer, audience, expiry and allowed email.
    return env.GAIA.fetch(request);
  },
};
