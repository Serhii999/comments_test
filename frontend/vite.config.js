import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  server: {
    host: "0.0.0.0",
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": process.env.VITE_PROXY_TARGET || "http://backend:8000",
    },
    watch: {
      usePolling: true,
    },
  },
});
