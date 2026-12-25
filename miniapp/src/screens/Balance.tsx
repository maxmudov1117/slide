import { useEffect, useState } from 'react'
import { api } from '../api'
import type { BalanceInfo } from '../api'
import { sum } from '../i18n'
import { haptic } from '../tg'
import { Btn, Cell, Field, Foot, Group, Icon, LoadError, Sk, Top, useAdminChat, useApp, useLoad } from '../ui'
import type { IconName, Tone } from '../ui'

const PRESETS = [10_000, 20_000, 50_000], MIN = 5_000, MAX = 1_000_000
const KIND: Record<BalanceInfo['entries'][number]['kind'], [IconName, Tone]> = { topup: ['plus', 'green'], order: ['slide', 'indigo'], refund: ['redo', 'orange'], payout: ['minus', 'gray'], plan: ['star', 'indigo'] }

export function Balance() {
  const { t, me, fail, toast, reloadMe } = useApp()
  const l = useLoad(() => api.balance(), []), chat = useAdminChat(), s = t.balance
  const [fresh, setFresh] = useState<BalanceInfo | null>(null), [text, setText] = useState('20000'), [err, setErr] = useState(false), [busy, setBusy] = useState(false)
  const d = fresh ?? l.data, amount = Number(text), pending = d?.pending
  // While a request waits for the admin, look for the answer
  useEffect(() => {
    if (!pending) return
    const h = setInterval(() => { if (!document.hidden) api.balance().then((x) => { if (!x.pending) { haptic.good(); reloadMe() } setFresh(x) }, () => undefined) }, 8000)
    return () => clearInterval(h)
  }, [pending, reloadMe])
  const run = async (f: () => Promise<BalanceInfo>) => { setBusy(true); try { const x = await f(); setFresh(x); reloadMe(); return x } catch (e) { fail(e); return null } finally { setBusy(false) } }
  const ask = async () => {
    if (!(amount >= MIN && amount <= MAX)) { setErr(true); haptic.bad(); return }
    const p = (await run(() => api.topUp(amount)))?.pending
    if (p) chat(p.message, p.url)
  }
  const copy = async () => { try { await navigator.clipboard.writeText(pending?.message ?? ''); haptic.good(); toast(t.pay.copied) } catch { toast(t.pay.copyFail) } }
  const top = <Top back title={s.title} />
  if (l.error && !d) return <div className="scroll">{top}<LoadError error={l.error} onRetry={l.reload} /></div>
  if (!d) return <div className="scroll">{top}<div className="pad form" aria-busy="true"><Sk h={104} r /><Sk h={52} r /><Sk h={180} r /></div></div>
  return (
    <>
      <div className="scroll">{top}
        <div className="pad form">
          <div className="card" aria-live="polite"><p className="sub">{s.now}</p><p className="amount">{sum(d.balance, t)}</p></div>
          {pending ? <>
            <div className="card"><p><b>{s.waiting(sum(pending.amount, t))}</b></p><p className="sub gap-xs">{s.waitingX}</p></div>
            <ol className="how card"><li>{t.pay.s1}</li><li>{t.pay.s2}</li><li>{t.pay.s3}</li></ol>
            <section><div className="sec-h bare"><h2>{t.pay.message}</h2><button className="link" onClick={() => void copy()}><Icon n="copy" />{t.pay.copy}</button></div><pre className="bubble">{pending.message}</pre>
              {pending.admin_username && <p className="cap gap-xs">{t.pay.fail} <b>@{pending.admin_username}</b></p>}</section>
            {me && <p className="sub">{t.pay.hours(me.support.work_start, me.support.work_end)}</p>}
            {me?.support.test_mode && <div className="testbox"><p className="cap">{t.status.tNote}</p><div className="two"><Btn kind="soft" disabled={busy} onClick={() => void run(() => api.testTopUp('confirm'))}>{t.status.tConfirm}</Btn><Btn kind="soft" disabled={busy} onClick={() => void run(() => api.testTopUp('reject'))}>{t.status.tReject}</Btn></div></div>}
          </> : <>
            {d.last_reject && <p className="note bad"><Icon n="alert" /><span>{s.rejected(d.last_reject)}</span></p>}
            <Field label={s.amount} value={text} digits max={7} hint={s.limits(sum(MIN, t), sum(MAX, t))} error={err ? s.limits(sum(MIN, t), sum(MAX, t)) : undefined} onChange={(v) => { setText(v.replace(/\D/g, '')); setErr(false) }} />
            <div className="three">{PRESETS.map((n) => <button key={n} className="chip" aria-pressed={amount === n} onClick={() => { haptic.tap(); setText(String(n)); setErr(false) }}>{sum(n, t)}</button>)}</div>
          </>}
        </div>
        {d.entries.length ? <Group label={s.history}>{d.entries.map((e) => <Cell key={e.id} icon={KIND[e.kind][0]} tone={KIND[e.kind][1]} title={s.kinds[e.kind]} sub={`${e.number ? `${e.number} · ` : ''}${new Date(e.created_at).toLocaleDateString('ru-RU')}`} value={`${e.amount > 0 ? '+' : '−'}${sum(Math.abs(e.amount), t)}`} />)}</Group>
          : <p className="pad sub gap-t">{s.empty}</p>}
      </div>
      <Foot>{pending ? <Btn onClick={() => chat(pending.message, pending.url)}><Icon n="chat" />{t.pay.write}</Btn> : <Btn busy={busy} onClick={() => void ask()}>{s.fill}</Btn>}</Foot>
    </>
  )
}
