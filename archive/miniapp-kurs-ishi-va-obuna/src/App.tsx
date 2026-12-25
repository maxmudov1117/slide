import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import type { AppLang, Brief } from './api'
import { DraftCtx, WorkCtx, emptyDraft, emptyWork } from './draft'
import type { Draft, WorkDraft } from './draft'
import { dict } from './i18n'
import { Plans, Settings } from './screens/Account'
import { Design } from './screens/Design'
import { Form } from './screens/Form'
import { Home } from './screens/Home'
import { Orders, Pay, StatusView } from './screens/Orders'
import { Outline } from './screens/Outline'
import { Welcome } from './screens/Welcome'
import { Work, WorkOutline } from './screens/Work'
import { applyLook, haptic, tg } from './tg'
import type { Look } from './tg'
import { AppCtx, Icon } from './ui'
import type { Ctx, IconName, Route } from './ui'

const read = <V,>(k: string, or: V): V => { try { return (JSON.parse(localStorage.getItem(k) ?? 'null') as V | null) ?? or } catch { return or } }
const write = (k: string, v: unknown) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* private mode */ } }
const TABS: [Extract<Route['name'], 'home' | 'orders' | 'plan' | 'settings'>, IconName][] = [['home', 'home'], ['orders', 'orders'], ['plan', 'plan'], ['settings', 'gear']]
const isTab = (r: Route) => TABS.some(([n]) => n === r.name)

export function App() {
  const [lang, setLangS] = useState<AppLang>(() => read('yopdim-lang', tg?.initDataUnsafe.user?.language_code === 'ru' ? 'ru' : 'uz'))
  const [look, setLookS] = useState<Look>(() => read('yopdim-look', 'auto'))
  const [seen, setSeen] = useState(() => read('yopdim-seen', false))
  const [stack, setStack] = useState<Route[]>([{ name: 'home' }])
  const [draft, setDraft] = useState<Draft>(() => read('yopdim-draft-2', emptyDraft(lang === 'ru' ? 'ru' : 'uz-Latn')))
  const [work, setWork] = useState<WorkDraft>(() => read('yopdim-work-1', emptyWork(lang === 'ru' ? 'ru' : 'uz-Latn')))
  const [note, setNote] = useState<{ text: string; undo?: () => void; n: number } | null>(null)
  const [dir, setDir] = useState<'in' | 'out' | 'tab'>('tab')
  const route = stack[stack.length - 1]
  const t = dict[lang]

  useEffect(() => { document.documentElement.lang = lang; write('yopdim-lang', lang) }, [lang])
  useEffect(() => {
    applyLook(look); write('yopdim-look', look)
    const again = () => applyLook(look)
    tg?.onEvent('themeChanged', again)
    const m = matchMedia('(prefers-color-scheme: dark)')
    m.addEventListener('change', again)
    return () => m.removeEventListener('change', again)
  }, [look])
  useEffect(() => { write('yopdim-draft-2', draft) }, [draft])
  useEffect(() => { write('yopdim-work-1', work) }, [work])
  useEffect(() => { if (!note) return; const h = setTimeout(() => setNote(null), note.undo ? 5000 : 2800); return () => clearTimeout(h) }, [note])

  const patch = useCallback((p: Partial<Draft>) => setDraft((d) => ({ ...d, ...p })), [])
  const brief = useCallback((p: Partial<Brief>) => setDraft((d) => ({ ...d, brief: { ...d.brief, ...p } })), [])
  const clear = useCallback(() => setDraft((d) => emptyDraft(d.brief.language)), [])

  const patchWork = useCallback((p: Partial<WorkDraft>) => setWork((d) => ({ ...d, ...p })), [])
  const clearWork = useCallback((everything?: boolean) => setWork((d) => emptyWork(d.brief.language, everything ? undefined : d.title)), [])

  const back = useCallback(() => {
    setDir('out')
    if (route.name === 'work' && work.step > 1) { patchWork({ step: work.step === 3 ? 2 : 1 }); return }
    if (route.name === 'form' && draft.step === 2) { patch({ step: 1 }); return }
    setStack((s) => (s.length > 1 ? s.slice(0, -1) : [{ name: 'home' }]))
  }, [route.name, draft.step, patch, work.step, patchWork])
  const go = useCallback((r: Route) => { setDir(isTab(r) ? 'tab' : 'in'); setStack((s) => (isTab(r) ? (r.name === 'home' ? [r] : [{ name: 'home' }, r]) : [...s, r])) }, [])
  const reset = useCallback((r: Route) => { setDir('in'); setStack(r.name === 'home' ? [r] : [{ name: 'home' }, r]) }, [])
  const toast = useCallback((text: string, undo?: () => void) => setNote({ text, undo, n: Date.now() }), [])

  const needBack = seen && !isTab(route)
  useEffect(() => {
    if (!tg) return
    if (needBack) tg.BackButton.show()
    else tg.BackButton.hide()
    tg.BackButton.onClick(back)
    return () => tg?.BackButton.offClick(back)
  }, [needBack, back])

  // Screen readers and keyboards start at the top of a new screen
  const main = useRef<HTMLElement>(null), key = `${route.name}${'id' in route ? route.id : ''}`
  useEffect(() => { main.current?.focus({ preventScroll: true }) }, [key])

  const ctx = useMemo<Ctx>(() => ({ t, lang, setLang: setLangS, look, setLook: setLookS, go, back, reset, toast }), [t, lang, look, go, back, reset, toast])
  const screen = () => {
    switch (route.name) {
      case 'home': return <Home />
      case 'form': return <Form />
      case 'design': return <Design />
      case 'outline': return <Outline />
      case 'orders': return <Orders />
      case 'plan': return <Plans />
      case 'settings': return <Settings />
      case 'work': return <Work />
      case 'workOutline': return <WorkOutline />
      case 'pay': return <Pay id={route.id} />
      case 'status': return <StatusView id={route.id} />
    }
  }
  return (
    <AppCtx.Provider value={ctx}><DraftCtx.Provider value={{ draft, patch, brief, clear }}><WorkCtx.Provider value={{ work, patchWork, clearWork }}>
      <div className="app">
        {!seen ? <Welcome onStart={() => { write('yopdim-seen', true); brief({ language: lang === 'ru' ? 'ru' : 'uz-Latn' }); setWork(emptyWork(lang === 'ru' ? 'ru' : 'uz-Latn')); setSeen(true) }} />
          : <main key={key} ref={main} tabIndex={-1} className={`view ${dir}`}>{screen()}</main>}
        {seen && isTab(route) && <nav className="tabs glass">{TABS.map(([n, i]) => <button key={n} aria-current={route.name === n ? 'page' : undefined} onClick={() => { haptic.tap(); go({ name: n }) }}><Icon n={i} /><span>{t.tabs[n]}</span></button>)}</nav>}
        {note && <div key={note.n} className={`toast ${isTab(route) ? '' : 'low'}`} role="status">{note.text}{note.undo && <button onClick={() => { note.undo?.(); setNote(null) }}>{t.undo}</button>}</div>}
      </div>
    </WorkCtx.Provider></DraftCtx.Provider></AppCtx.Provider>
  )
}
