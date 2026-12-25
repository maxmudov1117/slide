import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'
import './tokens.css'
import './app.css'
import { tg } from './tg'

tg?.ready()
tg?.expand()
tg?.disableVerticalSwipes?.() // dragging outline items must not close the app
const root = document.getElementById('root')
if (root) createRoot(root).render(<StrictMode><App /></StrictMode>)
