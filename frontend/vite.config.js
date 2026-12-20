// frontend/vite.config.js
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { VitePWA } from "vite-plugin-pwa";

const apiOrigin = process.env.SAHAYAK_API_ORIGIN || "http://127.0.0.1:8000";
const allowedHosts = (process.env.SAHAYAK_ALLOWED_HOSTS || "").split(",").map(host => host.trim()).filter(Boolean);

export default defineConfig({
  base: process.env.SAHAYAK_BASE_PATH || "/",
  plugins: [
    react(),
    ...((process.env.VITE_SHOWCASE_DEMO === "true" || process.env.VITE_HOSTED_DEMO === "true") ? [] : [VitePWA({
      registerType: 'autoUpdate',
      injectRegister: 'auto',
      manifest: {
        name: 'Sahayak — Disaster Resilience',
        short_name: 'Sahayak',
        description: 'Offline-first AI disaster response for rural India',
        theme_color: '#0f172a',
        background_color: '#f1f5f9',
        display: 'standalone',
        orientation: 'portrait',
        start_url: '/',
        icons: [
          {
            src: 'icon-192.png',
            sizes: '192x192',
            type: 'image/png'
          },
          {
            src: 'icon-512.png',
            sizes: '512x512',
            type: 'image/png'
          },
          {
            src: 'icon-512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'any maskable'
          }
        ]
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
        runtimeCaching: [
          {
            urlPattern: /^https:\/\/[a-c]\.tile\.openstreetmap\.org\/.*/i,
            handler: 'CacheFirst',
            options: {
              cacheName: 'map-tiles',
              expiration: { maxEntries: 500, maxAgeSeconds: 60 * 60 * 24 * 365 },
              cacheableResponse: { statuses: [0, 200] }
            }
          }
        ]
      }
    })])
  ],
  server: {
    allowedHosts,
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      '/alerts':       { target: apiOrigin, changeOrigin: true },
      '/stream':       { target: apiOrigin, changeOrigin: true },
      '/instructions': { target: apiOrigin, changeOrigin: true },
      '/manual-alert': { target: apiOrigin, changeOrigin: true },
      '/demo':         { target: apiOrigin, changeOrigin: true },
      '/ask':          { target: apiOrigin, changeOrigin: true },
      '/health':       { target: apiOrigin, changeOrigin: true },
      '/serial':       { target: apiOrigin, changeOrigin: true },
      '/ollama':       { target: apiOrigin, changeOrigin: true },
      '/situation':    { target: apiOrigin, changeOrigin: true },
      '/nodes':        { target: apiOrigin, changeOrigin: true },
    }
  },
});
