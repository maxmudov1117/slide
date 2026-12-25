export type AppLang = 'uz' | 'uz-Cyrl' | 'ru'
export type DeckLang = 'uz-Latn' | 'uz-Cyrl' | 'ru' | 'en'
export type Format = 'pptx' | 'pdf' | 'docx'
export type Product = 'slides' | 'coursework'
export type WorkKind = 'kurs' | 'mustaqil' | 'loyiha'
/** The order form of docs/KURS-ISHI-SHABLONI.txt. Asked only for a coursework. */
export interface TitleInfo { university: string; faculty: string; department: string; direction: string; course: string; group: string; name: string; lead: string; city: string }
export interface WorkInfo { kind: WorkKind; glossary: boolean; appendix: string; sources: string; title: TitleInfo }
export type Status = 'draft' | 'outline_ready' | 'awaiting_payment' | 'queued' | 'generating' | 'done' | 'failed' | 'rejected' | 'expired' | 'refunded' | 'cancelled' | 'review' | 'preview'
export type Family = 'akademik' | 'minimal' | 'tech' | 'tabiat' | 'tarixiy' | 'ijodiy'

/** These names are the ones the server uses (docs: /api/v1/schema/). */
export interface Theme { code: string; name: string; family: Family; tier: 'simple' | 'premium'; suits: boolean }
export interface Me {
  first_name: string; username: string; has_free: boolean; balance: number; usage_reminders: boolean; plans_on: boolean
  subscription: { name: string; remaining: number; limit: number; ends_at: string; includes_premium: boolean } | null
  language: AppLang; can_write: boolean
  support: { admin_username: string; work_start: string; work_end: string; test_mode: boolean }
}
export interface Brief { subject: string; topic: string; slides_count: number; language: DeckLang; output_format: Format; extra: string }
export interface Order extends Brief {
  product: Product; work: WorkInfo
  id: string; number: string; theme: string | null; status: Status; amount: number; expires_at: string | null
  reason: string; progress: 'text' | 'file' | null; preview_pages: number; has_file: boolean; from_balance: boolean; mode: Quote['mode']; delivered: boolean; created_at: string
}
export type RowKind = 'intro' | 'chapter' | 'section' | 'end' | 'glossary' | 'sources' | 'appendix'
/** First the plan, then the free look, then money. `why` says why the plan does not cover it, `full` what the file costs after the free look. */
export interface Quote { mode: 'free' | 'plan' | 'pay'; amount: number; left: number | null; why: '' | 'limit' | 'theme'; full: number }
export interface PlanInfo { code: string; name: string; price: number; days: number; slide_limit: number; includes_premium: boolean; full_price: number }
export interface Period { id: string; number: string; name: string; price: number; starts_at: string; ends_at: string; includes_premium: boolean; limit: number; reserved: number; committed: number; remaining: number; refundable: boolean }
export interface Subs {
  current: Period | null; next: Period | null; pending: (Period & { admin_username: string; message: string; url: string }) | null; last_reject: string
  entries: { id: number; kind: 'reserve' | 'release' | 'return' | 'grant'; amount: number; number: string; created_at: string }[]
}
export interface Material { id: number; name: string; status: 'pending' | 'ready' | 'failed' }
export interface Sources { state: '' | 'pending' | 'ready'; wanted: number; items: { group: string; text: string; url: string; off: boolean }[] }
export interface Report { items: { where: string; kind: 'number' | 'source'; text: string }[]; sources: number; wanted: number; sections: { id: string; title: string }[]; rewrites_left: number }
export interface OutlineItem { id: string; title: string; body: string; kind?: RowKind }
export interface Outline extends Quote { status: 'empty' | 'pending' | 'ready' | 'failed' | 'refused'; items: OutlineItem[]; regenerations_left: number; slides_count: number; product: Product; topic: string }
export interface BalanceInfo {
  balance: number; last_reject: string
  pending: { number: string; amount: number; admin_username: string; message: string; url: string } | null
  entries: { id: number; kind: 'topup' | 'order' | 'refund' | 'payout' | 'plan'; amount: number; number: string; created_at: string }[]
}
export interface Checkout { number: string; status: Status; amount: number; expires_at: string | null; payment: { admin_username: string; message: string; url: string } | null }

type Code = 'network' | 'server' | 'validation_error' | 'auth_invalid' | 'user_blocked' | 'not_found' | 'invalid_transition' | 'too_many_pending' | 'low_balance' | 'balance_left' | 'too_many_queued' | 'rewrite_limit' | 'period_already_scheduled' | 'outline_limit' | 'regenerate_limit' | 'ai_unavailable' | 'rate_limited' | 'file_expired'
export class ApiError extends Error {
  code: Code
  constructor(code: Code) { super(code); this.code = code }
}
