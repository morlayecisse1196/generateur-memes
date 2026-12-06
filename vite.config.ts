import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // Une archive en cours d'écriture est verrouillée par Windows.
    // L'observateur de Vite s'y casse (EBUSY) et emporte le serveur avec lui.
    watch: { ignored: ['**/*.zip'] },
  },
})
