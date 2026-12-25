import { useEffect, useRef, useState } from 'react'
import { ApiError, api } from '../api'
import type { Order } from '../api'
import { newDraft, newWork, useDraft, useWork } from '../draft'
import { money, sum } from '../i18n'
import { PriceTag } from '../price'
import { download, haptic } from '../tg'
import { Big, Btn, Cell, Foot, Frames, Icon, LoadError, Msg, OrderRow, SHOTS, Sheet, Sk, Slide, Top, isDraft, size, useAdminChat, useApp, useLoad } from '../ui'
import { WorkReport } from './Extra'
import { RowSk, useOpenOrder } from './Home'

const GROUPS = { draft: ['draft', 'outline_ready'], active: ['awaiting_payment', 'queued', 'generating', 'review'], done: ['done', 'preview'], problem: ['failed', 'rejected', 'expired', 'refunded', 'cancelled'] } as const
const FILTERS = ['all', 'draft', 'active', 'done', 'problem'] as const

export function Orders() {
  const { t, go, fail, toast } = useApp()
  const { draft, patch } = useDraft()
  const open = useOpenOrder()
  const [f, setF] = useState<(typeof FILTERS)[number]>('all'), [del, setDel] = useState<Order | null>(null)
  const l = useLoad(() => api.orders(), [])
  const list = (l.data ?? []).filter((o) => f === 'all' || (GROUPS[f] as readonly string[]).includes(o.status))
  const remove = async () => {
    if (!del) return
    try { await api.remove(del.id); if (draft.id === del.id) patch({ id: null }); toast(t.orders.gone) } catch (e) { fail(e) }
    setDel(null); l.reload()
  }
  return (
    <>
      <div className="scroll"><Big title={t.orders.title} />
        {l.error ? <LoadError title={t.orders.errT} error={l.error} onRetry={l.reload} /> : l.first ? <div className="list gap-t" aria-busy="true">{[1, 2, 3, 4].map((i) => <RowSk key={i} />)}</div>
          : !l.data?.length ? <Msg title={t.orders.emptyT} text={t.orders.emptyX} action={<Btn onClick={() => { patch(newDraft(draft)); go({ name: 'form' }) }}>{t.home.order}</Btn>} />
            : <><div className="rail chips gap-t" role="group" aria-label={t.orders.title}>{FILTERS.map((k) => <button key={k} className="chip" aria-pressed={f === k} onClick={() => { haptic.tap(); setF(k) }}>{k === 'all' ? t.all : t.orders[k]}</button>)}</div>
              {list.length ? <div className="list gap-t">{list.map((o) => <OrderRow key={o.id} o={o} onOpen={open} onDelete={isDraft(o) && !o.number ? setDel : undefined} />)}</div> : <Msg title={t.orders.noneT} />}</>}
      </div>
      {del && <Sheet title={t.orders.delT} onClose={() => setDel(null)} action={<div className="stack8"><Btn kind="danger" onClick={() => void remove()}>{t.orders.delOk}</Btn><Btn kind="soft" onClick={() => setDel(null)}>{t.cancel}</Btn></div>}><div className="pad"><p>{del.topic}</p></div></Sheet>}
    </>
  )
}

