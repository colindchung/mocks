import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Same-origin proxy to the backend — no CORS to configure.
const target = process.env.API_PROXY || "http://localhost:8000";
const apiPaths = ["/recommendations", "/users", "/health"];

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
