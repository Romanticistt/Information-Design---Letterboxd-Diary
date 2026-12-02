import { mount } from 'svelte'
// fonts are bundled into the page, so it looks the same offline and never waits on a font server (woff2 only: fonts.css)
import './fonts.css'
import './app.css'
import App from './App.svelte'

const app = mount(App, {
  target: document.getElementById('app'),
})

export default app
