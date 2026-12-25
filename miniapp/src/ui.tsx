import { createContext, useCallback, useContext, useEffect, useId, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { ApiError } from './api'
import type { AppLang, DeckLang, Me, Order, TitleInfo, WorkKind } from './api'
import type { T } from './i18n'
import { haptic, tg } from './tg'
import type { Look } from './tg'

export type Route = { name: 'home' | 'form' | 'design' | 'orders' | 'settings' | 'balance' | 'work' | 'plan' } | { name: 'outline' | 'pay' | 'status' | 'materials'; id: string }
export interface Ctx {
  t: T; lang: AppLang; setLang(l: AppLang): void; look: Look; setLook(l: Look): void
  go(r: Route): void; back(): void; reset(r: Route): void
  toast(text: string, undo?: () => void): void
  me: Me | null; meError: ApiError | null; reloadMe(): void
  fail(e: unknown): void
}
export const AppCtx = createContext<Ctx | null>(null)
export const useApp = () => { const c = useContext(AppCtx); if (!c) throw new Error('no app context'); return c }

/** Loading, error and data of one request, with reload. */
export function useLoad<V>(load: () => Promise<V>, deps: unknown[]) {
  const [s, set] = useState<{ data?: V; error?: ApiError; loading: boolean }>({ loading: true })
  const [n, setN] = useState(0)
  // The caller lists what the request depends on
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const run = useCallback(load, deps)
  useEffect(() => {
    let live = true
    set((p) => ({ data: p.data, loading: true }))
    run().then((data) => live && set({ data, loading: false }), (e: unknown) => live && set({ error: e instanceof ApiError ? e : new ApiError('network'), loading: false }))
    return () => { live = false }
  }, [run, n])
  return { ...s, first: s.loading && s.data === undefined, reload: () => setN((x) => x + 1) }
}

const P = {
  home: <path d="M4 11.5 12 5l8 6.500V19a1 1 0 0 1-1 1h-4.500v-5.500h-5V20H5a1 1 0 0 1-1-1Z" />,
  orders: <><path d="M7 4h10a1.500 1.500 0 0 1 1.500 1.500V20l-3-2-3.500 2-3.500-2-3 2V5.500A1.500 1.500 0 0 1 7 4Z" /><path d="M9 9h6M9 13h4" /></>,
  globe: <><circle cx="12" cy="12" r="8.250" /><path d="M3.750 12h16.500M12 3.750c2.500 2.300 3.750 5 3.750 8.250S14.500 18 12 20.250C9.500 18 8.250 15.250 8.250 12S9.500 6 12 3.750Z" /></>,
  moon: <path d="M19.500 14.200A8 8 0 0 1 9.800 4.500a8 8 0 1 0 9.700 9.700Z" />,
  star: <path d="m12 4 2.400 5 5.600.700-4.100 3.800 1.100 5.500-5-2.800L7 19l1.100-5.500L4 9.700 9.600 9Z" />,
  gift: <><path d="M4.500 9.500h15v3h-15ZM6 12.500h12V20H6ZM12 9.500V20" /><path d="M12 9.500C9 9.500 7.500 8.300 7.500 6.700S10.800 4.500 12 9.500c1.200-5 4.500-4.400 4.500-2.800S15 9.500 12 9.500Z" /></>,
  shield: <><path d="M12 3.750 19 6.500v5c0 4.200-2.800 7.200-7 8.750-4.200-1.550-7-4.550-7-8.750v-5Z" /><path d="m9 12 2.200 2.200L15.200 10" /></>,
  coin: <><rect x="3.500" y="6" width="17" height="12" rx="2.500" /><circle cx="12" cy="12" r="2.500" /><path d="M6.500 12h.01M17.500 12h.01" /></>,
  gear: <><path d="M4 7.500h9M18 7.500h2M4 16.500h2M11 16.500h9" /><circle cx="15.500" cy="7.500" r="2.500" /><circle cx="8.500" cy="16.500" r="2.500" /></>,
  user: <><circle cx="12" cy="8.500" r="3.750" /><path d="M5 20c.6-3.700 3.400-5.500 7-5.500s6.400 1.800 7 5.500" /></>,
  next: <path d="m9.500 6 6 6-6 6" />, back: <path d="m14.500 6-6 6 6 6" />, down: <path d="m6 9.500 6 6 6-6" />,
  close: <path d="m7 7 10 10M17 7 7 17" />, check: <path d="m5 12.500 4.500 4.500L19 7.500" />,
  eye: <><path d="M3 12c2-4 5-6 9-6s7 2 9 6c-2 4-5 6-9 6s-7-2-9-6Z" /><circle cx="12" cy="12" r="2.750" /></>,
  clock: <><circle cx="12" cy="12" r="8.250" /><path d="M12 7.500V12l3 2" /></>,
  alert: <><path d="M12 4.500 20.500 19h-17Z" /><path d="M12 10v4M12 16.500h.01" /></>,
  trash: <path d="M5 7h14M10 7V4.500h4V7M7 7l.8 12.500h8.400L17 7M10.500 10.500v5.500M13.500 10.500v5.500" />,
  grip: <path d="M9 6.500h.01M15 6.500h.01M9 12h.01M15 12h.01M9 17.500h.01M15 17.500h.01" strokeWidth="2.750" />,
  plus: <path d="M12 5.500v13M5.500 12h13" />, minus: <path d="M5.500 12h13" />, redo: <path d="M19 12a7 7 0 1 1-2.200-5.100M19 4v4h-4" />,
  load: <path d="M12 4.500v10M7.500 10.500 12 15l4.500-4.500M5 19.500h14" />, slide: <><rect x="3.500" y="5" width="17" height="11.500" rx="2" /><path d="M12 16.500V20M8.500 20h7" /></>,
  doc: <><path d="M7 3.500h7l4.500 4.500v12a.5.500 0 0 1-.5.500H7a1.500 1.500 0 0 1-1.500-1.500V5A1.500 1.500 0 0 1 7 3.500Z" /><path d="M13.500 3.500V8.500h5M9 13h6M9 16.500h4" /></>,
  copy: <><rect x="8.500" y="8.500" width="11" height="11" rx="2" /><path d="M15.500 5.500v-1h-11v11h1" /></>,
  off: <path d="M4 4l16 16M8.500 15.500a5 5 0 0 1 7 0M5.500 12.200a9.500 9.500 0 0 1 4-2.300M14.500 9.900a9.500 9.500 0 0 1 4 2.300M12 19h.01" />,
  chat: <path d="M5.500 5h13A1.500 1.500 0 0 1 20 6.500v9a1.500 1.500 0 0 1-1.500 1.500H11l-4.500 3.500V17h-1A1.500 1.500 0 0 1 4 15.500v-9A1.500 1.500 0 0 1 5.500 5Z" />,
  cap: <path d="M2.500 9.500 12 5l9.500 4.500L12 14ZM6.500 11.800v4.200c1.500 1.400 3.300 2 5.500 2s4-.6 5.500-2v-4.200M21.500 9.500v5" />,
}
export type IconName = keyof typeof P
export const Icon = ({ n }: { n: IconName }) => <svg className="icon" viewBox="0 0 24 24" aria-hidden="true">{P[n]}</svg>
export const Mark = ({ size = 28 }: { size?: number }) => (
  <svg width={size} height={size} viewBox="0 0 512 512" aria-hidden="true"><rect width="512" height="512" rx="116" fill="var(--accent)" /><path transform="translate(-5 10)" d="M142 150l104 122L380 124M246 272v116" fill="none" stroke="var(--on-accent)" strokeWidth="56" strokeLinecap="round" strokeLinejoin="round" /></svg>
)

export function Top({ title, step, back }: { title: ReactNode; step?: string; back?: boolean }) {
  const { t, back: goBack } = useApp()
  const own = back && !tg // inside Telegram its native back button is shown instead
  return (
    <header className="top bar-bg">
      {own ? <button className="backb" onClick={goBack} aria-label={t.back}><Icon n="back" /></button> : <span />}
      <span className="ttl">{title}</span>
      <span className="stepno">{step}</span>
    </header>
  )
}
export const Big = ({ title, sub, aside }: { title: string; sub?: string; aside?: ReactNode }) => (
  <header className="big"><h1>{title}</h1>{aside && <span className="cap">{aside}</span>}{sub && <p className="sub">{sub}</p>}</header>
)

export type Tone = 'orange' | 'green' | 'blue' | 'indigo' | 'gray'
type CellProps = { icon: IconName; tone: Tone; title: string; sub?: string; value?: ReactNode; onClick?(): void; danger?: boolean }
export function Cell({ icon, tone, title, sub, value, onClick, danger }: CellProps) {
  const inside = <><span className={`tile ${tone}`}><Icon n={icon} /></span><span className="g"><b>{title}</b>{sub && <span className="cap block">{sub}</span>}</span>{value !== undefined && <span className="val">{value}</span>}{onClick && !danger && <Icon n="next" />}</>
  return onClick ? <button className={`cell ${danger ? 'danger' : ''}`} onClick={() => { haptic.tap(); onClick() }}>{inside}</button> : <div className="cell">{inside}</div>
}
export const Group = ({ label, children }: { label: string; children: ReactNode }) => <section className="sec"><div className="sec-h"><h2>{label}</h2></div><div className="list cells">{children}</div></section>

type BtnProps = { children: ReactNode; onClick(): void; kind?: 'pri' | 'soft' | 'danger'; busy?: boolean; disabled?: boolean }
export const Btn = ({ children, onClick, kind = 'pri', busy, disabled }: BtnProps) => (
  <button className={`btn ${kind}`} disabled={disabled || busy} aria-busy={busy} onClick={() => { haptic.press(); onClick() }}>{busy ? <span className="spin" /> : null}{children}</button>
)

export const Foot = ({ children, price }: { children: ReactNode; price?: ReactNode }) => (
  <div className="float bar-bg">{price && <div className="price" aria-live="polite">{price}</div>}{children}</div>
)

export const Steps = ({ n, all }: { n: number; all: number }) => (
  <div className="steps" role="progressbar" aria-valuemin={1} aria-valuemax={all} aria-valuenow={n} aria-label={`${n}/${all}`}>
    {Array.from({ length: all }, (_, i) => <i key={i} className={i < n ? 'on' : ''} />)}
  </div>
)

export const Sk = ({ w = '100%', h = 17, slide, r }: { w?: string; h?: number; slide?: boolean; r?: boolean }) => (
  <div className={`sk ${r ? 'r' : ''}`} style={slide ? { width: w, aspectRatio: '16/9' } : { width: w, height: h }} />
)
export const FormSk = () => <div className="pad form" aria-busy="true"><Sk w="60%" h={28} />{[52, 104, 52, 52].map((h, i) => <div key={i} className="stack8"><Sk w="30%" /><Sk h={h} r /></div>)}</div>

/** An empty 16:9 slide: the sign of everything that is not there yet. */
export const Blank = ({ small }: { small?: boolean }) => <span className={`blank ${small ? 'small' : ''}`} aria-hidden="true"><i /><i /></span>

/** The order's own slides (or pages) filling up. The server reports stages, not single slides, so a stage is all this shows: no invented percent. */
export function Frames({ count, stage, page }: { count: number; stage: 'queue' | 'text' | 'file'; page?: boolean }) {
  return <div className={`frames ${stage}`} aria-hidden="true">{Array.from({ length: Math.min(count, 30) }, (_, n) => <span key={n} className={`fr ${page ? 'page' : ''}`} style={{ '--n': n } as React.CSSProperties}><i /><i /></span>)}</div>
}

export function Msg({ icon, title, text, action, bad }: { icon?: IconName; title: string; text?: string; action?: ReactNode; bad?: boolean }) {
  return <div className="msg" role={bad ? 'alert' : undefined}>{icon ? <Icon n={icon} /> : <Blank />}<h2>{title}</h2>{text && <p className="sub">{text}</p>}{action && <div className="msg-a">{action}</div>}</div>
}
export function LoadError({ title, error, onRetry }: { title?: string; error?: ApiError; onRetry(): void }) {
  const { t } = useApp()
  if (error?.code === 'auth_invalid') return <Msg bad icon="user" title={t.authT} text={t.authX} />
  if (error?.code === 'user_blocked') return <Msg bad icon="alert" title={t.blockedT} text={t.blockedX} />
  if (error?.code === 'not_found') return <Msg bad icon="orders" title={t.status.missT} />
  return <Msg bad icon={error?.code === 'rate_limited' ? 'clock' : 'off'} title={title ?? t.errT} text={error?.code === 'rate_limited' ? t.slow : t.errX} action={<Btn kind="soft" onClick={onRetry}>{t.retry}</Btn>} />
}

type FieldProps = { label: string; value: string; onChange(v: string): void; max?: number; rows?: number; ph?: string; hint?: string; error?: string; count?: boolean; optional?: boolean; digits?: boolean }
export function Field({ label, value, onChange, max = 120, rows, ph, hint, error, count, optional, digits }: FieldProps) {
  const { t } = useApp()
  const id = useId()
  const a = { id, value, maxLength: max, placeholder: ph, 'aria-invalid': !!error, 'aria-describedby': error || hint ? `${id}-u` : undefined }
  return (
    <div className="field">
      <label htmlFor={id}>{label}{optional && <span className="cap"> {t.optional}</span>}</label>
      {rows ? <textarea {...a} rows={rows} onChange={(e) => onChange(e.target.value)} /> : <input {...a} inputMode={digits ? 'numeric' : undefined} autoComplete="off" onChange={(e) => onChange(e.target.value)} />}
      {(error || hint || count) && <div className="under"><span id={`${id}-u`} className={error ? 'err' : ''}>{error ?? hint}</span>{count && <span>{value.length}/{max}</span>}</div>}
    </div>
  )
}

export function Pick<V extends string>({ label, value, options, onChange, grid }: { label: string; value: V; options: [V, string, string?][]; onChange(v: V): void; grid?: boolean }) {
  return (
    <div className="field" role="radiogroup" aria-label={label}>
      <span className="lab">{label}</span>
      <div className={grid ? 'cards' : 'seg'}>
        {options.map(([v, a, b]) => <button key={v} role="radio" aria-checked={v === value} onClick={() => { haptic.tap(); onChange(v) }}><span>{a}</span>{b && <small>{b}</small>}</button>)}
      </div>
    </div>
  )
}

export function Sheet({ title, sub, onClose, children, action }: { title: string; sub?: string; onClose(): void; children: ReactNode; action?: ReactNode }) {
  const { t } = useApp()
  const box = useRef<HTMLDivElement>(null), start = useRef<number | null>(null)
  const close = useRef(onClose)
  close.current = onClose
  useEffect(() => {
    const before = document.activeElement as HTMLElement | null
    const main = document.querySelector<HTMLElement>('.scroll')
    if (main) main.inert = true
    box.current?.focus({ preventScroll: true })
    const key = (e: KeyboardEvent) => {
      if (e.key === 'Escape') close.current()
      if (e.key !== 'Tab' || !box.current) return
      const f = [...box.current.querySelectorAll<HTMLElement>('button,input,textarea')], i = f.indexOf(document.activeElement as HTMLElement)
      if (e.shiftKey ? i <= 0 : i === f.length - 1) { e.preventDefault(); f[e.shiftKey ? f.length - 1 : 0]?.focus() }
    }
    addEventListener('keydown', key)
    return () => { removeEventListener('keydown', key); if (main) main.inert = false; before?.focus({ preventScroll: true }) }
  }, [])
  const shift = (y: number) => { if (box.current) box.current.style.transform = y ? `translateY(${y}px)` : '' }
  // Outside the scrolling area, which is inert while a sheet is open
  return createPortal(
    <>
      <div className="scrim" onClick={onClose} />
      <div className="sheet" ref={box} role="dialog" aria-modal="true" aria-label={title} tabIndex={-1}>
        <div className="grab" onPointerDown={(e) => { start.current = e.clientY; e.currentTarget.setPointerCapture(e.pointerId) }}
          onPointerMove={(e) => { if (start.current !== null) shift(Math.max(0, e.clientY - start.current)) }}
          onPointerUp={(e) => { const d = e.clientY - (start.current ?? e.clientY); start.current = null; if (d > 90) onClose(); else shift(0) }}
          onPointerCancel={() => { start.current = null; shift(0) }} />
        <div className="sheet-h"><div className="g"><h2>{title}</h2>{sub && <span className="sub">{sub}</span>}</div><button className="round" onClick={onClose} aria-label={t.close}><Icon n="close" /></button></div>
        <div className="body">{children}</div>
        {action && <div className="act">{action}</div>}
      </div>
    </>, document.querySelector('.app') ?? document.body)
}

export type Shot = 'title' | 'columns' | 'data' | 'summary'
export const SHOTS: Shot[] = ['title', 'columns', 'data', 'summary']
export const Slide = ({ theme, shot = 'title', small, lazy = small, alt = '' }: { theme: string; shot?: Shot; small?: boolean; lazy?: boolean; alt?: string }) => (
  <img className="slide" src={`/themes/${theme}/${shot}${small ? '-s' : ''}.webp`} width={small ? 320 : 960} height={small ? 180 : 540} alt={alt} loading={lazy ? 'lazy' : 'eager'} decoding="async" draggable={false} />
)

const TONE: Record<Order['status'], string> = { draft: '', outline_ready: '', awaiting_payment: 'wait', queued: 'go', generating: 'go', done: 'ok', failed: 'bad', rejected: 'bad', expired: '', refunded: '', cancelled: '', review: 'go', preview: 'go' }
/** "12 slides" or "Coursework, 30 pages" */
export const size = (o: Order, t: T) => (o.product === 'coursework' ? `${t.work.kinds[o.work.kind]}, ${t.pages(o.slides_count)}` : t.slides(o.slides_count))
export const isDraft = (o: Order) => o.status === 'draft' || o.status === 'outline_ready'
export function OrderRow({ o, onOpen, onDelete }: { o: Order; onOpen(o: Order): void; onDelete?(o: Order): void }) {
  const { t } = useApp()
  return (
    <div className="row-w">
      <button className="row" onClick={() => { haptic.tap(); onOpen(o) }}>
        <span className="thumb">{o.theme ? <Slide theme={o.theme} small /> : <span className="thumb-doc"><Icon n={o.product === 'coursework' ? 'doc' : 'slide'} /></span>}</span>
        <span className="g"><b className="clamp">{o.topic}</b><span className="cap block">{o.number ? `${o.number} · ` : ''}{size(o, t)}</span>
          <span className={`st ${TONE[o.status]}`}>{t.status.names[o.status]}</span></span>
        {!onDelete && <Icon n="next" />}
      </button>
      {onDelete && <button className="round del" aria-label={`${o.topic}, ${t.orders.del}`} onClick={() => onDelete(o)}><Icon n="trash" /></button>}
    </div>
  )
}

/** Opens the admin chat with a ready message. Until the admin account is set, says so instead. */
export function useAdminChat() {
  const { t, me, toast } = useApp()
  return (message: string, url?: string) => {
    const admin = me?.support.admin_username
    const link = url || (admin ? `https://t.me/${admin}?text=${encodeURIComponent(message)}` : '')
    if (!link) toast(t.pay.noAdmin)
    else if (tg) tg.openTelegramLink(link)
    else open(link, '_blank', 'noopener')
  }
}

const PAGE: Record<DeckLang, { state: string; who: (d: string, c: string, g: string) => string; of: (n: string) => string; subject: (s: string) => string; about: string; kind: Record<WorkKind, string>; lead: string; year: string }> = {
  'uz-Latn': { state: 'O‘ZBEKISTON RESPUBLIKASI OLIY TA’LIM, FAN VA INNOVATSIYALAR VAZIRLIGI', who: (d, c, g) => `“${d}” yo‘nalishi ${c}-kurs ${g} talabasi`, of: (n) => `${n}ning`, subject: (x) => `${x} fanidan`, about: 'mavzusidagi', kind: { kurs: 'KURS ISHI', mustaqil: 'MUSTAQIL ISH', loyiha: 'LOYIHA ISHI' }, lead: 'Ilmiy rahbar', year: 'yil' },
  'uz-Cyrl': { state: 'ЎЗБЕКИСТОН РЕСПУБЛИКАСИ ОЛИЙ ТАЪЛИМ, ФАН ВА ИННОВАЦИЯЛАР ВАЗИРЛИГИ', who: (d, c, g) => `“${d}” йўналиши ${c}-курс ${g} талабаси`, of: (n) => `${n}нинг`, subject: (x) => `${x} фанидан`, about: 'мавзусидаги', kind: { kurs: 'КУРС ИШИ', mustaqil: 'МУСТАҚИЛ ИШ', loyiha: 'ЛОЙИҲА ИШИ' }, lead: 'Илмий раҳбар', year: 'йил' },
  ru: { state: 'РЕСПУБЛИКА УЗБЕКИСТАН МИНИСТЕРСТВО ВЫСШЕГО ОБРАЗОВАНИЯ, НАУКИ И ИННОВАЦИЙ', who: (d, c, g) => `Направление «${d}», ${c}-й курс, группа ${g}`, of: (n) => `Выполнил(а): ${n}`, subject: (x) => `по предмету «${x}»`, about: '', kind: { kurs: 'КУРСОВАЯ РАБОТА', mustaqil: 'САМОСТОЯТЕЛЬНАЯ РАБОТА', loyiha: 'ПРОЕКТНАЯ РАБОТА' }, lead: 'Научный руководитель', year: '' },
  en: { state: 'REPUBLIC OF UZBEKISTAN MINISTRY OF HIGHER EDUCATION, SCIENCE AND INNOVATION', who: (d, c, g) => `Programme “${d}”, year ${c}, group ${g}`, of: (n) => `Student: ${n}`, subject: (x) => `Subject: ${x}`, about: '', kind: { kurs: 'COURSE PAPER', mustaqil: 'INDEPENDENT WORK', loyiha: 'PROJECT WORK' }, lead: 'Supervisor', year: '' },
}
/** The title page as it will be printed; empty answers stay visible as lines. */
export function Paper({ info, language, kind, subject, topic }: { info: TitleInfo; language: DeckLang; kind: WorkKind; subject: string; topic: string }) {
  const p = PAGE[language], line = (v: string, n = 14) => v.trim() || '_'.repeat(n)
  return (
    <div className="paper" aria-hidden="true"><div className="sheet-a4">
      <p>{p.state}</p><p>{line(info.university, 30).toUpperCase()}</p><p>{line(info.faculty, 16).toUpperCase()}</p>{info.department.trim() && <p>{info.department.toUpperCase()}</p>}
      <section><p>{p.who(line(info.direction, 10), line(info.course, 2), line(info.group, 6))}</p><p>{p.of(line(info.name, 20))}</p><p>{p.subject(subject)}</p><p className="paper-t">“{topic}”</p>{p.about && <p>{p.about}</p>}</section>
      <strong>{p.kind[kind]}</strong>
      <p className="paper-l"><span>{p.lead}:</span><span>{line(info.lead, 16)}</span></p>
      <footer>{line(info.city, 10)} – {new Date().getFullYear()} {p.year}</footer>
    </div></div>
  )
}
