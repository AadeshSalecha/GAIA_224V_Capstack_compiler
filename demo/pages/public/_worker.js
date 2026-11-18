// A Pages front door; application logic remains in the public-only Worker.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/internal' || url.pathname.startsWith('/internal/')) {
      return Response.redirect('https://gaia-capital-stack.pages.dev/', 302);
    }
    return env.GAIA.fetch(request);
  },
};
