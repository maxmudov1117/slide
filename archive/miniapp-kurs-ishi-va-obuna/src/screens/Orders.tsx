import { useEffect, useState } from 'react'
import { api } from '../api'
import type { Order } from '../api'
import { testTools } from '../api/test'
import { emptyTitle, useDraft, useWork } from '../draft'
import { money } from '../i18n'
import { haptic } from '../tg'
import { Btn, Foot, Icon, LoadError, Msg, OrderRow, Paper, SHOTS, Sk, Slide, Top, useAdminChat, useApp, useLoad } from '../ui'
import { RowSk } from './Home'

const GROUPS = { active: ['awaiting_payment', 'queued', 'generating'], done: ['done'], problem: ['failed', 'rejected', 'expired', 'refunded'] } as const
export function Orders() {
  const { t, go } = useApp()
  const { patch } = useDraft()
  const [f, setF] = useState<'all' | keyof typeof GROUPS>('all')
  const l = useLoad(() => api.orders(), [])
  const list = (l.data ?? []).filter((o) => f === 'all' || (GROUPS[f] as readonly string[]).includes(o.status))
  return (
    <div className="scroll"><Top title={t.orders.title} />
      {l.error ? <LoadError title={t.orders.errT} onRetry={l.reload} /> : l.first ? <div className="list gap-t" aria-busy="true">{[1, 2, 3, 4].map((i) => <RowSk key={i} />)}</div>
        : !l.data?.length ? <Msg icon="orders" title={t.orders.emptyT} text={t.orders.emptyX} action={<Btn onClick={() => { patch({ step: 1 }); go({ name: 'form' }) }}>{t.home.order}</Btn>} />
          : <><div className="rail chips gap-t" role="group" aria-label={t.orders.title}>{(['all', 'active', 'done', 'problem'] as const).map((k) => <button key={k} className="chip" aria-pressed={f === k} onClick={() => { haptic.tap(); setF(k) }}>{k === 'all' ? t.all : t.orders[k]}</button>)}</div>
            {list.length ? <div className="list gap-t">{list.map((o) => <OrderRow key={o.id} o={o} />)}</div> : <Msg icon="orders" title={t.orders.noneT} />}</>}
    </div>
  )
}

export function Bubble({ text }: { text: string }) { return <pre className="bubble">{text}</pre> }

export function Pay({ id }: { id: string }) {
  const { t, toast, reset } = useApp()
  const l = useLoad(() => api.payMessage(id), [id])
  const chat = useAdminChat()
  const copy = async () => { try { await navigator.clipboard.writeText(l.data?.message ?? ''); haptic.good(); toast(t.pay.copied) } catch { toast(t.pay.copyFail) } }
  const top = <Top back title={t.pay.title} />
  if (l.error) return <div className="scroll">{top}<LoadError onRetry={l.reload} /></div>
  if (!l.data) return <div className="scroll">{top}<div className="pad form" aria-busy="true"><Sk w="40%" /><Sk w="60%" h={34} /><Sk h={150} r /><Sk h={220} r /></div></div>
  const { order: o, message, link } = l.data
  return (
    <>
      <div className="scroll">{top}
        <div className="pad form">
          <div className="pay-h"><div className="g"><p className="sub">{t.pay.order(o.number)}</p><p className="amount">{money(o.price.amount, t)}</p><p className="sub">{o.kind === 'work' ? `${t.work.title}, ${t.pages(o.count)}` : t.slides(o.count)} · {(o.kind === 'work' ? t.work.price : t.home.priceNote)(money(o.price.perUnit, t))}</p></div>{o.kind === 'slides' && <span className="pay-t"><Slide theme={o.theme} small /></span>}</div>
          <ol className="how"><li>{t.pay.s1}</li><li>{t.pay.s2}</li><li>{t.pay.s3}</li></ol>
          <section><div className="sec-h bare"><h2>{t.pay.message}</h2><button className="link" onClick={() => void copy()}><Icon n="copy" />{t.pay.copy}</button></div><Bubble text={message} /></section>
          <p className="sub">{t.pay.note}</p>
        </div>
      </div>
      <Foot><Btn onClick={() => { chat(link); reset({ name: 'status', id }) }}><Icon n="chat" />{t.pay.write}</Btn></Foot>
    </>
  )
}

