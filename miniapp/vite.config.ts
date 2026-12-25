import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const backend = 'http://127.0.0.1:8100' // docker compose, WEB_PORT

export default defineConfig({
  plugins: [react()],
  build: { target: ['es2020', 'safari15'] }, // Telegram opens inside older system browsers too
  server: { host: '127.0.0.1', port: 5190, strictPort: true, proxy: { '/api': backend, '/files': backend } },
})