export function Pay({ id }: { id: string }) {
  const { t, toast, go, reset, me, meError, fail, reloadMe } = useApp()
  const [back, setBack] = useState(false), [paying, setPaying] = useState(false)
  // Asking again is safe: a repeated checkout returns the same order and the same message
  const l = useLoad(async () => { const [pay, order] = await Promise.all([api.checkout(id), api.order(id)]); return { pay, order } }, [id])
  const chat = useAdminChat()
  const copy = async () => { try { await navigator.clipboard.writeText(l.data?.pay.payment?.message ?? ''); haptic.good(); toast(t.pay.copied) } catch { toast(t.pay.copyFail) } }
  const toPlan = async () => { setBack(true); try { const o = await api.reopen(id); reset({ name: o.status === 'preview' ? 'status' : 'outline', id }) } catch (e) { fail(e); setBack(false) } }
  const spend = async () => { setPaying(true); try { await api.payFromBalance(id); haptic.good(); reset({ name: 'status', id }) } catch (e) { fail(e); setPaying(false) } finally { reloadMe() } }
  useEffect(() => { reloadMe() }, [reloadMe])
  const top = <Top back title={t.pay.title} />
  if (l.error?.code === 'invalid_transition') return <StatusView id={id} />
  if (l.error) return <div className="scroll">{top}<LoadError error={l.error} onRetry={l.reload} /></div>
  if (l.data && !l.data.pay.payment) return <StatusView id={id} />
  if (!l.data || (!me && !meError)) return <div className="scroll">{top}<div className="pad form" aria-busy="true"><Sk w="40%" /><Sk w="60%" h={34} /><Sk h={150} r /><Sk h={220} r /></div></div>
  const { pay, order: o } = l.data, { admin_username: admin, message, url } = l.data.pay.payment ?? { admin_username: '', message: '', url: '' }
  const enough = !!me && me.balance >= pay.amount, write = () => { api.event('admin_chat_opened', id); chat(message, url); reset({ name: 'status', id }) }
  return (
    <>
      <div className="scroll">{top}
        <div className="pad form">
          <div className="pay-h card"><div className="g"><p className="sub">{t.pay.order(pay.number)}</p><p className="amount">{money(pay.amount, t)}</p><p className="sub">{size(o, t)}</p></div>{o.theme && <span className="pay-t"><Slide theme={o.theme} small /></span>}</div>
          <div className="list cells flat"><Cell icon="coin" tone="green" title={t.balance.title} sub={me ? (enough ? t.balance.after(sum(me.balance - pay.amount, t)) : t.balance.short(sum(pay.amount - me.balance, t))) : undefined} value={me ? sum(me.balance, t) : '…'} onClick={() => go({ name: 'balance' })} /></div>
          {enough ? <p className="sub">{t.balance.ready}</p> : <>
            <ol className="how card"><li>{t.pay.s1}</li><li>{t.pay.s2}</li><li>{t.pay.s3}</li></ol>
            <section><div className="sec-h bare"><h2>{t.pay.message}</h2><button className="link" onClick={() => void copy()}><Icon n="copy" />{t.pay.copy}</button></div><pre className="bubble">{message}</pre>
              {admin && <p className="cap gap-xs">{t.pay.fail} <b>@{admin}</b></p>}</section>
            <p className="sub">{me ? `${t.pay.hours(me.support.work_start, me.support.work_end)} ` : ''}{o.preview_pages ? t.look1.pay : t.pay.note}</p></>}
          <Btn kind="soft" busy={back} onClick={() => void toPlan()}>{o.preview_pages ? t.look1.back : t.pay.backToPlan}</Btn>
        </div>
      </div>
      <Foot>{enough ? <Btn busy={paying} onClick={() => void spend()}>{t.balance.pay}</Btn> : <Btn onClick={write}><Icon n="chat" />{t.pay.write}</Btn>}</Foot>
    </>
  )
}

/** The student's own slides, with our name in every picture. The addresses live for an hour, so a broken picture asks for new ones. */
function Look({ id }: { id: string }) {
  const { t } = useApp()
  const l = useLoad(() => api.preview(id), [id]), [i, setI] = useState(0), tries = useRef(0)
  if (l.error) return <LoadError title={t.look1.err} error={l.error} onRetry={l.reload} />
  if (!l.data) return <div className="pad" aria-busy="true"><Sk slide /></div>
  const all = l.data.pages
  return <>
    <div className="rail stage bleed marked" onScroll={(e) => { const el = e.currentTarget; setI(Math.min(all.length - 1, Math.round(el.scrollLeft / ((el.firstElementChild as HTMLElement).offsetWidth + 8)))) }}>
      {all.map((src, n) => <div key={n} className="frame"><img className="slide" src={src} width={1080} height={608} alt={t.look1.page(n + 1, all.length)} loading={n < 2 ? 'eager' : 'lazy'} draggable={false} onError={() => { if (tries.current++ < 2) l.reload() }} /></div>)}</div>
    <p className="pad cap look">{t.look1.page(i + 1, all.length)}</p>
  </>
}

