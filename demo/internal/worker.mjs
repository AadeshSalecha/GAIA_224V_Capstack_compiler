import publicRouter from '../worker.mjs';
import internalAssets from './assets.mjs';
import {authorize} from './auth.mjs';
export {DemoContainer as InternalContainer} from '../worker.mjs';

export default {
  async fetch(request, env) {
    // Authorize before serving HTML, JavaScript, API data, or starting a container.
    if (!await authorize(request, env)) {
      return new Response('Unauthorized', {
        status: 401, headers: {'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex'},
      });
    }
    const path = new URL(request.url).pathname;
    if (request.method === 'GET' && internalAssets[path]) {
      const [body,type] = internalAssets[path];
      return new Response(body, {headers: {
        'Content-Type': type, 'Cache-Control': 'no-store',
        'X-Content-Type-Options': 'nosniff', 'X-Robots-Tag': 'noindex',
        'Referrer-Policy': 'no-referrer', 'X-Frame-Options': 'DENY',
      }});
    }
    if (!['/api/health','/api/options','/api/match'].includes(path)) {
      return Response.json({detail:'Not found'}, {status:404});
    }
    // Reuse request-size/origin checks while selecting an isolated namespace and VM.
    const response = await publicRouter.fetch(request, {
      DEMO: {getByName: () => env.INTERNAL.getByName('internal-evaluated-v3')},
    });
    const result = new Response(response.body,response);
    result.headers.set('Cache-Control','no-store');
    result.headers.set('X-Robots-Tag','noindex');
    result.headers.set('X-Gaia-Workspace','internal');
    result.headers.delete('X-Demo-Revision');
    return result;
  },
};
