export type AppLang = 'uz' | 'ru'
export type DeckLang = 'uz-Latn' | 'uz-Cyrl' | 'ru' | 'en'
export type Format = 'PPTX' | 'PDF'
export type WorkFormat = 'DOCX' | 'PDF'
export type Status = 'awaiting_payment' | 'queued' | 'generating' | 'done' | 'failed' | 'rejected' | 'expired' | 'refunded'
export type PayMode = 'free' | 'subscription' | 'pay'
export type Family = 'akademik' | 'minimal' | 'tech' | 'tabiat' | 'tarixiy' | 'ijodiy'

export interface Theme { code: string; name: string; family: Family; premium: boolean; subjects: string[]; recommended: boolean }
/** Asked only for coursework, on its own title-page step. Remembered for the next one. */
export interface TitleInfo { university: string; faculty: string; department: string; direction: string; course: string; group: string; name: string; lead: string; city: string }
export type Kind = 'slides' | 'work'
export interface Subscription { plan: string; left: number; total: number; endsAt: string }
export interface Me { firstName: string; freeLeft: number; subscription: Subscription | null; titleInfo: TitleInfo }
export interface Brief { subject: string; topic: string; count: number; language: DeckLang; format: Format; extra: string }
/** Answers for coursework. `count` is the number of pages. */
export interface WorkBrief extends Omit<Brief, 'format'> { format: WorkFormat; glossary: boolean; appendix: boolean }
export interface OutlineItem { id: string; title: string; fixed: boolean; no?: string }
export interface Price { mode: PayMode; amount: number; perUnit: number; watermark: boolean }
export interface Order extends Omit<Brief, 'format'> {
  kind: Kind; format: Format | WorkFormat; titleInfo?: TitleInfo
  id: string; number: string; theme: string; status: Status; price: Price; createdAt: string
  outline: OutlineItem[]; done: number; reason?: string; fileUrl?: string
}
export interface Plan { id: string; slides: number; price: number; days: number }
export interface Checkout { order: Order; message: string; link: string | null }

export class ApiError extends Error {
  code: 'network' | 'outline_limit' | 'outline_failed' | 'not_found'
  constructor(code: ApiError['code']) { super(code); this.code = code }
}

/** Every screen talks to this interface. The test version keeps data in the browser; the real one will call Django. */
export interface Api {
  test: boolean
  me(): Promise<Me>
  themes(subject: string): Promise<Theme[]>
  price(count: number, theme: string | null): Promise<Price>
  outline(b: Brief): Promise<{ items: OutlineItem[]; left: number }>
  checkout(b: Brief, theme: string, outline: OutlineItem[]): Promise<Checkout>
  workPrice(pages: number): Promise<Price>
  workOutline(b: WorkBrief): Promise<{ items: OutlineItem[]; left: number }>
  workCheckout(b: WorkBrief, title: TitleInfo, outline: OutlineItem[]): Promise<Checkout>
  orders(): Promise<Order[]>
  order(id: string): Promise<Order>
  payMessage(id: string): Promise<Checkout>
  retry(id: string): Promise<void>
  plans(): Promise<Plan[]>
  requestPlan(id: string): Promise<{ message: string; link: string | null }>
  requestThesis(topic: string): Promise<{ message: string; link: string | null }>
  wipe(): Promise<void>
}