export function StatusView({ id }: { id: string }) {
  const { t, go, reset, fail, me } = useApp()
  const { draft, patch } = useDraft(), { setWork } = useWork()
  const chat = useAdminChat()
  const [o, setO] = useState<Order | null>(null), [err, setErr] = useState<ApiError | null>(null), [n, setN] = useState(0), [busy, setBusy] = useState(false)
  const again = () => setN((x) => x + 1), looks = useRef(0)
  useEffect(() => {
    let live = true
    api.order(id).then((x) => { if (live) { if (x.status === 'done') looks.current += 1; else looks.current = 0; setO((p) => { if (p && p.status !== x.status && (x.status === 'done' || x.status === 'preview')) haptic.good(); return x }); setErr(null) } }, (e: unknown) => { if (live) setErr(e instanceof ApiError ? e : new ApiError('network')) })
    return () => { live = false }
  }, [id, n])
  const moving = o?.status === 'queued' || o?.status === 'generating', 
    sending = o?.status === 'done' && !o.delivered && looks.current < 4, // the bot sends the file within seconds or not at all
    wait = err?.code === 'rate_limited' ? 20_000 : moving ? 3000 : sending ? 4000 : o?.status === 'awaiting_payment' || o?.status === 'review' ? 8000 : 0
  useEffect(() => { if (!wait) return; const h = setInterval(() => { if (!document.hidden) setN((x) => x + 1) }, wait); return () => clearInterval(h) }, [wait])
  const top = <Top back title={o?.number ?? ''} />
  if (err && !o) return <div className="scroll">{top}<LoadError error={err} onRetry={again} /></div>
  if (!o) return <div className="scroll">{top}<div className="pad form" aria-busy="true"><Sk slide /><Sk w="55%" h={28} /><Sk w="90%" /><Sk h={200} r /></div></div>

  const s = t.status, S = s.steps, bad = ['failed', 'rejected', 'expired'].includes(o.status), file = o.progress === 'file', free = o.amount === 0, plan = o.mode === 'plan'
  const at = { draft: 0, outline_ready: 0, awaiting_payment: 1, rejected: 1, expired: 1, queued: 2, generating: file ? 4 : 3, failed: 3, done: 6, refunded: 6, cancelled: 6, review: 5, preview: 5 }[o.status], shown = o.preview_pages > 0 && !moving
  const asked = shown && o.status !== 'preview' // the file of the free look was asked for
  const line = asked ? [S.made, s.names.preview, o.status === 'rejected' ? S.bad : S.check, t.look1.opens] : o.status === 'preview' ? [S.made, S.free, S.queue, S.text, S.file, s.names.preview, t.look1.opens] : o.status === 'cancelled' ? [S.made, t.plan.from, s.names.cancelled] : o.status === 'refunded' ? [S.made, S.paid, s.names.refunded] : [S.made, plan ? t.plan.from : free ? S.free : o.status === 'rejected' ? S.bad : o.status === 'expired' ? S.late : at > 1 ? S.paid : S.check, S.queue, o.status === 'failed' ? S.broke : S.text, S.file, ...(o.status === 'review' ? [s.names.review] : []), S.ready]
  const run = async (f: () => Promise<unknown>) => { setBusy(true); try { await f() } catch (e) { fail(e) } finally { setBusy(false) } }
  const play = (a: 'confirm' | 'reject' | 'rerun' | 'refund' | 'cancel' | 'approve' | 'unfit') => run(async () => { setO(await api.operator(id, a)) })
  const write = () => run(async () => { api.event('admin_chat_opened', id); if (o.status === 'awaiting_payment') { const p = (await api.checkout(id)).payment; if (p) chat(p.message, p.url) } else chat(o.number) })
  const resend = () => run(async () => { await api.reopen(id); reset({ name: 'pay', id }) })
  const get = (fmt = '') => run(async () => { const f = await api.file(id, fmt); download(f.url, f.name) })
  const work = o.product === 'coursework'
  const step = asked ? 2 : at
  const text = o.status === 'preview' ? (shown ? t.look1.text : t.look1.gone) : moving && free ? t.look1.wait : o.status === 'review' ? t.work.review : work && o.status === 'done' ? t.work.done : work && moving ? t.work.generating : o.status === 'rejected' ? o.reason : o.status === 'failed' && plan ? t.plan.failed : o.status === 'failed' && free ? s.freeFailed : o.status === 'refunded' && o.from_balance ? t.balance.refunded : s.text[o.status]
  const unlock = () => run(async () => { const x = await api.unlock(id); if (x.status === 'awaiting_payment') reset({ name: 'pay', id }); else setO(x) })
  const repeat = () => run(async () => { setO(await api.reopen(id)) })
  const play4 = { review: [['approve', t.work.tSend], ['unfit', t.work.tUnfit]], awaiting_payment: [['confirm', s.tConfirm], ['reject', s.tReject]], failed: [['rerun', s.tAgain], ...(plan ? [['cancel', t.plan.tCancel]] : free ? [] : [['refund', s.tRefund]])], done: [['rerun', s.tAgain], ...(plan ? [['cancel', t.plan.tCancel]] : free ? [] : [['refund', s.tRefund]])] }[o.status as 'done'] as ['confirm', string][] | undefined
  return (
    <>
      <div className="scroll">{top}
        <div className="form">
          {moving ? <div className="pad"><div className="card"><Frames count={o.slides_count} page={work} stage={o.status === 'queued' ? 'queue' : file ? 'file' : 'text'} /></div></div>
            : shown ? <Look id={id} /> : o.theme && <><div className={`rail stage bleed ${o.status === 'done' ? '' : 'dim'}`}>{SHOTS.slice(0, o.status === 'done' ? 4 : 1).map((k) => <div key={k} className="frame"><Slide theme={o.theme ?? ''} shot={k} alt={t.design.kinds[k]} /></div>)}</div>
            <p className="pad cap look">{s.look}</p></>}
          <div className="pad" aria-live="polite"><h1>{s.names[o.status]}</h1>{text && <p className="sub gap-xs">{text}</p>}
            {o.status === 'done' && <p className="sub gap-xs">{!o.has_file ? s.gone : o.delivered ? s.sent : s.notSent}</p>}</div>
          <div className="pad"><ol className="track card">{line.map((x, i) => <li key={i} className={i < step ? 'ok' : i === step ? (bad ? 'bad' : 'now') : ''} aria-current={i === step ? 'step' : undefined}><i>{i < step ? <Icon n="check" /> : i === step && bad ? <Icon n="alert" /> : null}</i>{x}</li>)}</ol></div>
          <div className="pad"><div className="card"><p>{o.topic}</p><p className="cap">{o.subject} · {size(o, t)} · {o.output_format.toUpperCase()} · {plan ? t.plan.from : money(o.amount, t)}</p>{(work || !plan) && <p className="cap gap-xs">{work ? t.work.note : s.watermark}</p>}</div></div>
          {work && o.status === 'done' && <WorkReport id={id} onRewrite={again} />}
          {me?.support.test_mode && play4 && <div className="pad"><div className="testbox"><p className="cap">{s.tNote}</p><div className="two">{play4.map(([a, label]) => <Btn key={a} kind="soft" disabled={busy} onClick={() => void play(a)}>{label}</Btn>)}</div></div></div>}
          <div className="pad two">
            {work && o.status === 'done' && o.has_file && o.output_format === 'pdf' && <Btn kind="soft" onClick={() => void get('docx')}><Icon n="load" />{t.work.copy}</Btn>}
            {(o.status === 'done' || o.status === 'refunded' || o.status === 'cancelled') && <Btn kind="soft" onClick={() => { if (work) { setWork(newWork); reset({ name: 'work' }) } else { patch(newDraft(draft)); reset({ name: 'form' }) } }}>{work ? t.work.repeat : s.repeat}</Btn>}
            {moving && <Btn kind="soft" onClick={() => go({ name: 'home' })}>{s.home}</Btn>}
          </div>
        </div>
      </div>
      {o.status === 'failed' && free && <Foot><Btn busy={busy} onClick={() => void repeat()}><Icon n="redo" />{s.again}</Btn></Foot>}
      {(o.status === 'awaiting_payment' || (o.status === 'failed' && !free)) && <Foot><Btn busy={busy} onClick={() => void write()}><Icon n="chat" />{t.pay.write}</Btn></Foot>}
      {(o.status === 'rejected' || o.status === 'expired') && <Foot><Btn busy={busy} onClick={() => void resend()}>{o.status === 'rejected' ? s.resend : s.proceed}</Btn></Foot>}
      {o.status === 'preview' && <Foot price={<PriceTag quote={{ mode: o.mode, amount: o.amount, left: null, why: '', full: 0 }} count={o.slides_count} />}><Btn busy={busy} onClick={() => void unlock()}>{plan ? t.look1.plan : t.look1.open}</Btn></Foot>}
      {o.status === 'done' && o.has_file && <Foot><Btn busy={busy} onClick={() => void get()}><Icon n="load" />{s.download}</Btn></Foot>}
    </>
  )
}
