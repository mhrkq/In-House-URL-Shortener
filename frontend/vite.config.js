import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  base: '/ihurls/',
  plugins: [react()],
  server: {
    port: 80,
    // port: 5173
    host: 'localhost'
  }
})