import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

function suppressEpipe(server) {
  server.ws?.on('connection', (socket) => {
    socket.on('error', (err) => { if (err.code !== 'EPIPE') server.ws.emit('error', err); })
  })
  server.ws?.on('error', (err) => { if (err.code !== 'EPIPE') console.error(err) })
}

export default defineConfig({
  plugins: [react(), tailwindcss(), { name: 'suppress-epipe', configureServer: suppressEpipe }],
  server: {
    proxy: {
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
        configure: (proxy) => {
          proxy.on('error', (err) => {
            if (err.code === 'EPIPE') return;
            console.error('ws proxy error:', err);
          });
          proxy.on('proxyReqWs', (req) => {
            req.on('error', (err) => {
              if (err.code === 'EPIPE') return;
              console.error('ws proxy request error:', err);
            });
            req.socket?.on('error', (err) => {
              if (err.code === 'EPIPE') return;
              console.error('ws proxy socket error:', err);
            });
          });
        },
      },
      '/health': { target: 'http://localhost:8000', changeOrigin: true },
      '/logs': { target: 'http://localhost:8000', changeOrigin: true },
      '/messages': { target: 'http://localhost:8000', changeOrigin: true },
      '/conversations': { target: 'http://localhost:8000', changeOrigin: true },
      '/metrics': { target: 'http://localhost:8000', changeOrigin: true },
    },
  },
})
