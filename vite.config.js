import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import { viteSingleFile } from 'vite-plugin-singlefile'

// two builds of the same page:
//   npm run build      -> dist/index.html, one self-contained file (fonts and paintings inlined) to open or send anywhere
//   npm run build:web  -> dist-web/, a page plus separate, cacheable files: the page shows sooner when it is online
export default defineConfig(({ mode }) => mode === 'web'
  ? { base: './', plugins: [svelte()], build: { outDir: 'dist-web', assetsInlineLimit: 4096 } }
  : { plugins: [svelte(), viteSingleFile()] })
