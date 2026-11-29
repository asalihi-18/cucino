import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // /api/... wird an das Python-Backend weitergeleitet
    proxy: { "/api": "http://localhost:8000" },
  },
});
