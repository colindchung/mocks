import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The frontend calls the API on the same origin (e.g. `/orders`) and Vite
// proxies those paths to the FastAPI backend. Locally that's localhost:8000;
// in Docker it's the `app` service. This keeps the browser same-origin, so
// there's no CORS to configure.
const target = process.env.API_PROXY || "http://localhost:8000";
const apiPaths = ["/orders", "/products", "/customers", "/charges", "/reset"];

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    proxy: Object.fromEntries(
      apiPaths.map((p) => [p, { target, changeOrigin: true }])
    ),
  },
});
