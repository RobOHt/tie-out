import react from '@vitejs/plugin-react'
import { defineConfig, type Plugin } from 'vite'

// The styles go into the page itself, so nobody sees it bare while a new version is still spreading.
const stylesInside: Plugin = {
  name: 'styles-inside',
  enforce: 'post',
  generateBundle(_, bundle) {
    const page = Object.values(bundle).find((f) => f.fileName === 'index.html')
    for (const [name, file] of Object.entries(bundle)) {
      if (!name.endsWith('.css') || file.type !== 'asset' || page?.type !== 'asset') continue
      const link = new RegExp(`<link[^>]+${name.split('/').pop()}"[^>]*>`)
      const html = String(page.source)
      if (!link.test(html)) throw new Error('stylesheet link not found')
      page.source = html.replace(link, () => `<style>${String(file.source)}</style>`)
      delete bundle[name]
    }
  },
}

export default defineConfig({
  plugins: [react(), stylesInside],
  build: { target: 'es2022', chunkSizeWarningLimit: 900 },
  server: { proxy: { '/api': 'http://127.0.0.1:8787' } },
})
