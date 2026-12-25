import { useCallback, useEffect, useRef, useState } from 'react'
import { ApiError, api } from '../api'
import type { OutlineItem } from '../api'
import type { ReactNode } from 'react'
import { outlineKey, useDraft } from '../draft'
import { PriceTag, usePrice } from '../price'
import { haptic } from '../tg'
import { Btn, Foot, Icon, Msg, Sk, Top, useApp } from '../ui'

/** Slide outline: every row is a slide, so adding or removing one changes the price. */
export function Outline() {
  const { reset } = useApp()
  const { draft, patch, brief, clear } = useDraft()
  const count = draft.outline.length || draft.brief.count
  const price = usePrice(count, draft.theme)
  return (
    <OutlineEditor grow title={draft.outline[0]?.title ?? draft.brief.topic} items={draft.outline} left={draft.left} fresh={draft.outlineFor === outlineKey(draft.brief)} price={<PriceTag p={price} count={count} />}
      load={async () => { const r = await api.outline(draft.brief); patch({ outline: r.items, left: r.left, outlineFor: outlineKey(draft.brief) }) }}
      put={(next) => { brief({ count: next.length }); patch({ outline: next, outlineFor: outlineKey({ ...draft.brief, count: next.length }) }) }}
      submit={async (items) => {
        if (!draft.theme) return
        const { order } = await api.checkout({ ...draft.brief, count: items.length, topic: items[0].title }, draft.theme, items)
        clear(); reset(order.status === 'awaiting_payment' ? { name: 'pay', id: order.id } : { name: 'status', id: order.id })
      }} />
  )
}

