import { useEffect, useRef, useState } from 'react'
import { ApiError, api } from '../api'
import type { Material, Report, Sources } from '../api'
import { haptic } from '../tg'
import { Btn, Field, Foot, Icon, LoadError, Sheet, Sk, Top, useApp, useLoad } from '../ui'

const MOST = 3, MAX_MB = 10

/** An optional step before the plan: a department guide or company data that the text must follow. */
export function Materials({ id }: { id: string }) {
  const { t, go, fail, toast } = useApp()
  const l = useLoad(() => api.materials(id), [id]), [fresh, setFresh] = useState<Material[] | null>(null), [busy, setBusy] = useState(false)
  const input = useRef<HTMLInputElement>(null), s = t.work, list = fresh ?? l.data
  const reading = list?.some((m) => m.status === 'pending')
  useEffect(() => {
    if (!reading) return
    const h = setInterval(() => { api.materials(id).then(setFresh, () => undefined) }, 2000)
    return () => clearInterval(h)
  }, [reading, id])
  const add = async (f: File | undefined) => {
    if (input.current) input.current.value = ''
    if (!f) return
    if (f.size > MAX_MB * 1024 * 1024 || !/\.(pdf|docx)$/i.test(f.name)) { haptic.bad(); toast(s.fileBad); return }
    setBusy(true)
    try { setFresh(await api.addMaterial(id, f)); haptic.good() } catch (e) { if (e instanceof ApiError && e.code === 'validation_error') toast(s.fileBad); else fail(e) } finally { setBusy(false) }
  }
  const drop = async (m: Material) => { try { setFresh(await api.dropMaterial(id, m.id)) } catch (e) { fail(e) } }
  const top = <Top back title={s.files} />
  if (l.error && !list) return <div className="scroll">{top}<LoadError error={l.error} onRetry={l.reload} /></div>
  if (!list) return <div className="scroll">{top}<div className="pad form" aria-busy="true"><Sk w="60%" h={28} /><Sk h={120} r /></div></div>
  return (
    <>
      <div className="scroll">{top}
        <div className="pad form">
          <div><h1>{s.filesT}</h1><p className="sub gap-xs">{s.filesX}</p></div>
          {list.length > 0 && <div className="list flat">{list.map((m) => <div key={m.id} className="row-w"><div className="row"><span className="g"><b className="clamp">{m.name}</b><span className={`st ${m.status === 'ready' ? 'ok' : m.status === 'failed' ? 'bad' : 'go'}`}>{s.fileState[m.status]}</span></span></div>
            <button className="round del" aria-label={`${m.name}, ${t.orders.delOk}`} onClick={() => void drop(m)}><Icon n="trash" /></button></div>)}</div>}
          <input ref={input} type="file" hidden accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" onChange={(e) => void add(e.target.files?.[0])} />
          {list.length < MOST && <Btn kind="soft" busy={busy} onClick={() => input.current?.click()}><Icon n="plus" />{s.fileAdd}</Btn>}
          <p className="cap">{s.fileNote}</p>
        </div>
      </div>
      <Foot><Btn disabled={busy || reading} onClick={() => go({ name: 'outline', id })}>{list.length ? t.design.makeOutline : s.filesSkip}</Btn></Foot>
    </>
  )
}

