import { useEffect, useState } from 'react'
import { api } from '../api'
import type { DeckLang, Price, TitleInfo, WorkFormat } from '../api'
import { useWork, workKey } from '../draft'
import { money } from '../i18n'
import { haptic } from '../tg'
import { Btn, Field, Foot, Icon, Paper, Pick, Steps, Top, useApp } from '../ui'
import { OutlineEditor } from './Outline'

const PAGES = ['25', '30', '35', '40'] as const
const REQUIRED: (keyof TitleInfo)[] = ['name', 'university', 'faculty', 'direction', 'course', 'group', 'city']

function WorkPrice({ pages }: { pages: number }) {
  const { t } = useApp()
  const [p, set] = useState<Price | null>(null)
  useEffect(() => { let live = true; void api.workPrice(pages).then((x) => { if (live) set(x) }); return () => { live = false } }, [pages])
  return <><span className="cap block">{t.pages(pages)}</span><b>{p ? money(p.amount, t) : '…'}</b></>
}

/** Topic, then size, then the title page. Personal details are asked here and nowhere else. */
export function Work() {
  const { t, go } = useApp()
  const { work, patchWork } = useWork()
  const w = t.work, b = work.brief, set = (p: Partial<typeof b>) => patchWork({ brief: { ...b, ...p } })
  const [err, setErr] = useState<Partial<Record<string, string>>>({})
  const fail = (e: Partial<Record<string, string>>) => { setErr(e); haptic.bad(); requestAnimationFrame(() => document.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus()) }
  const next = () => {
    if (work.step === 1) {
      const e = { ...(b.subject.trim().length < 2 ? { subject: t.form.errSubject } : {}), ...(b.topic.trim().length < 5 ? { topic: t.form.errTopic } : {}) }
      if (Object.keys(e).length) { fail(e); return }
    }
    if (work.step === 3) {
      const e = Object.fromEntries(REQUIRED.filter((k) => !work.title[k].trim()).map((k) => [k, w.need]))
      if (Object.keys(e).length) { fail(e); return }
      go({ name: 'workOutline' })
      return
    }
    setErr({}); patchWork({ step: work.step === 1 ? 2 : 3 })
    document.querySelector('.scroll')?.scrollTo(0, 0)
  }
  const info = (k: keyof TitleInfo) => ({ label: w[k], value: work.title[k], error: err[k], onChange: (v: string) => { patchWork({ title: { ...work.title, [k]: v } }); if (err[k]) setErr({ ...err, [k]: undefined }) } })
  const toggle = (k: 'glossary' | 'appendix', sub: string) => <button className="row" role="switch" aria-checked={b[k]} onClick={() => { haptic.tap(); set({ [k]: !b[k] }) }}><span className="g"><b>{w[k]}</b><span className="sub block">{sub}</span></span><span className="sw" /></button>
  return (
    <>
      <div className="scroll">
        <Top back title={w.title} step={`${work.step}/3`} />
        <div className="pad form" key={work.step}>
          <Steps n={work.step} all={3} />
          {work.step === 1 && <>
            <h1>{w.s1}</h1>
            <Pick<DeckLang> grid label={w.lang} value={b.language} onChange={(language) => set({ language })} options={(Object.keys(t.deckLang) as DeckLang[]).map((k) => [k, ...t.deckLang[k]])} />
            <Field label={t.form.subject} value={b.subject} max={100} ph={w.subjectPh} error={err.subject} onChange={(subject) => { set({ subject }); setErr({ ...err, subject: undefined }) }} />
            <Field label={t.form.topic} value={b.topic} max={250} rows={3} count ph={w.topicPh} error={err.topic} onChange={(topic) => { set({ topic }); setErr({ ...err, topic: undefined }) }} />
          </>}
          {work.step === 2 && <>
            <h1>{w.s2}</h1>
            <Pick label={w.pages} value={String(b.count)} onChange={(v) => set({ count: +v })} options={PAGES.map((x) => [x, x])} />
            <Pick<WorkFormat> grid label={t.form.file} value={b.format} onChange={(format) => set({ format })} options={[['DOCX', w.word, w.wordHint], ['PDF', t.form.pdf, t.form.pdfHint]]} />
            <div className="list flat">{toggle('glossary', w.glossaryX)}{toggle('appendix', w.appendixX)}</div>
            <Field label={w.extra} value={b.extra} max={1000} rows={3} count optional ph={w.extraPh} onChange={(extra) => set({ extra })} />
            <p className="note"><Icon n="doc" /><span>{w.note}</span></p>
          </>}
          {work.step === 3 && <>
            <div><h1>{w.s3}</h1><p className="sub gap-xs">{w.s3x}</p></div>
            <Paper info={work.title} language={b.language} subject={b.subject} topic={b.topic} />
            <Field {...info('name')} ph={w.namePh} max={80} /><Field {...info('university')} ph={w.universityPh} /><Field {...info('faculty')} /><Field {...info('direction')} />
            <div className="pair"><Field {...info('course')} max={1} digits /><Field {...info('group')} max={20} /></div>
            <Field {...info('city')} max={40} />
            <Field {...info('department')} optional /><Field {...info('lead')} optional hint={w.leadHint} max={80} />
          </>}
        </div>
      </div>
      <Foot price={<WorkPrice pages={b.count} />}><Btn onClick={next}>{work.step === 1 ? t.next : work.step === 2 ? w.toTitle : t.design.makeOutline}</Btn></Foot>
    </>
  )
}

export function WorkOutline() {
  const { t, reset } = useApp()
  const { work, patchWork, clearWork } = useWork()
  return (
    <OutlineEditor title={work.brief.topic} hint={t.work.hint} note={t.work.note} items={work.outline} left={work.left} fresh={work.outlineFor === workKey(work.brief)} price={<WorkPrice pages={work.brief.count} />}
      load={async () => { const r = await api.workOutline(work.brief); patchWork({ outline: r.items, left: r.left, outlineFor: workKey(work.brief) }) }}
      put={(outline) => patchWork({ outline })}
      submit={async (items) => { const { order } = await api.workCheckout(work.brief, work.title, items); clearWork(); reset({ name: 'pay', id: order.id }) }} />
  )
}
