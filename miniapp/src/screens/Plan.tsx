import { useEffect, useState } from 'react'
import { api } from '../api'
import type { PlanInfo, Period, Subs } from '../api'
import { date, sum } from '../i18n'
import { haptic } from '../tg'
import { Btn, Cell, Foot, Group, Icon, LoadError, Msg, Sheet, Sk, Top, useAdminChat, useApp, useLoad } from '../ui'
import type { IconName, Tone } from '../ui'

const KIND: Record<Subs['entries'][number]['kind'], [IconName, Tone, string]> = { reserve: ['slide', 'indigo', '−'], release: ['redo', 'orange', '+'], return: ['redo', 'orange', '+'], grant: ['gift', 'green', '+'] }
type Ask = { plan: PlanInfo } | { start: Period } | { refund: Period } | null

/** What is left, what comes next, and the plans on sale. */
export function Plan() {
  const { t, me, go, fail, toast, reloadMe } = useApp()
  const plans = useLoad(() => api.plans(), []), l = useLoad(() => api.subs(), []), chat = useAdminChat(), s = t.plan
  const [fresh, setFresh] = useState<Subs | null>(null), [ask, setAsk] = useState<Ask>(null), [busy, setBusy] = useState(false)
  const d = fresh ?? l.data, pending = d?.pending, now = d?.current, next = d?.next
  useEffect(() => {
    if (!pending) return
    const h = setInterval(() => { if (!document.hidden) api.subs().then((x) => { if (!x.pending) { haptic.good(); reloadMe() } setFresh(x) }, () => undefined) }, 8000)
    return () => clearInterval(h)
  }, [pending, reloadMe])
  const run = async (f: () => Promise<Subs>) => { setBusy(true); try { const x = await f(); setFresh(x); setAsk(null); haptic.good(); reloadMe(); return x } catch (e) { fail(e); return null } finally { setBusy(false) } }
  const write = async (p: PlanInfo) => { const x = (await run(() => api.buyPlan(p.code, false)))?.pending; if (x) chat(x.message, x.url) }
  const copy = async () => { try { await navigator.clipboard.writeText(pending?.message ?? ''); haptic.good(); toast(t.pay.copied) } catch { toast(t.pay.copyFail) } }
  const top = <Top back title={s.title} />
  const error = l.error ?? plans.error
  if (error && !d) return <div className="scroll">{top}<LoadError error={error} onRetry={() => { l.reload(); plans.reload() }} /></div>
  if (!d || !plans.data) return <div className="scroll">{top}<div className="pad form" aria-busy="true"><Sk h={132} r /><Sk h={96} r /><Sk h={96} r /><Sk h={96} r /></div></div>
  const used = now ? now.limit - now.remaining : 0, enough = ask && 'plan' in ask && !!me && me.balance >= ask.plan.price
  return (
    <>
      <div className="scroll">{top}
        <div className="pad form">
          {now ? <div className="card" aria-live="polite"><p className="sub">{now.name}</p><p className="amount">{s.left(now.remaining)}</p>
            <div className="meter" role="progressbar" aria-valuemin={0} aria-valuemax={now.limit} aria-valuenow={now.remaining}><i style={{ width: `${(now.remaining / now.limit) * 100}%` }} /></div>
            <p className="sub">{s.used(used, now.limit)} · {s.until(date(now.ends_at))}</p>{now.reserved > 0 && <p className="cap">{s.reserved(now.reserved)}</p>}</div>
            : !pending && <div><h1>{s.head}</h1><p className="sub gap-xs">{s.text}</p></div>}
          {next && <div className="card stack8"><p><b>{s.next(next.name, next.limit)}</b></p><p className="sub">{s.nextX(date(next.starts_at))}</p>
            <div className="two"><Btn kind="soft" onClick={() => setAsk({ start: next })}>{s.start}</Btn><Btn kind="soft" onClick={() => setAsk({ refund: next })}>{s.back}</Btn></div></div>}
          {now?.refundable && <Btn kind="soft" onClick={() => setAsk({ refund: now })}>{s.back}</Btn>}
          {d.last_reject && !pending && <p className="note bad"><Icon n="alert" /><span>{s.rejected(d.last_reject)}</span></p>}
          {pending && <>
            <div className="card"><p><b>{s.waiting(pending.name, sum(pending.price, t))}</b></p><p className="sub gap-xs">{s.waitingX}</p></div>
            <section><div className="sec-h bare"><h2>{t.pay.message}</h2><button className="link" onClick={() => void copy()}><Icon n="copy" />{t.pay.copy}</button></div><pre className="bubble">{pending.message}</pre>
              {pending.admin_username && <p className="cap gap-xs">{t.pay.fail} <b>@{pending.admin_username}</b></p>}</section>
            <Btn kind="soft" busy={busy} onClick={() => void run(() => api.dropPlan(pending.id))}>{s.drop}</Btn>
            {me?.support.test_mode && <div className="testbox"><p className="cap">{t.status.tNote}</p><div className="two"><Btn kind="soft" disabled={busy} onClick={() => void run(() => api.testPlan('confirm'))}>{t.status.tConfirm}</Btn><Btn kind="soft" disabled={busy} onClick={() => void run(() => api.testPlan('reject'))}>{t.status.tReject}</Btn></div></div>}
          </>}
        </div>
        {!pending && !next && (plans.data.length ? <section className="sec"><div className="sec-h"><h2>{now ? s.renew : s.plans}</h2></div><div className="pad stack8">{plans.data.map((p) => (
          <button key={p.code} className="card plan tap" onClick={() => { haptic.tap(); setAsk({ plan: p }) }}>
            <span className="g"><b>{p.name}</b><span className="sub block">{s.per(p.slide_limit, p.days)}</span><span className="cap block">{p.includes_premium ? s.premium : s.simple}</span></span>
            <span className="cost"><b>{sum(p.price, t)}</b><span className="cap block">{s.each(sum(Math.round(p.price / p.slide_limit), t))}</span></span></button>))}</div>
          <p className="pad cap gap-s">{s.work}</p></section> : !now && <Msg title={s.none} />)}
        {d.entries.length > 0 && <Group label={s.history}>{d.entries.map((e) => <Cell key={e.id} icon={KIND[e.kind][0]} tone={KIND[e.kind][1]} title={s.kinds[e.kind]} sub={`${e.number ? `${e.number} · ` : ''}${date(e.created_at)}`} value={`${KIND[e.kind][2]}${e.amount}`} />)}</Group>}
        {now && <Group label={t.settings.app}><button className="cell plain" role="switch" aria-checked={!!me?.usage_reminders} onClick={() => { haptic.tap(); api.update({ usage_reminders: !me?.usage_reminders }).then(reloadMe, fail) }}><span className="g"><b>{s.remind}</b><span className="cap block">{s.remindX}</span></span><span className="sw" /></button></Group>}
      </div>
      {pending && <Foot><Btn onClick={() => chat(pending.message, pending.url)}><Icon n="chat" />{t.pay.write}</Btn></Foot>}
      {ask && 'plan' in ask && <Sheet title={ask.plan.name} sub={`${s.per(ask.plan.slide_limit, ask.plan.days)}, ${sum(ask.plan.price, t)}`} onClose={() => setAsk(null)}
        action={<div className="stack8">{enough && <Btn busy={busy} onClick={() => void run(() => api.buyPlan(ask.plan.code, true))}>{t.balance.pay}</Btn>}
          {!enough && <Btn busy={busy} onClick={() => void write(ask.plan)}><Icon n="chat" />{t.pay.write}</Btn>}
          {!enough && <Btn kind="soft" onClick={() => go({ name: 'balance' })}>{t.plan.fill}</Btn>}</div>}>
        <div className="pad stack8">
          <p>{s.compare(sum(ask.plan.full_price, t), sum(Math.max(0, ask.plan.full_price - ask.plan.price), t))}</p>
          <ul className="terms"><li>{now ? s.t0(date(now.ends_at)) : s.t1(ask.plan.days)}</li><li>{s.t2}</li><li>{s.t3}</li><li>{ask.plan.includes_premium ? s.t4 : s.t4no}</li><li>{s.t5}</li><li>{s.work}</li></ul>
          <p className="sub">{me ? `${t.balance.title}: ${sum(me.balance, t)}` : ''}</p></div>
      </Sheet>}
      {ask && 'start' in ask && <Sheet title={s.startT} onClose={() => setAsk(null)} action={<div className="stack8"><Btn busy={busy} onClick={() => void run(() => api.startPlan(ask.start.id))}>{s.start}</Btn><Btn kind="soft" onClick={() => setAsk(null)}>{t.cancel}</Btn></div>}><div className="pad"><p>{now ? s.startX(now.remaining, date(now.ends_at)) : ''}</p></div></Sheet>}
      {ask && 'refund' in ask && <Sheet title={s.backT} onClose={() => setAsk(null)} action={<div className="stack8"><Btn kind="danger" busy={busy} onClick={() => void run(() => api.refundPlan(ask.refund.id))}>{s.back}</Btn><Btn kind="soft" onClick={() => setAsk(null)}>{t.cancel}</Btn></div>}><div className="pad"><p>{s.backX(ask.refund.name, sum(ask.refund.price, t))}</p></div></Sheet>}
    </>
  )
}
