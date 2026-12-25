import { Fragment, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { ApiError, api } from './api'
import type { AppLang, Brief, DeckLang, Me } from './api'
import { DraftCtx, WorkCtx, emptyDraft, emptyWork, newDraft, newWork } from './draft'
import type { Draft, WorkDraft } from './draft'
import { dict } from './i18n'
import { Settings } from './screens/Account'
import { Balance } from './screens/Balance'
import { Design } from './screens/Design'
import { Materials } from './screens/Extra'
import { Form } from './screens/Form'
import { Home } from './screens/Home'
import { Orders, Pay, StatusView } from './screens/Orders'
import { Outline } from './screens/Outline'
import { Plan } from './screens/Plan'
import { Welcome } from './screens/Welcome'
import { Work } from './screens/Work'
import { applyLook, haptic, tg } from './tg'
import type { Look } from './tg'
import { AppCtx, Cell, Icon, Sheet } from './ui'
import type { Ctx, IconName, Route } from './ui'

const read = <V,>(k: string, or: V): V => { try { return (JSON.parse(localStorage.getItem(k) ?? 'null') as V | null) ?? or } catch { return or } }
const write = (k: string, v: unknown) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* private mode */ } }
const TABS: [Extract<Route['name'], 'home' | 'orders' | 'settings'>, IconName][] = [['home', 'home'], ['orders', 'orders'], ['settings', 'user']]
const isTab = (r: Route) => TABS.some(([n]) => n === r.name)

const deckLang = (l: AppLang): DeckLang => (l === 'uz' ? 'uz-Latn' : l)
const query = new URLSearchParams(location.search), linked = query.get('order'), toPlan = query.get('open') === 'plan' // buttons in the bot

