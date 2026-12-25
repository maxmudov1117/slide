import { useState } from 'react'
import { api } from '../api'
import type { Order } from '../api'
import { fromOrder, newDraft, newWork, useDraft, useWork, workFromOrder } from '../draft'
import { date, money } from '../i18n'
import { Big, Blank, Btn, Cell, Field, Group, LoadError, OrderRow, Sheet, Sk, Slide, isDraft, useAdminChat, useApp, useLoad } from '../ui'
import { ThemeSheet } from './Design'

/** Opens an order where the student left it. */
export function useOpenOrder() {
  const { go } = useApp()
  const { patch } = useDraft(), { setWork } = useWork()
  return (o: Order) => {
    if (!isDraft(o)) { go({ name: 'status', id: o.id }); return }
    if (o.product === 'coursework') { setWork(() => workFromOrder(o)); go({ name: 'outline', id: o.id }); return }
    patch(fromOrder(o))
    go(o.theme ? { name: 'outline', id: o.id } : { name: 'design' })
  }
}

export function Home() {
  const { t, go, me } = useApp()
  const { draft, patch } = useDraft(), { setWork } = useWork()
  const open = useOpenOrder()
  const [sheet, setSheet] = useState<string | null>(null)
  const price = useLoad(() => api.price(10, null), [])
  const themes = useLoad(() => api.themes(''), [])
  const orders = useLoad(() => api.orders(), [])
  const start = (theme: string | null) => { patch({ ...newDraft(draft), ...(theme ? { theme } : {}) }); go({ name: 'form' }) }
  const shown = themes.data?.find((x) => x.code === sheet)
  const going = (orders.data ?? []).filter((o) => ['awaiting_payment', 'queued', 'generating'].includes(o.status)).length
  return (
    <>
      <div className="scroll">
        <Big title="Yopdim" sub={going ? t.home.busy(going) : t.home.calm} aside={me?.support.test_mode ? t.testMode : undefined} />
        <section className="main">
          <div className="fan" aria-hidden="true">{['tarixiy_01', 'ijodiy_01', 'tabiat_01'].map((c) => <div key={c}><Slide theme={c} /></div>)}</div>
          <div><h2>{t.home.title}</h2><p className="sub">{me?.subscription ? t.plan.home(me.subscription.remaining, date(me.subscription.ends_at)) : me?.has_free ? t.home.freeNote : price.data ? t.home.priceNote(money(price.data.amount, t)) : t.home.text}</p></div>
          <Btn onClick={() => start(null)}>{t.home.order}</Btn>
        </section>
        <section className="sec"><div className="sec-h"><h2>{t.home.designs}</h2></div>
          {themes.error ? <LoadError title={t.design.errT} error={themes.error} onRetry={themes.reload} /> : <div className="rail">
            {themes.first ? [1, 2].map((i) => <div key={i} className="rec"><Sk slide /></div>)
              : themes.data?.map((x) => <button key={x.code} className="rec tap" onClick={() => setSheet(x.code)}><span className="frame"><Slide theme={x.code} lazy /></span><span className="meta"><b>{t.look[x.code]?.[0] ?? x.name}</b><span className="tag">{t.design[x.tier]}</span></span></button>)}
          </div>}
        </section>
        <section className="sec"><div className="sec-h"><h2>{t.home.recent}</h2>{!!orders.data?.length && <button className="link" onClick={() => go({ name: 'orders' })}>{t.all}</button>}</div>
          {orders.error ? <LoadError title={t.orders.errT} error={orders.error} onRetry={orders.reload} /> : <div className="list">
            {orders.first ? <><RowSk /><RowSk /></> : orders.data?.length ? orders.data.slice(0, 3).map((o) => <OrderRow key={o.id} o={o} onOpen={open} />) : <div className="inline-msg"><Blank small /><p className="sub">{t.home.empty}</p></div>}
          </div>}
        </section>
        <Group label={t.home.other}>
          <Cell icon="doc" tone="blue" title={t.work.title} sub={t.work.card} onClick={() => { setWork(newWork); go({ name: 'work' }) }} />
          {me?.plans_on && <Cell icon="star" tone="orange" title={t.plan.cell} sub={me.subscription ? t.plan.left(me.subscription.remaining) : t.plan.cellX} onClick={() => go({ name: 'plan' })} />}
          <Cell icon="cap" tone="indigo" title={t.home.thesis} sub={t.home.thesisText} onClick={() => setSheet('thesis')} />
        </Group>
      </div>
      {sheet === 'thesis' && <Thesis onClose={() => setSheet(null)} />}
      {shown && <ThemeSheet theme={shown} label={t.home.order} onPick={() => { setSheet(null); start(shown.code) }} onClose={() => setSheet(null)} />}
    </>
  )
}

export const RowSk = () => <div className="row"><span className="thumb"><Sk slide /></span><span className="g stack8"><Sk w="70%" /><Sk w="40%" h={13} /></span></div>

function Thesis({ onClose }: { onClose(): void }) {
  const { t } = useApp()
  const [topic, setTopic] = useState(''), [err, setErr] = useState(false)
  const chat = useAdminChat()
  const send = () => { if (topic.trim().length < 5) { setErr(true); return } onClose(); chat(t.thesis.message(topic.trim())) }
  return (
    <Sheet title={t.thesis.title} onClose={onClose} action={<Btn onClick={send}>{t.pay.write}</Btn>}>
      <div className="pad form"><p className="sub">{t.thesis.text}</p><Field label={t.form.topic} value={topic} onChange={(v) => { setTopic(v); setErr(false) }} max={250} rows={2} ph={t.thesis.topicPh} error={err ? t.form.errTopic : undefined} /></div>
    </Sheet>
  )
}
