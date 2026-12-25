import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'
import './tokens.css'
import './app.css'
import { applyText, tg } from './tg'

tg?.ready()
tg?.expand()
tg?.disableVerticalSwipes?.() // dragging outline items must not close the app
applyText()
document.addEventListener('visibilitychange', () => { if (!document.hidden) applyText() }) // the size may be changed in the phone's settings meanwhile
const root = document.getElementById('root')
if (root) createRoot(root).render(<StrictMode><App /></StrictMode>)