export function App() {
  const [lang, setLangS] = useState<AppLang>(() => read('yopdim-lang', tg?.initDataUnsafe.user?.language_code === 'ru' ? 'ru' : 'uz'))
  const [look, setLookS] = useState<Look>(() => read('yopdim-look-2', 'dark'))
  const [seen, setSeen] = useState(() => read('yopdim-seen', !!linked || toPlan))
  const [stack, setStack] = useState<Route[]>(() => (linked ? [{ name: 'home' }, { name: 'status', id: linked }] : toPlan ? [{ name: 'home' }, { name: 'plan' }] : [{ name: 'home' }]))
  const [draft, setDraft] = useState<Draft>(() => read('yopdim-draft-3', emptyDraft(deckLang(lang))))
  const [work, setWork] = useState<WorkDraft>(() => read('yopdim-work-3', emptyWork(deckLang(lang))))
  const [making, setMaking] = useState(false)
  const [me, setMe] = useState<Me | null>(null)
  const [note, setNote] = useState<{ text: string; undo?: () => void; n: number } | null>(null)
  const [dir, setDir] = useState<'in' | 'out' | 'tab'>('tab')
  const route = stack[stack.length - 1]
  const t = dict[lang]

  useEffect(() => { document.documentElement.lang = lang; write('yopdim-lang', lang) }, [lang])
  const [meError, setMeError] = useState<ApiError | null>(null)
  const reloadMe = useCallback(() => { api.me().then((x) => { setMe(x); setMeError(null) }, (e: unknown) => setMeError(e instanceof ApiError ? e : new ApiError('network'))) }, [])
  useEffect(() => { reloadMe(); api.event('app_open') }, [reloadMe])
  const told = useRef('')
  useEffect(() => { // the bot writes in the language of the app
    if (!me || !seen || me.language === lang || told.current === lang) return
    told.current = lang
    api.update({ language: lang }).then(setMe, () => undefined)
  }, [me, lang, seen])
  useEffect(() => {
    applyLook(look); write('yopdim-look-2', look)
    const again = () => applyLook(look)
    tg?.onEvent('themeChanged', again)
    const m = matchMedia('(prefers-color-scheme: dark)')
    m.addEventListener('change', again)
    return () => m.removeEventListener('change', again)
  }, [look])
  useEffect(() => { write('yopdim-draft-3', draft) }, [draft])
  useEffect(() => { write('yopdim-work-3', work) }, [work])
  useEffect(() => { if (!note) return; const h = setTimeout(() => setNote(null), note.undo ? 5000 : 2800); return () => clearTimeout(h) }, [note])

  const patch = useCallback((p: Partial<Draft>) => setDraft((d) => ({ ...d, ...p })), [])
  const brief = useCallback((p: Partial<Brief>) => setDraft((d) => ({ ...d, brief: { ...d.brief, ...p } })), [])
  const clear = useCallback(() => setDraft((d) => emptyDraft(d.brief.language)), [])

  const back = useCallback(() => {
    setDir('out')
    if (route.name === 'work' && work.step > 1) { setWork((d) => ({ ...d, step: d.step === 3 ? 2 : 1 })); return }
    if (route.name === 'form' && draft.step === 2) { patch({ step: 1 }); return }
    setStack((s) => (s.length > 1 ? s.slice(0, -1) : [{ name: 'home' }]))
  }, [route.name, draft.step, work.step, patch])
  const go = useCallback((r: Route) => { setDir(isTab(r) ? 'tab' : 'in'); setStack((s) => (isTab(r) ? (r.name === 'home' ? [r] : [{ name: 'home' }, r]) : [...s, r])) }, [])
  const reset = useCallback((r: Route) => { setDir('in'); setStack(r.name === 'home' ? [r] : [{ name: 'home' }, r]) }, [])
  const toast = useCallback((text: string, undo?: () => void) => setNote({ text, undo, n: Date.now() }), [])
  const fail = useCallback((e: unknown) => {
    const code = e instanceof ApiError ? e.code : 'server'
    haptic.bad()
    toast(code === 'rate_limited' ? t.slow : code === 'auth_invalid' ? `${t.authT}. ${t.authX}` : code === 'user_blocked' ? t.blockedT : code === 'too_many_pending' ? t.outline.pending : code === 'rewrite_limit' ? t.work.reLimit : code === 'too_many_queued' ? t.plan.queued : code === 'period_already_scheduled' ? t.plan.already : code === 'low_balance' ? t.balance.low : code === 'balance_left' ? t.balance.left : code === 'outline_limit' ? t.outline.limitX : `${t.errT}. ${t.errX}`)
  }, [t, toast])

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

  const ctx = useMemo<Ctx>(() => ({ t, lang, setLang: setLangS, look, setLook: setLookS, go, back, reset, toast, me, meError, reloadMe, fail }), [t, lang, look, go, back, reset, toast, me, meError, reloadMe, fail])
  const screen = () => {
    switch (route.name) {
      case 'home': return <Home />
      case 'form': return <Form />
      case 'design': return <Design />
      case 'outline': return <Outline id={route.id} />
      case 'orders': return <Orders />
      case 'materials': return <Materials id={route.id} />
      case 'work': return <Work />
      case 'plan': return <Plan />
      case 'balance': return <Balance />
      case 'settings': return <Settings />
      case 'pay': return <Pay id={route.id} />
      case 'status': return <StatusView id={route.id} />
    }
  }
  return (
    <AppCtx.Provider value={ctx}><DraftCtx.Provider value={{ draft, patch, brief, clear }}><WorkCtx.Provider value={{ work, setWork }}>
      <div className="app">
        {!seen ? <Welcome onStart={() => { write('yopdim-seen', true); brief({ language: deckLang(lang) }); setWork(emptyWork(deckLang(lang))); setSeen(true) }} />
          : <main key={key} ref={main} tabIndex={-1} className={`view ${dir}`}>{screen()}</main>}
        {seen && isTab(route) && <nav className="tabs bar-bg">{TABS.map(([n, i], at) => <Fragment key={n}>{at === 1 && <button onClick={() => { haptic.press(); setMaking(true) }}><span className="plus"><Icon n="plus" /></span><span>{t.tabs.make}</span></button>}<button aria-current={route.name === n ? 'page' : undefined} onClick={() => { haptic.tap(); go({ name: n }) }}><Icon n={i} /><span>{t.tabs[n]}</span></button></Fragment>)}</nav>}
        {making && <Sheet title={t.home.what} onClose={() => setMaking(false)}><div className="list cells">
          <Cell icon="slide" tone="green" title={t.home.order} sub={me?.has_free && !me.subscription ? t.home.freeNote : t.home.slidesX} onClick={() => { setMaking(false); setDraft(newDraft); go({ name: 'form' }) }} />
          <Cell icon="doc" tone="blue" title={t.work.title} sub={t.work.card} onClick={() => { setMaking(false); setWork(newWork); go({ name: 'work' }) }} />
        </div></Sheet>}
        {note && <div key={note.n} className={`toast ${isTab(route) ? '' : 'low'}`} role="status">{note.text}{note.undo && <button onClick={() => { note.undo?.(); setNote(null) }}>{t.undo}</button>}</div>}
      </div>
    </WorkCtx.Provider></DraftCtx.Provider></AppCtx.Provider>
  )
}
