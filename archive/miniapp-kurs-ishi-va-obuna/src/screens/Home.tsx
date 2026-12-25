import { useState } from 'react'
import { api } from '../api'
import { emptyTitle, useDraft, useWork } from '../draft'
import { money } from '../i18n'
import { Btn, Icon, LoadError, Mark, OrderRow, Paper, Sk, Slide, Top, useAdminChat, useApp, useLoad, Field, Sheet } from '../ui'
import { ThemeSheet } from './Design'

export function Home() {
  const { t, go, lang } = useApp()
  const { patch } = useDraft(), { patchWork } = useWork()
  const [sheet, setSheet] = useState<string | null>(null)
  const me = useLoad(() => api.me(), [])
  const price = useLoad(() => api.price(10, null), [])
  const themes = useLoad(() => api.themes(''), [])
  const orders = useLoad(() => api.orders(), [])
  const start = (theme: string | null) => { patch(theme ? { step: 1, theme } : { step: 1 }); go({ name: 'form' }) }
  const note = me.data?.subscription ? t.home.subNote(me.data.subscription.left) : me.data?.freeLeft ? t.home.freeNote : price.data ? t.home.priceNote(money(price.data.perUnit, t)) : ' '
  return (
    <>
      <div className="scroll">
        <Top title={<span className="brand"><Mark />Yopdim</span>} step={api.test ? t.testMode : undefined} />
        <section className="hero">
          <div className="fan" aria-hidden="true">{['tarixiy_01', 'ijodiy_01', 'tabiat_01'].map((c) => <div key={c}><Slide theme={c} /></div>)}</div>
          <div className="pad"><h1>{t.home.title}</h1><p className="sub lead">{t.home.text}</p>
            <Btn onClick={() => start(null)}>{t.home.order}</Btn>
            <p className="cap under-cta">{note}</p></div>
        </section>
        <section className="pad gap-t"><button className="workcard tap" onClick={() => { patchWork({ step: 1 }); go({ name: 'work' }) }}><span className="g"><h2>{t.work.title}</h2><span className="sub block">{t.work.card}</span></span><Paper info={emptyTitle} language={lang === 'ru' ? 'ru' : 'uz-Latn'} subject="________" topic="________________" /></button></section>
        <section className="sec"><div className="sec-h"><h2>{t.home.designs}</h2></div>
          {themes.error ? <LoadError title={t.design.errT} onRetry={themes.reload} /> : <div className="rail">
            {themes.first ? [1, 2].map((i) => <div key={i} className="rec"><Sk slide /></div>)
              : themes.data?.map((x) => <button key={x.code} className="rec tap" onClick={() => setSheet(x.code)}><span className="frame"><Slide theme={x.code} alt="" /></span><span className="meta"><b>{t.family[x.family]}</b><span className="tag">{x.premium ? t.design.premium : t.design.simple}</span></span></button>)}
          </div>}
        </section>
        <section className="sec"><div className="sec-h"><h2>{t.home.recent}</h2>{!!orders.data?.length && <button className="link" onClick={() => go({ name: 'orders' })}>{t.all}<Icon n="next" /></button>}</div>
          {orders.error ? <LoadError title={t.orders.errT} onRetry={orders.reload} /> : <div className="list">
            {orders.first ? <><RowSk /><RowSk /></> : orders.data?.length ? orders.data.slice(0, 3).map((o) => <OrderRow key={o.id} o={o} />) : <div className="inline-msg"><Icon n="slide" /><p className="sub">{t.home.empty}</p></div>}
          </div>}
        </section>
        <section className="sec"><div className="list"><button className="row" onClick={() => setSheet('thesis')}><span className="lead-i"><Icon n="cap" /></span><span className="g"><b>{t.home.thesis}</b><span className="sub block">{t.home.thesisText}</span></span><Icon n="next" /></button></div></section>
      </div>
      {sheet === 'thesis' && <Thesis onClose={() => setSheet(null)} />}
      {sheet && sheet !== 'thesis' && themes.data && <ThemeSheet theme={themes.data.find((x) => x.code === sheet)!} label={t.home.order} onPick={() => { setSheet(null); start(sheet) }} onClose={() => setSheet(null)} />}
    </>
  )
}

export const RowSk = () => <div className="row"><span className="thumb"><Sk slide /></span><span className="g stack8"><Sk w="70%" /><Sk w="40%" h={13} /></span></div>

function Thesis({ onClose }: { onClose(): void }) {
  const { t } = useApp()
  const [topic, setTopic] = useState(''), [err, setErr] = useState(false)
  const chat = useAdminChat()
  const send = async () => { if (topic.trim().length < 5) { setErr(true); return } const r = await api.requestThesis(topic.trim()); onClose(); chat(r.link) }
  return (
    <Sheet title={t.thesis.title} onClose={onClose} action={<Btn onClick={() => void send()}>{t.pay.write}</Btn>}>
      <div className="pad form"><p className="sub">{t.thesis.text}</p><Field label={t.form.topic} value={topic} onChange={(v) => { setTopic(v); setErr(false) }} max={250} rows={2} ph={t.thesis.topicPh} error={err ? t.form.errTopic : undefined} /></div>
    </Sheet>
  )
}