/** Found before the payment; a tap on the switch leaves a source out. `onReady` lets the main button go. */
export function SourceList({ id, onReady }: { id: string; onReady(ok: boolean): void }) {
  const { t, fail } = useApp()
  const [d, setD] = useState<Sources | null>(null), [tries, setTries] = useState(0), s = t.work, ready = d?.state === 'ready'
  useEffect(() => { let live = true; api.sources(id).then((x) => { if (live) setD(x) }, () => undefined); return () => { live = false } }, [id, tries])
  useEffect(() => { if (ready) return; const h = setInterval(() => setTries((x) => x + 1), 3000); return () => clearInterval(h) }, [ready])
  const stuck = tries > 40 // two minutes: the search is repeated when the text is written, so the student may go on
  useEffect(() => { onReady(ready || stuck) }, [ready, stuck, onReady])
  if (!ready) return <section><div className="sec-h bare"><h2>{s.srcs}</h2></div><div className="card" role="status"><p>{stuck ? s.srcLater : s.srcWait}</p>{!stuck && <div className="stack8 gap-s"><Sk w="90%" /><Sk w="70%" /></div>}</div></section>
  const on = d.items.filter((x) => !x.off).length
  const flip = (i: number) => {
    const off = d.items.flatMap((x, n) => ((n === i ? !x.off : x.off) ? [n] : []))
    haptic.tap(); setD({ ...d, items: d.items.map((x, n) => (n === i ? { ...x, off: !x.off } : x)) })
    api.pickSources(id, off).then(setD, fail)
  }
  return (
    <section><div className="sec-h bare"><h2>{s.srcs}</h2><span className="cap">{s.srcCount(on)}</span></div>
      {on < d.wanted * 0.75 && <p className="note"><Icon n="alert" /><span>{s.srcFew(on)}</span></p>}
      <div className="list flat gap-s">{d.items.map((x, i) => (
        <div key={i} className={`src ${x.off ? 'off' : ''}`}><div className="g"><p>{x.text}</p>{x.url && <a className="link" href={x.url} target="_blank" rel="noopener noreferrer">{s.srcOpen}</a>}</div>
          <button className="swb" role="switch" aria-checked={!x.off} aria-label={`${i + 1}, ${s.srcUse}`} onClick={() => flip(i)}><span className="sw" /></button></div>))}</div>
    </section>
  )
}

/** Under a finished coursework: what to check, the Word copy, and free rewriting. */
export function WorkReport({ id, onRewrite }: { id: string; onRewrite(): void }) {
  const { t, fail, toast } = useApp()
  const l = useLoad<Report>(() => api.report(id), [id]), s = t.work
  const [open, setOpen] = useState(false), [pick, setPick] = useState<string[]>([]), [text, setText] = useState(''), [err, setErr] = useState(false), [busy, setBusy] = useState(false)
  const r = l.data
  if (!r) return null
  const send = async () => {
    if (!pick.length) { toast(s.reNone); haptic.bad(); return }
    if (text.trim().length < 5) { setErr(true); haptic.bad(); return }
    setBusy(true)
    try { await api.rewrite(id, pick, text.trim()); haptic.good(); setOpen(false); onRewrite() } catch (e) { fail(e) } finally { setBusy(false) }
  }
  const toggle = (x: string) => { haptic.tap(); setPick((p) => (p.includes(x) ? p.filter((y) => y !== x) : p.length < r.rewrites_left ? [...p, x] : p)) }
  return (
    <div className="pad stack20">
      <section><div className="sec-h bare"><h2>{s.check}</h2></div>
        <div className="card stack8"><p>{s.checkX}</p>
          {r.items.length > 0 && <ul className="terms">{r.items.slice(0, 12).map((x, i) => <li key={i}><b>{x.where}</b> {s.checkKind[x.kind]}: {x.text}</li>)}</ul>}
          {r.items.length > 12 && <p className="cap">{s.checkMore(r.items.length - 12)}</p>}
          {!r.items.length && <p className="sub">{s.checkNone}</p>}</div></section>
      {r.rewrites_left > 0 && <Btn kind="soft" onClick={() => { setPick([]); setOpen(true) }}><Icon n="redo" />{s.re(r.rewrites_left)}</Btn>}
      {open && <Sheet title={s.reT} sub={s.reX(r.rewrites_left)} onClose={() => setOpen(false)} action={<Btn busy={busy} onClick={() => void send()}>{s.reGo}</Btn>}>
        <div className="pad form"><div className="list cells flat">{r.sections.map((x) => <button key={x.id} className="cell plain" role="checkbox" aria-checked={pick.includes(x.id)} onClick={() => toggle(x.id)}><span className="g"><b>{x.title}</b></span>{pick.includes(x.id) && <Icon n="check" />}</button>)}</div>
          <Field label={s.reWhat} value={text} max={600} rows={3} count ph={s.rePh} error={err ? s.need : undefined} onChange={(v) => { setText(v); setErr(false) }} /></div></Sheet>}
    </div>
  )
}
