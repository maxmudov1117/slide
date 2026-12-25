import { createContext, useContext } from 'react'
import type { Brief, DeckLang, Order, TitleInfo, WorkInfo } from './api'

/** What the student has typed. The order itself lives on the server from the moment the form is complete. */
export interface Draft { step: 1 | 2; brief: Brief; theme: string | null; id: string | null }
export const emptyDraft = (language: DeckLang): Draft => ({ step: 1, brief: { subject: '', topic: '', slides_count: 10, language, output_format: 'pptx', extra: '' }, theme: null, id: null })
export const newDraft = (d: Draft): Draft => (d.id ? emptyDraft(d.brief.language) : { ...d, step: 1 })
export const fromOrder = (o: Order): Draft => ({ step: 1, id: o.id, theme: o.theme, brief: { subject: o.subject, topic: o.topic, slides_count: o.slides_count, language: o.language, output_format: o.output_format, extra: o.extra } })

export const DraftCtx = createContext<{ draft: Draft; patch(p: Partial<Draft>): void; brief(p: Partial<Brief>): void; clear(): void } | null>(null)
export const useDraft = () => { const c = useContext(DraftCtx); if (!c) throw new Error('no draft'); return c }

/** A coursework has its own form; its title page is remembered for the next one. */
export interface WorkDraft { step: 1 | 2 | 3; brief: Brief; work: WorkInfo; id: string | null }
export const emptyTitle: TitleInfo = { university: '', faculty: '', department: '', direction: '', course: '', group: '', name: '', lead: '', city: '' }
export const emptyWork = (language: DeckLang, title = emptyTitle): WorkDraft => ({
  step: 1, id: null, brief: { subject: '', topic: '', slides_count: 25, language, output_format: 'docx', extra: '' }, work: { kind: 'kurs', glossary: false, appendix: '', sources: '', title },
})
export const newWork = (d: WorkDraft): WorkDraft => (d.id ? emptyWork(d.brief.language, d.work.title) : { ...d, step: 1 })
export const workFromOrder = (o: Order): WorkDraft => ({ step: 1, id: o.id, brief: fromOrder(o).brief, work: { kind: o.work.kind, glossary: o.work.glossary, appendix: o.work.appendix || '', sources: o.work.sources ?? '', title: { ...emptyTitle, ...o.work.title } } })
export const WorkCtx = createContext<{ work: WorkDraft; setWork(f: (d: WorkDraft) => WorkDraft): void } | null>(null)
export const useWork = () => { const c = useContext(WorkCtx); if (!c) throw new Error('no work draft'); return c }
