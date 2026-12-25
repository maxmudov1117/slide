import { useState } from 'react'
import { ApiError, api } from '../api'
import type { Brief, DeckLang, Format, TitleInfo, WorkKind } from '../api'
import { useWork } from '../draft'
import { PriceTag, usePrice } from '../price'
import { haptic } from '../tg'
import { Btn, Field, Foot, Icon, Paper, Pick, Steps, Top, useApp } from '../ui'

const QUICK: Record<WorkKind, number[]> = { kurs: [25, 30, 35, 40], mustaqil: [10, 12, 15, 20], loyiha: [25, 30, 35, 40] } // usual lengths; any number between the limits can be typed
const LEAST_PAGES = 10, MOST_PAGES = 80
const LEAST: Partial<Record<keyof TitleInfo, number>> = { name: 3, university: 2, faculty: 2, direction: 2, course: 1, group: 1, city: 2 }

/** Topic, then size, then the title page. Personal details are asked here and nowhere else. */
export function Work() {
  const { t, go, fail } = useApp()
  const { work: d, setWork } = useWork()
  const w = t.work, b = d.brief, info = d.work, step = d.step
  const [err, setErr] = useState<Partial<Record<string, string>>>({}), [busy, setBusy] = useState(false)
  const fits = b.slides_count >= LEAST_PAGES && b.slides_count <= MOST_PAGES
  const price = usePrice(fits ? b.slides_count : LEAST_PAGES, null, 'coursework')
  const set = (p: Partial<Brief>) => setWork((x) => ({ ...x, brief: { ...x.brief, ...p } }))
  const setInfo = (p: Partial<typeof info>) => setWork((x) => ({ ...x, work: { ...x.work, ...p } }))
  const show = (e: Partial<Record<string, string>>) => { setErr(e); haptic.bad(); requestAnimationFrame(() => document.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus()) }
  const store = async () => {
    const title = Object.fromEntries(Object.entries(info.title).map(([k, v]) => [k, v.trim()])) as unknown as TitleInfo
    const data = { ...b, subject: b.subject.trim(), topic: b.topic.trim(), extra: b.extra.trim(), work: { ...info, sources: info.sources.trim(), appendix: info.appendix.trim(), title } }
    setBusy(true)
    try {
      const o = d.id ? await api.edit(d.id, data).catch((e: unknown) => {
        if (e instanceof ApiError && (e.code === 'not_found' || e.code === 'invalid_transition')) return api.createWork(data) // deleted or already ordered
        throw e
      }) : await api.createWork(data)
      setWork((x) => ({ ...x, id: o.id }))
      go({ name: 'materials', id: o.id })
    } catch (e) { fail(e) } finally { setBusy(false) }
  }
  const next = () => {
    const e: Partial<Record<string, string>> = {}
    if (step === 1) {
      if (b.subject.trim().length < 2) e.subject = t.form.errSubject
      if (b.topic.trim().length < 5) e.topic = t.form.errTopic
    }
    if (step === 2 && !fits) e.pages = w.pagesErr(LEAST_PAGES, MOST_PAGES)
    if (step === 3) for (const [k, n] of Object.entries(LEAST)) if (info.title[k as keyof TitleInfo].trim().length < n) e[k] = w.need
    if (Object.keys(e).length) { show(e); return }
    setErr({})
    if (step === 3) { void store(); return }
    setWork((x) => ({ ...x, step: step === 1 ? 2 : 3 }))
    document.querySelector('.scroll')?.scrollTo(0, 0)
  }
  const field = (k: keyof TitleInfo) => ({ label: w[k], value: info.title[k], error: err[k], onChange: (v: string) => { setInfo({ title: { ...info.title, [k]: k === 'course' ? v.replace(/[^1-6]/g, '') : v } }); if (err[k]) setErr({ ...err, [k]: undefined }) } })
  return (
    <>
      <div className="scroll">
        <Top back title={w.kinds[info.kind]} step={`${step}/3`} />
        <div className="pad form" key={step}>
          <Steps n={step} all={3} />
          {step === 1 && <>
            <h1>{w.s1}</h1>
            <Pick<DeckLang> grid label={w.lang} value={b.language} onChange={(language) => set({ language })} options={(Object.keys(t.deckLang) as DeckLang[]).map((k) => [k, ...t.deckLang[k]])} />
            <Field label={t.form.subject} value={b.subject} max={100} ph={w.subjectPh} error={err.subject} onChange={(subject) => { set({ subject }); setErr({ ...err, subject: undefined }) }} />
            <Field label={t.form.topic} value={b.topic} max={250} rows={3} count ph={w.topicPh} error={err.topic} onChange={(topic) => { set({ topic }); setErr({ ...err, topic: undefined }) }} />
          </>}
          {step === 2 && <>
            <h1>{w.s2}</h1>
            <Pick<WorkKind> label={w.what} value={info.kind} onChange={(kind) => { if (QUICK[info.kind].includes(b.slides_count) && !QUICK[kind].includes(b.slides_count)) set({ slides_count: QUICK[kind][0] }); setInfo({ kind }) }} options={(Object.keys(QUICK) as WorkKind[]).map((k) => [k, w.kinds[k]])} />
            <div className="stack8"><Field label={w.pages} digits max={2} value={b.slides_count ? String(b.slides_count) : ''} hint={w.pagesX(LEAST_PAGES, MOST_PAGES)} error={err.pages} onChange={(v) => { set({ slides_count: Number(v.replace(/\D/g, '')) }); setErr({ ...err, pages: undefined }) }} />
              <div className="four">{QUICK[info.kind].map((n) => <button key={n} className="chip" aria-pressed={n === b.slides_count} onClick={() => { haptic.tap(); set({ slides_count: n }); setErr({ ...err, pages: undefined }) }}>{n}</button>)}</div></div>
            <Pick<Format> grid label={t.form.file} value={b.output_format} onChange={(output_format) => set({ output_format })} options={[['docx', w.word, w.wordHint], ['pdf', t.form.pdf, t.form.pdfHint]]} />
            <Field label={w.sources} value={info.sources} max={4000} rows={3} optional ph={w.sourcesPh} hint={w.sourcesX} onChange={(sources) => setInfo({ sources })} />
            <Field label={w.appendix} value={info.appendix} max={1000} rows={2} optional ph={w.appendixPh} hint={w.appendixX} onChange={(appendix) => setInfo({ appendix })} />
            <div className="list cells flat"><button className="cell plain" role="switch" aria-checked={info.glossary} onClick={() => { haptic.tap(); setInfo({ glossary: !info.glossary }) }}><span className="g"><b>{w.glossary}</b><span className="cap block">{w.glossaryX}</span></span><span className="sw" /></button></div>
            <Field label={w.extra} value={b.extra} max={1000} rows={3} count optional ph={w.extraPh} onChange={(extra) => set({ extra })} />
            <p className="note"><Icon n="doc" /><span>{w.note}</span></p>
          </>}
          {step === 3 && <>
            <div><h1>{w.s3}</h1><p className="sub gap-xs">{w.s3x}</p></div>
            <Paper info={info.title} language={b.language} kind={info.kind} subject={b.subject} topic={b.topic} />
            <Field {...field('university')} ph={w.universityPh} max={120} /><Field {...field('faculty')} max={100} /><Field {...field('direction')} max={100} />
            <div className="pair"><Field {...field('course')} max={1} digits /><Field {...field('group')} max={20} /></div>
            <Field {...field('name')} ph={w.namePh} max={80} /><Field {...field('city')} max={40} />
            <Field {...field('department')} optional max={100} /><Field {...field('lead')} optional hint={w.leadHint} max={80} />
          </>}
        </div>
      </div>
      <Foot price={<PriceTag pages quote={fits ? price : null} count={b.slides_count} />}><Btn busy={busy} onClick={next}>{step === 1 ? t.next : step === 2 ? w.toTitle : t.next}</Btn></Foot>
    </>
  )
}
