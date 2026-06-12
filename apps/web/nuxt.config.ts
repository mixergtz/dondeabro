export default defineNuxtConfig({
  devtools: { enabled: true },

  css: ['maplibre-gl/dist/maplibre-gl.css'],

  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE ?? 'http://localhost:8000',
    },
  },

  vite: {
    optimizeDeps: {
      include: ['maplibre-gl'],
    },
  },
})