export function StatusView({ id }: { id: string }) {
  const { t, go, reset, toast } = useApp()
  const { patch } = useDraft(), { patchWork } = useWork()
  const chat = useAdminChat()
  const [o, setO] = useState<Order | null>(null), [err, setErr] = useState(false), [n, setN] = useState(0)
  const moving = o?.status === 'queued' || o?.status === 'generating'
  useEffect(() => {
    let live = true
    api.order(id).then((x) => { if (live) { setO((p) => { if (p && p.status !== x.status && x.status === 'done') haptic.good(); return x }); setErr(false) } }, () => live && setErr(true))
    return () => { live = false }
  }, [id, n])
  useEffect(() => { if (!moving) return; const h = setInterval(() => setN((x) => x + 1), 700); return () => clearInterval(h) }, [moving])
  const top = <Top back title={o?.number ?? ''} />
  if (err) return <div className="scroll">{top}<LoadError onRetry={() => setN(n + 1)} /></div>
  if (!o) return <div className="scroll">{top}<div className="pad form" aria-busy="true"><Sk slide /><Sk w="55%" h={28} /><Sk w="90%" /><Sk h={200} r /></div></div>

  const s = t.status, S = s.steps, pay = o.price.mode === 'pay', work = o.kind === 'work', bad = ['failed', 'rejected', 'expired'].includes(o.status)
  const at = { awaiting_payment: 1, rejected: 1, expired: 1, queued: 2, generating: 3, failed: 3, done: 5, refunded: 3 }[o.status]
  const line = [S.made, !pay ? S.noPay : o.status === 'rejected' ? S.bad : at > 1 ? S.paid : S.check, S.queue, o.status === 'failed' ? S.broke : S.work, S.ready]
  const act = (f: (id: string) => void) => { f(id); setN((x) => x + 1) }
  const seen = o.status === 'done' ? 4 : o.status === 'generating' ? 1 + Math.floor((o.done / o.count) * 3) : 1
  return (
    <>
      <div className="scroll">{top}
        <div className="form">
          {work ? <div className="pad"><Paper info={o.titleInfo ?? emptyTitle} language={o.language} subject={o.subject} topic={o.topic} /></div> : <><div className={`rail stage bleed ${o.status === 'done' || moving ? '' : 'dim'}`}>{SHOTS.slice(0, o.status === 'done' || o.status === 'generating' ? 4 : 1).map((k, i) => i < seen ? <div key={k} className="frame pop"><Slide theme={o.theme} shot={k} alt={t.design.kinds[k]} /></div> : <Sk key={k} slide />)}</div>
          {api.test && <p className="pad cap look">{s.look}</p>}</>}
          <div className="pad" aria-live="polite"><h1>{s.names[o.status]}</h1><p className="sub gap-xs">{o.status === 'failed' && !pay ? s.freeFailed : work && o.status === 'generating' ? t.work.generating : s.text[o.status]}</p>
            {o.status === 'generating' && <><div className="bar gap-m" role="progressbar" aria-valuemin={0} aria-valuemax={o.count} aria-valuenow={o.done}><i style={{ width: `${(o.done / o.count) * 100}%` }} /></div><p className="cap gap-xs">{(work ? t.work : s).progress(o.done, o.count)}</p></>}</div>
          <ol className="track pad">{line.map((x, i) => <li key={i} className={i < at ? 'ok' : i === at ? (bad ? 'bad' : 'now') : ''} aria-current={i === at ? 'step' : undefined}><i>{i < at ? <Icon n="check" /> : i === at && bad ? <Icon n="alert" /> : null}</i>{x}</li>)}</ol>
          <div className="pad"><p>{o.topic}</p><p className="cap">{o.subject} · {work ? t.pages(o.count) : t.slides(o.count)} · {o.format}</p>{o.price.watermark && <p className="cap gap-xs">{s.watermark}</p>}{work && <p className="cap gap-xs">{t.work.note}</p>}</div>
          {api.test && o.status === 'awaiting_payment' && <div className="pad"><div className="testbox"><p className="cap">{s.tNote}</p><div className="two"><Btn kind="soft" onClick={() => act(testTools.confirm)}>{s.tConfirm}</Btn><Btn kind="soft" onClick={() => act(testTools.reject)}>{s.tReject}</Btn><Btn kind="soft" onClick={() => act(testTools.failNext)}>{s.tFail}</Btn></div></div></div>}
          <div className="pad two">
            {o.status === 'done' && <Btn kind="soft" onClick={() => { reset({ name: 'home' }); if (work) { patchWork({ step: 1 }); go({ name: 'work' }) } else { patch({ step: 1 }); go({ name: 'form' }) } }}>{work ? t.work.repeat : s.repeat}</Btn>}
            {o.status === 'failed' && pay && <Btn kind="soft" onClick={() => chat(null)}>{s.refund}</Btn>}
            {moving && <Btn kind="soft" onClick={() => reset({ name: 'home' })}>{s.home}</Btn>}
          </div>
        </div>
      </div>
      {['awaiting_payment', 'rejected', 'expired'].includes(o.status) && <Foot><Btn onClick={() => void api.payMessage(id).then((r) => chat(r.link))}><Icon n="chat" />{t.pay.write}</Btn></Foot>}
      {o.status === 'failed' && <Foot><Btn onClick={() => void api.retry(id).then(() => setN((x) => x + 1))}><Icon n="redo" />{s.again}</Btn></Foot>}
      {o.status === 'done' && <Foot><Btn onClick={() => { if (api.test) toast(o.fileUrl ? s.sample : t.work.sample); if (!o.fileUrl) return; const a = document.createElement('a'); a.href = o.fileUrl; a.download = `${o.number}.pptx`; a.click() }}><Icon n="load" />{s.download}</Btn></Foot>}
    </>
  )
}
