import { useCallback, useEffect, useRef, useState } from 'react'
import { ApiError, api } from '../api'
import type { Outline as Plan, OutlineItem } from '../api'
import { emptyWork, useDraft, useWork } from '../draft'
import { sum } from '../i18n'
import { PriceTag } from '../price'
import { askToWrite, haptic } from '../tg'
import { SourceList } from './Extra'
import { Btn, Foot, Icon, LoadError, Msg, Sheet, Sk, Top, useApp } from '../ui'

type Trouble = 'failed' | 'refused' | 'limit' | ApiError
const POLL = 2000, SAVE_AFTER = 800

/** The free result the student sees before paying: every row is a slide with its title and a line of content. */
export function Outline({ id }: { id: string }) {
  const { t, toast, go, reset, fail, me, reloadMe } = useApp()
  const { patch, clear } = useDraft(), { setWork } = useWork()
  const [plan, setPlan] = useState<Plan | null>(null), [items, setItems] = useState<OutlineItem[]>([])
  const [trouble, setTrouble] = useState<Trouble | null>(null), [making, setMaking] = useState(false)
  const [edit, setEdit] = useState<string | null>(null), [ask, setAsk] = useState(false), [sending, setSending] = useState(false)
  const [found, setFound] = useState(false)
  const [state, setState] = useState<'' | 'saving' | 'saved' | 'failed'>('')

  // ── getting the outline ──
  const live = useRef(true)
  useEffect(() => { live.current = true; return () => { live.current = false } }, [])
  const take = useCallback((p: Plan) => {
    if (!live.current) return
    if (p.status === 'pending') { setMaking(true); return }
    setMaking(false); setPlan(p)
    if (p.status === 'ready') { setItems(p.items); setTrouble(null); haptic.good() } else if (p.status !== 'empty') setTrouble(p.status)
  }, [])
  const make = useCallback(async () => {
    setAsk(false); setTrouble(null); setMaking(true); setEdit(null); setState('')
    try { take(await api.makeOutline(id)) } catch (e) {
      if (!live.current) return
      setMaking(false)
      if (e instanceof ApiError && (e.code === 'outline_limit' || e.code === 'regenerate_limit')) setTrouble('limit')
      else setTrouble(e instanceof ApiError && e.code === 'ai_unavailable' ? 'failed' : e instanceof ApiError ? e : 'failed')
    }
  }, [id, take])
  const first = useCallback(async () => {
    setTrouble(null)
    try { const p = await api.outline(id); if (live.current) setPlan(p); if (p.status === 'empty') await make(); else take(p) } catch (e) { if (live.current) setTrouble(e instanceof ApiError ? e : 'failed') }
  }, [id, make, take])
  useEffect(() => { void first() }, [first])
  useEffect(() => {
    if (!making) return
    const h = setInterval(() => { api.outline(id).then(take, () => undefined) }, POLL)
    return () => clearInterval(h)
  }, [making, id, take])

  // ── saving: one request at a time, always with the newest text ──
  const wanted = useRef<OutlineItem[] | null>(null), timer = useRef(0), running = useRef<Promise<boolean> | null>(null)
  const unnamed = t.outline.unnamed
  const flush = useCallback((): Promise<boolean> => {
    clearTimeout(timer.current)
    if (!wanted.current && !running.current) return Promise.resolve(true)
    running.current ??= (async () => {
      let ok = true
      while (wanted.current && ok) {
        const rows = wanted.current.map((x) => ({ ...x, title: x.title.trim() || unnamed, body: x.body.trim() }))
        const sent = wanted.current
        if (live.current) setState('saving')
        try {
          const p = await api.editOutline(id, rows)
          if (wanted.current === sent) wanted.current = null
          if (live.current) { setPlan(p); setState('saved') }
        } catch { ok = false; if (live.current) setState('failed') }
      }
      running.current = null
      return ok
    })()
    return running.current
  }, [id, unnamed])
  useEffect(() => () => { void flush() }, [flush]) // leaving the screen does not lose the last words
  const put = (next: OutlineItem[], now = false) => {
    setItems(next); wanted.current = next; setState('')
    clearTimeout(timer.current)
    if (now) void flush()
    else timer.current = window.setTimeout(() => void flush(), SAVE_AFTER)
  }

  // ── editing ──
  const work = plan?.product === 'coursework', note = work ? t.work : t.outline
  const kind = (i: number) => items[i]?.kind
  /** Slides: only the first and the last stay in place. Coursework: sections move, and only inside their chapter. */
  const fixed = (i: number) => (work ? kind(i) !== 'section' : i === 0 || i === items.length - 1)
  const editable = (i: number) => !work || kind(i) === 'section' || kind(i) === 'chapter'
  const numbers = items.reduce<{ c: number; s: number; out: string[] }>((n, x) => {
    if (x.kind === 'chapter') { n.c += 1; n.s = 0; n.out.push(['I', 'II', 'III'][n.c - 1] ?? '') } else if (x.kind === 'section') { n.s += 1; n.out.push(`${n.c}.${n.s}`) } else n.out.push('')
    return n
  }, { c: 0, s: 0, out: [] }).out
  const move = (i: number, j: number) => {
    if (j < 0 || j >= items.length || fixed(i) || fixed(j)) return false
    const next = [...items]; next[i] = items[j]; next[j] = items[i]
    put(next); haptic.tap()
    return true
  }
  const remove = (i: number) => {
    if (items.length <= 5) { toast(t.outline.min); return }
    const before = items
    setEdit(null); put(items.filter((_, n) => n !== i), true)
    toast(t.outline.removed, () => put(before, true))
  }
  const add = () => {
    if (items.length >= 30) { toast(t.outline.max); return }
    const row = { id: `n${Date.now()}`, title: '', body: '' }
    put([...items.slice(0, -1), row, ...items.slice(-1)], true); setEdit(row.id)
  }
  const change = (rid: string, p: Partial<OutlineItem>) => put(items.map((x) => (x.id === rid ? { ...x, ...p } : x)))
  const done = () => { setEdit(null); if (items.some((x) => !x.title.trim())) put(items.map((x) => (x.title.trim() ? x : { ...x, title: unnamed }))) }
  const confirm = async () => {
    setSending(true)
    try {
      if (!(await flush())) { toast(t.outline.notSaved); return }
      if (me && !me.can_write && !me.support.test_mode) {
        if (await askToWrite()) { await api.update({ can_write: true }); reloadMe() } else toast(t.outline.noWrite)
      }
      const paid = (await api.checkout(id)).payment
      reloadMe(); haptic.good()
      if (work) setWork((d) => emptyWork(d.brief.language, d.work.title)); else clear()
      reset({ name: paid ? 'pay' : 'status', id })
    } catch (e) { fail(e) } finally { if (live.current) setSending(false) }
  }

  // The dragged row follows the finger; neighbours swap when it passes their middle
  const latest = useRef(move); latest.current = move
  const drag = (e: React.PointerEvent<HTMLButtonElement>, from: number) => {
    // Listen on the window: React moves the row in the page, which would drop a pointer capture
    const row = e.currentTarget.closest<HTMLElement>('.oi'), pointer = e.pointerId
    if (!row) return
    setEdit(null)
    let i = from, y = e.clientY
    row.classList.add('lift')
    const mv = (ev: PointerEvent) => {
      if (ev.pointerId !== pointer) return
      const d = ev.clientY - y, s = d > 0 ? 1 : -1, next = (s > 0 ? row.nextElementSibling : row.previousElementSibling) as HTMLElement | null, h = next?.offsetHeight ?? row.offsetHeight
      row.style.transform = `translateY(${d}px)`
      if (Math.abs(d) > h / 2 && latest.current(i, i + s)) { i += s; y += s * h; row.style.transform = `translateY(${ev.clientY - y}px)` }
    }
    const up = (ev: PointerEvent) => {
      if (ev.pointerId !== pointer) return
      removeEventListener('pointermove', mv); removeEventListener('pointerup', up); removeEventListener('pointercancel', up)
      row.classList.remove('lift'); row.style.transform = ''
    }
    addEventListener('pointermove', mv); addEventListener('pointerup', up); addEventListener('pointercancel', up)
  }

  const top = <Top back title={t.outline.title} step={state === 'saving' ? t.outline.saving : state === 'saved' ? t.outline.saved : undefined} />
  const changeTopic = async () => { try { const o = await api.order(id); patch({ step: 1, id, theme: o.theme }) } catch { patch({ step: 1, id }) } reset({ name: 'form' }) }
  const back = () => { if (work) { setWork((d) => ({ ...d, step: 1, id })); reset({ name: 'work' }) } else void changeTopic() }
  if (trouble instanceof ApiError) return <div className="scroll">{top}<LoadError error={trouble} onRetry={() => void first()} /></div>
  if (trouble) return (
    <div className="scroll">{top}{trouble === 'limit' ? <Msg bad icon="clock" title={t.outline.limitT} text={t.outline.limitX} action={plan?.status === 'ready' ? <Btn kind="soft" onClick={() => setTrouble(null)}>{t.back}</Btn> : undefined} />
      : trouble === 'refused' ? <Msg bad icon="alert" title={t.outline.refusedT} text={t.outline.refusedX} action={<Btn onClick={back}>{t.outline.change}</Btn>} />
        : <Msg bad icon="alert" title={t.outline.failT} text={t.outline.failX} action={<Btn kind="soft" onClick={() => void make()}>{t.retry}</Btn>} />}</div>
  )
  if (making || !plan || !items.length) return (
    <div className="scroll">{top}<div className="pad form" aria-busy="true" role="status"><div><h1>{t.outline.making}</h1><p className="sub gap-xs">{t.outline.makingX}</p></div>
      <div className="list flat">{[70, 40, 55, 65, 50, 60, 75, 45].map((w, i) => <div key={i} className="oi sk-row" style={{ animationDelay: `${i * 90}ms` }}><Sk w="22px" /><Sk w={`${w}%`} /></div>)}</div></div></div>
  )
  return (
    <>
      <div className="scroll">{top}
        <div className="pad form"><div><h1 className="clamp3">{work ? plan.topic : items[0].title}</h1><p className="sub gap-xs">{note.hint}</p></div>
          <ol className="list flat">{items.map((x, i) => (
            <li key={x.id} className={`oi ${fixed(i) ? 'fix' : ''} ${work && kind(i) !== 'section' ? 'head' : ''} ${edit === x.id ? 'open' : ''}`}>
              {fixed(i) ? <span className="gripless" /> : <button className="grip" aria-label={`${i + 1}, ${t.outline.move}`} onPointerDown={(e) => drag(e, i)} onKeyDown={(e) => { if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); move(i, i + (e.key === 'ArrowUp' ? -1 : 1)) } }}><Icon n="grip" /></button>}
              {(!work || numbers[i]) && <span className="no">{work ? numbers[i] : i + 1}</span>}
              {edit === x.id ? <div className="oedit" onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) done() }}>
                <input autoFocus value={x.title} maxLength={work ? 150 : i ? 60 : 90} aria-label={`${i + 1}, ${t.outline.name}`} placeholder={t.outline.name} onChange={(e) => change(x.id, { title: e.target.value })} onKeyDown={(e) => { if (e.key === 'Enter') e.currentTarget.blur() }} />
                {kind(i) !== 'chapter' && <textarea rows={2} value={x.body} maxLength={200} aria-label={`${i + 1}, ${t.outline.body}`} placeholder={t.outline.bodyPh} onChange={(e) => change(x.id, { body: e.target.value.replace(/\n/g, ' ') })} />}
              </div> : !editable(i) ? <span className="otext">{x.title}</span> : <button className="otext" aria-label={`${x.title}, ${t.outline.edit}`} onClick={() => setEdit(x.id)}><span className="block">{x.title || unnamed}</span>{x.body && <span className="cap block">{x.body}</span>}</button>}
              {!work && !fixed(i) && <button className="round del" aria-label={`${i + 1}, ${t.outline.del}`} onClick={() => remove(i)}><Icon n="trash" /></button>}
            </li>))}</ol>
          <div className="two">{!work && <Btn kind="soft" onClick={add}><Icon n="plus" />{t.outline.add}</Btn>}<Btn kind="soft" disabled={!plan.regenerations_left} onClick={() => setAsk(true)}><Icon n="redo" />{t.outline.again}</Btn></div>
          <p className="cap">{t.outline.left(plan.regenerations_left)}</p>
          {plan.mode === 'free' && <p className="note"><Icon n="eye" /><span>{t.look1.note(sum(plan.full, t))}</span></p>}
          {!work && plan.why === 'theme' && <p className="note"><Icon n="star" /><span>{t.plan.whyTheme}</span></p>}
          {!work && plan.why === 'limit' && <><p className="note"><Icon n="star" /><span>{t.plan.whyLimit(plan.left ?? 0)}{(plan.left ?? 0) >= 5 ? ` ${t.plan.cut(items.length - (plan.left ?? 0))}` : ''}</span></p><Btn kind="soft" onClick={() => go({ name: 'plan' })}>{t.plan.cell}</Btn></>}
          {work && <SourceList id={id} onReady={setFound} />}
          {work && <p className="note"><Icon n="doc" /><span>{t.work.note}</span></p>}
          {state === 'failed' && <p className="note bad" role="alert"><Icon n="off" /><span>{t.outline.notSaved}</span></p>}</div>
      </div>
      <Foot price={<PriceTag pages={work} quote={work || plan.slides_count === items.length ? plan : null} count={work ? plan.slides_count : items.length} />}><Btn busy={sending} disabled={work && !found} onClick={() => void confirm()}>{t.outline.ok}</Btn></Foot>
      {ask && <Sheet title={t.outline.againT} onClose={() => setAsk(false)} action={<div className="stack8"><Btn onClick={() => { wanted.current = null; clearTimeout(timer.current); void make() }}>{t.outline.again}</Btn><Btn kind="soft" onClick={() => setAsk(false)}>{t.cancel}</Btn></div>}><div className="pad"><p>{t.outline.againX}</p></div></Sheet>}
    </>
  )
}
