// Thin wrapper around the recommendations API. Paths are same-origin and
// proxied to the backend by Vite (see vite.config.js).

export const api = {
  getUsers: () => fetch("/users").then((r) => r.json()),

  getRecommendations: async (userId, limit = 10) => {
    const start = performance.now();
    const res = await fetch(`/recommendations?user_id=${userId}&limit=${limit}`);
    const ms = performance.now() - start;
    const data = await res.json().catch(() => ({}));
    return { status: res.status, ms, data };
  },
};
