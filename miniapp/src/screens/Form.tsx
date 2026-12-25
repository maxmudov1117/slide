import { useState } from 'react'
import { ApiError, api } from '../api'
import type { DeckLang, Format } from '../api'
import { useDraft } from '../draft'
import { PriceTag, usePrice } from '../price'
import { Btn, Field, Foot, Icon, Pick, Steps, Top, useApp, useLoad } from '../ui'
import { haptic } from '../tg'

export function Form() {
  const { t, go, fail } = useApp()
  const { draft, brief, patch } = useDraft()
  const b = draft.brief
  const [err, setErr] = useState<{ subject?: string; topic?: string }>({})
  const [busy, setBusy] = useState(false)
  const price = usePrice(b.slides_count, draft.theme)
  const orders = useLoad(() => api.orders(), [])
  const recent = [...new Set((orders.data ?? []).map((o) => o.subject))].filter((x) => x !== b.subject).slice(0, 5)
  const count = (n: number) => { const c = Math.min(30, Math.max(5, n)); if (c !== b.slides_count) { haptic.tap(); brief({ slides_count: c }) } }
  /** From here on the order is kept on the server, so it can be continued from "My orders". */
  const store = async () => {
    const data = { ...b, subject: b.subject.trim(), topic: b.topic.trim(), extra: b.extra.trim(), theme: draft.theme }
    setBusy(true)
    try {
      const o = draft.id ? await api.edit(draft.id, data).catch((e: unknown) => {
        if (e instanceof ApiError && (e.code === 'not_found' || e.code === 'invalid_transition')) return api.create(data) // deleted or already ordered
        throw e
      }) : await api.create(data)
      patch({ id: o.id, brief: data })
      go({ name: 'design' })
    } catch (e) { fail(e) } finally { setBusy(false) }
  }
  const next = () => {
    if (draft.step === 1) {
      const e = { subject: b.subject.trim().length < 2 ? t.form.errSubject : undefined, topic: b.topic.trim().length < 5 ? t.form.errTopic : undefined }
      setErr(e)
      if (e.subject || e.topic) { haptic.bad(); requestAnimationFrame(() => document.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus()); return }
      patch({ step: 2 })
      document.querySelector('.scroll')?.scrollTo(0, 0)
    } else void store()
  }
  return (
    <>
      <div className="scroll">
        <Top back title={t.form.title} step={`${draft.step}/3`} />
        <div className="pad form" key={draft.step}>
          <Steps n={draft.step} all={3} />
          {draft.step === 1 ? <>
            <h1>{t.form.s1}</h1>
            <Pick<DeckLang> grid label={t.form.lang} value={b.language} onChange={(language) => brief({ language })} options={(Object.keys(t.deckLang) as DeckLang[]).map((k) => [k, ...t.deckLang[k]])} />
            <Field label={t.form.subject} value={b.subject} max={100} ph={t.form.subjectPh} error={err.subject} onChange={(subject) => { brief({ subject }); setErr({ ...err, subject: undefined }) }} />
            {!!recent.length && <div className="rail chips bleed" role="group" aria-label={t.form.recent}>{recent.map((x) => <button key={x} className="chip" onClick={() => { haptic.tap(); brief({ subject: x }); setErr({ ...err, subject: undefined }) }}>{x}</button>)}</div>}
            <Field label={t.form.topic} value={b.topic} max={250} rows={3} count ph={t.form.topicPh} hint={t.form.topicHint} error={err.topic} onChange={(topic) => { brief({ topic }); setErr({ ...err, topic: undefined }) }} />
          </> : <>
            <h1>{t.form.s2}</h1>
            <div className="field" role="group" aria-label={t.form.count}><span className="lab">{t.form.count} <span className="cap">{t.form.withTitle}</span></span>
              <div className="stepper"><button onClick={() => count(b.slides_count - 1)} disabled={b.slides_count <= 5} aria-label={t.form.less}><Icon n="minus" /></button><output>{b.slides_count}</output><button onClick={() => count(b.slides_count + 1)} disabled={b.slides_count >= 30} aria-label={t.form.more}><Icon n="plus" /></button></div>
              <input type="range" min={5} max={30} value={b.slides_count} aria-label={t.form.count} onChange={(e) => count(+e.target.value)} style={{ '--p': `${((b.slides_count - 5) / 25) * 100}%` } as React.CSSProperties} />
              <div className="under"><span>5</span><span>30</span></div></div>
            <Pick<Format> grid label={t.form.file} value={b.output_format} onChange={(output_format) => brief({ output_format })} options={[['pptx', t.form.pptx, t.form.pptxHint], ['pdf', t.form.pdf, t.form.pdfHint]]} />
            <Field label={t.form.extra} value={b.extra} max={1000} rows={3} count optional ph={t.form.extraPh} onChange={(extra) => brief({ extra })} />
          </>}
        </div>
      </div>
      <Foot price={<PriceTag quote={price} count={b.slides_count} />}><Btn busy={busy} onClick={next}>{draft.step === 1 ? t.next : t.form.toDesign}</Btn></Foot>
    </>
  )
}
