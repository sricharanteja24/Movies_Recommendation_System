import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // Proxy API requests to the FastAPI backend during development
      '/search': 'http://localhost:8000',
      '/movie': 'http://localhost:8000',
      '/recommend': 'http://localhost:8000',
    },
  },
})
