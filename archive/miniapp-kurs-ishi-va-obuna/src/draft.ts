import { createContext, useContext } from 'react'
import type { Brief, OutlineItem, TitleInfo, WorkBrief } from './api'

export interface Draft { step: 1 | 2; brief: Brief; theme: string | null; outline: OutlineItem[]; outlineFor: string; left: number }
export const emptyDraft = (language: Brief['language']): Draft => ({
  step: 1, brief: { subject: '', topic: '', count: 10, language, format: 'PPTX', extra: '' }, theme: null, outline: [], outlineFor: '', left: 5,
})
/** An outline belongs to these answers; changing them means a new outline. */
export const outlineKey = (b: Brief) => JSON.stringify([b.subject, b.topic, b.count, b.language, b.extra])

export const DraftCtx = createContext<{ draft: Draft; patch(p: Partial<Draft>): void; brief(p: Partial<Brief>): void; clear(): void } | null>(null)
export const useDraft = () => { const c = useContext(DraftCtx); if (!c) throw new Error('no draft'); return c }

/** Coursework has its own draft: a student often prepares both at once. */
export interface WorkDraft { step: 1 | 2 | 3; brief: WorkBrief; title: TitleInfo; outline: OutlineItem[]; outlineFor: string; left: number }
export const emptyTitle: TitleInfo = { university: '', faculty: '', department: '', direction: '', course: '', group: '', name: '', lead: '', city: '' }
export const emptyWork = (language: Brief['language'], title = emptyTitle): WorkDraft => ({
  step: 1, brief: { subject: '', topic: '', count: 30, language, format: 'DOCX', extra: '', glossary: false, appendix: false }, title, outline: [], outlineFor: '', left: 5,
})
export const workKey = (b: WorkBrief) => JSON.stringify([b.subject, b.topic, b.language, b.extra, b.glossary, b.appendix])
export const WorkCtx = createContext<{ work: WorkDraft; patchWork(p: Partial<WorkDraft>): void; clearWork(everything?: boolean): void } | null>(null)
export const useWork = () => { const c = useContext(WorkCtx); if (!c) throw new Error('no work draft'); return c }