interface EditorProps {
  title: string; hint?: string; items: OutlineItem[]; left: number; fresh: boolean; price: ReactNode; grow?: boolean; note?: string
  load(): Promise<void>; put(items: OutlineItem[]): void; submit(items: OutlineItem[]): Promise<void>
}
export function OutlineEditor({ title, hint, items, left, fresh, price, grow, note, load, put, submit }: EditorProps) {
  const { t, toast } = useApp()
  const [busy, setBusy] = useState(false), [error, setError] = useState<ApiError['code'] | null>(null)
  const [edit, setEdit] = useState<string | null>(null), [sending, setSending] = useState(false)
  const asked = useRef(false)

  const loader = useRef(load); loader.current = load
  const make = useCallback(async () => {
    setBusy(true); setError(null)
    try { await loader.current(); haptic.good() } catch (e) { setError(e instanceof ApiError ? e.code : 'outline_failed') } finally { setBusy(false) }
  }, [])
  useEffect(() => { // only when the answers changed since the last outline
    if (asked.current) return
    asked.current = true
    if (!fresh) void make()
  }, [fresh, make])

  const move = (i: number, j: number) => {
    const a = items[i], b = items[j]
    if (!a || !b || a.fixed || b.fixed) return false
    const next = [...items]; next[i] = { ...b, no: a.no }; next[j] = { ...a, no: b.no } // chapter numbers stay in place
    put(next); haptic.tap()
    return true
  }
  const remove = (i: number) => {
    if (items.length <= 5) { toast(t.outline.min); return }
    const before = items
    put(items.filter((_, n) => n !== i))
    toast(t.outline.removed, () => put(before))
  }
  const add = () => {
    if (items.length >= 30) { toast(t.outline.max); return }
    const id = `n${Date.now()}`
    put([...items.slice(0, -1), { id, title: '', fixed: false }, ...items.slice(-1)]); setEdit(id)
  }
  const done = (i: number) => { setEdit(null); if (!items[i]?.title.trim()) put(items.map((x, n) => (n === i ? { ...x, title: t.outline.unnamed } : x))) }
  const confirm = async () => {
    setSending(true)
    // The phone keyboard can close without a blur, so blank titles are filled here too
    try { await submit(items.map((x) => ({ ...x, title: x.title.trim() || t.outline.unnamed }))); haptic.good() } catch { toast(t.errT) } finally { setSending(false) }
  }

  // The dragged row follows the finger; neighbours swap when it passes their middle
  const latest = useRef(move); latest.current = move
  const drag = (e: React.PointerEvent<HTMLButtonElement>, from: number) => {
    // Listen on the window: React moves the row in the page, which would drop a pointer capture
    const row = e.currentTarget.closest<HTMLElement>('.oi'), pointer = e.pointerId
    if (!row) return
    let i = from, y = e.clientY
    row.classList.add('lift')
    const mv = (ev: PointerEvent) => {
      if (ev.pointerId !== pointer) return
      const d = ev.clientY - y, h = row.offsetHeight
      row.style.transform = `translateY(${d}px)`
      if (Math.abs(d) > h / 2) { const s = d > 0 ? 1 : -1; if (latest.current(i, i + s)) { i += s; y += s * h; row.style.transform = `translateY(${ev.clientY - y}px)` } }
    }
    const up = (ev: PointerEvent) => {
      if (ev.pointerId !== pointer) return
      removeEventListener('pointermove', mv); removeEventListener('pointerup', up); removeEventListener('pointercancel', up)
      row.classList.remove('lift'); row.style.transform = ''
    }
    addEventListener('pointermove', mv); addEventListener('pointerup', up); addEventListener('pointercancel', up)
  }

  const top = <Top back title={t.outline.title} />
  if (error) return <div className="scroll">{top}<Msg bad icon="alert" title={error === 'outline_limit' ? t.outline.limitT : t.outline.failT} text={error === 'outline_limit' ? t.outline.limitX : t.outline.failX} action={items.length ? <Btn kind="soft" onClick={() => setError(null)}>{t.back}</Btn> : error === 'outline_limit' ? undefined : <Btn kind="soft" onClick={() => void make()}>{t.retry}</Btn>} /></div>
  if (busy || !items.length) return (
    <div className="scroll">{top}<div className="pad form" aria-busy="true" role="status"><div><h1>{t.outline.making}</h1><p className="sub gap-xs">{t.outline.makingX}</p></div>
      <div className="list flat">{[70, 40, 55, 65, 50, 60, 75, 45].map((w, i) => <div key={i} className="oi sk-row" style={{ animationDelay: `${i * 90}ms` }}><Sk w="22px" /><Sk w={`${w}%`} /></div>)}</div></div></div>
  )
  return (
    <>
      <div className="scroll">{top}
        <div className="pad form"><div><h1 className="clamp3">{title}</h1><p className="sub gap-xs">{hint ?? t.outline.hint}</p></div>
          <ol className="list flat">{items.map((x, i) => (
            <li key={x.id} className={`oi ${x.fixed ? 'fix' : ''} ${!grow && x.fixed ? 'head' : ''}`}>
              {x.fixed ? <span className="gripless" /> : <button className="grip" aria-label={`${i + 1}, ${t.outline.move}`} onPointerDown={(e) => drag(e, i)} onKeyDown={(e) => { if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); move(i, i + (e.key === 'ArrowUp' ? -1 : 1)) } }}><Icon n="grip" /></button>}
              {(grow || x.no) && <span className="no">{x.no ?? i + 1}</span>}
              {edit === x.id ? <input autoFocus value={x.title} maxLength={150} aria-label={`${i + 1}, ${t.outline.edit}`} onChange={(e) => put(items.map((y) => (y.id === x.id ? { ...y, title: e.target.value } : y)))} onBlur={() => done(i)} onKeyDown={(e) => { if (e.key === 'Enter') e.currentTarget.blur() }} />
                : <button className="otext" aria-label={`${x.title}, ${t.outline.edit}`} onClick={() => setEdit(x.id)}>{x.title}</button>}
              {grow && !x.fixed && <button className="round del" aria-label={`${i + 1}, ${t.outline.del}`} onClick={() => remove(i)}><Icon n="trash" /></button>}
            </li>))}</ol>
          <div className="two">{grow && <Btn kind="soft" onClick={add}><Icon n="plus" />{t.outline.add}</Btn>}<Btn kind="soft" disabled={!left} onClick={() => void make()}><Icon n="redo" />{t.outline.again}</Btn></div>
          <p className="cap">{t.outline.left(left)}</p>{note && <p className="note"><Icon n="doc" /><span>{note}</span></p>}</div>
      </div>
      <Foot price={price}><Btn busy={sending} onClick={() => void confirm()}>{t.outline.ok}</Btn></Foot>
    </>
  )
}
