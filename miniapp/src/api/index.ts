import { tg } from '../tg'
import { ApiError } from './types'
import type { Material, Report, Sources, PlanInfo, Quote, Subs, AppLang, BalanceInfo, Brief, Checkout, Me, Order, Outline, OutlineItem, Product, Theme, WorkInfo } from './types'

export * from './types'

const force = import.meta.env.DEV ? new URLSearchParams(location.search).get('force') : null // loading | error | empty: for design review
// tests/check.html shows every status and the longest texts through an imitated server; removed from the real build
const fake = import.meta.env.DEV && new URLSearchParams(location.search).has('fake') ? (parent as unknown as { yopdimFake?: (path: string, method: string) => unknown }).yopdimFake : undefined
const KNOWN = ['validation_error', 'auth_invalid', 'user_blocked', 'not_found', 'invalid_transition', 'too_many_pending', 'low_balance', 'balance_left', 'too_many_queued', 'rewrite_limit', 'period_already_scheduled', 'outline_limit', 'regenerate_limit', 'ai_unavailable', 'rate_limited', 'file_expired']

async function send<V>(method: string, path: string, data?: unknown, token?: string): Promise<V> {
  if (fake) return structuredClone(fake(`/api/v1/${path}`, method)) as V
  let r: Response
  try {
    r = await fetch(`/api/v1/${path}`, { method, signal: AbortSignal.timeout?.(data instanceof FormData ? 120_000 : 20_000), headers: { ...(data === undefined || data instanceof FormData ? {} : { 'Content-Type': 'application/json' }), ...(token ? { Authorization: `Bearer ${token}` } : {}) }, body: data === undefined ? undefined : data instanceof FormData ? data : JSON.stringify(data) })
  } catch { throw new ApiError('network') }
  if (r.status === 204) return undefined as V
  const body = await r.json().catch(() => null) as { code?: string } | null
  if (r.ok && body) return body as V
  throw new ApiError((KNOWN.includes(body?.code ?? '') ? body?.code : 'server') as ApiError['code'])
}

/** In a plain browser the server lets a test person in, but only in its test mode. */
function testPerson(): number {
  const k = 'yopdim-test-person'
  try {
    const id = Number(localStorage.getItem(k)) || Math.floor(Math.random() * 2 ** 48)
    localStorage.setItem(k, String(id))
    return id
  } catch { return 1 }
}
let token: Promise<string> | null = null
const signIn = () => (tg?.initData ? send<{ token: string }>('POST', 'auth/telegram/', { init_data: tg.initData })
  : send<{ token: string }>('POST', 'test/login/', { id: testPerson() }).catch((e: unknown) => { throw e instanceof ApiError && e.code !== 'network' ? new ApiError('auth_invalid') : e })).then((x) => x.token)

/** Two parts of a screen that ask the same thing at the same moment share one answer. */
const asking = new Map<string, Promise<unknown>>()
function call<V>(method: string, path: string, data?: unknown): Promise<V> {
  if (method !== 'GET') { asking.clear(); return ask<V>(method, path, data) }
  const now = asking.get(path) as Promise<V> | undefined
  if (now) return now
  const p = ask<V>(method, path)
  asking.set(path, p)
  const forget = () => { if (asking.get(path) === p) asking.delete(path) }
  p.then(forget, forget)
  return p
}

async function ask<V>(method: string, path: string, data?: unknown): Promise<V> {
  if (force === 'loading') return new Promise(() => undefined)
  if (force === 'error') throw new ApiError('network')
  for (let again = false; ; again = true) {
    token ??= signIn()
    const mine = token
    try { return await send<V>(method, path, data, await mine) } catch (e) {
      if (token === mine && e instanceof ApiError && (e.code === 'auth_invalid' || e.code === 'network')) token = null
      if (again || !(e instanceof ApiError) || e.code !== 'auth_invalid') throw e
    }
  }
}
const order = (id: string, tail = '') => `orders/${id}/${tail}`
const seen = new Map<string, Promise<Quote>>()
const fresh = <V>(x: V) => { seen.clear(); return x } // the free one may have been used, or given with a new account

export const api = {
  me: () => call<Me>('GET', 'me/'),
  update: (p: { language?: AppLang; can_write?: boolean; usage_reminders?: boolean }) => call<Me>('PATCH', 'me/', p),
  wipe: async () => { await call('DELETE', 'me/'); token = null; seen.clear() },
  themes: async (subject: string) => { const l = await call<Theme[]>('GET', `themes/?subject=${encodeURIComponent(subject.trim())}`); return force === 'empty' ? [] : l },
  /** The server decides the price; the same question is not asked twice in one visit. */
  price: (slides_count: number, theme: string | null, product: Product = 'slides') => {
    const k = `${product}/${slides_count}/${theme}`
    const p = seen.get(k) ?? call<Quote>('POST', 'price/', { slides_count, theme, product })
    seen.set(k, p)
    p.catch(() => seen.delete(k))
    return p
  },
  orders: async () => { const l = await call<Order[]>('GET', 'orders/'); return force === 'empty' ? [] : l },
  order: (id: string) => call<Order>('GET', order(id)),
  create: (b: Brief & { theme: string | null }) => call<Order>('POST', 'orders/', b),
  createWork: (b: Brief & { work: WorkInfo }) => call<Order>('POST', 'orders/', { ...b, product: 'coursework' }),
  edit: (id: string, p: Partial<Brief & { theme: string | null; work: WorkInfo }>) => call<Order>('PATCH', order(id), p),
  remove: (id: string) => call<void>('DELETE', order(id)),
  outline: (id: string) => call<Outline>('GET', order(id, 'outline/')),
  makeOutline: (id: string) => call<Outline>('POST', order(id, 'outline/generate/')),
  editOutline: (id: string, items: OutlineItem[]) => call<Outline>('PATCH', order(id, 'outline/'), { items: items.map(({ id: row, title, body }) => ({ id: row, title, body })) }),
  checkout: (id: string) => call<Checkout>('POST', order(id, 'checkout/')).then(fresh),
  reopen: (id: string) => call<Order>('POST', order(id, 'reopen/')),
  /** The free first deck: pictures with our name now, the file after paying. */
  preview: (id: string) => call<{ pages: string[] }>('GET', order(id, 'preview/')),
  unlock: (id: string) => call<Order>('POST', order(id, 'unlock/')).then(fresh),
  payFromBalance: (id: string) => call<Order>('POST', order(id, 'pay-balance/')),
  plans: () => call<PlanInfo[]>('GET', 'plans/'),
  subs: () => call<Subs>('GET', 'subscriptions/'),
  buyPlan: (plan: string, from_balance: boolean) => call<Subs>('POST', 'subscriptions/', { plan, from_balance }).then(fresh),
  dropPlan: (id: string) => call<Subs>('DELETE', `subscriptions/${id}/`),
  startPlan: (id: string) => call<Subs>('POST', `subscriptions/${id}/start-now/`).then(fresh),
  refundPlan: (id: string) => call<Subs>('POST', `subscriptions/${id}/refund/`).then(fresh),
  testPlan: (a: 'confirm' | 'reject') => call<Subs>('POST', `test/subscription/${a}/`).then(fresh),
  balance: () => call<BalanceInfo>('GET', 'balance/'),
  topUp: (amount: number) => call<BalanceInfo>('POST', 'balance/', { amount }),
  testTopUp: (a: 'confirm' | 'reject') => call<BalanceInfo>('POST', `test/topup/${a}/`),
  file: (id: string, fmt = '') => call<{ url: string; name: string }>('GET', order(id, `file/${fmt ? `?fmt=${fmt}` : ''}`)),
  materials: (id: string) => call<Material[]>('GET', order(id, 'materials/')),
  addMaterial: (id: string, f: File) => { const d = new FormData(); d.append('file', f); return call<Material[]>('POST', order(id, 'materials/'), d) },
  dropMaterial: (id: string, m: number) => call<Material[]>('DELETE', order(id, `materials/${m}/`)),
  sources: (id: string) => call<Sources>('GET', order(id, 'sources/')),
  pickSources: (id: string, off: number[]) => call<Sources>('PATCH', order(id, 'sources/'), { off }),
  report: (id: string) => call<Report>('GET', order(id, 'report/')),
  rewrite: (id: string, sections: string[], comment: string) => call<Order>('POST', order(id, 'rewrite/'), { sections, comment }),
  event: (name: 'app_open' | 'admin_chat_opened', id?: string) => { call('POST', 'events/', { name, order: id }).catch(() => undefined) },
  /** Works only while the server runs in test mode: the tester plays the operator. */
  operator: (id: string, action: 'confirm' | 'reject' | 'rerun' | 'refund' | 'cancel' | 'approve' | 'unfit') => call<Order>('POST', `test/orders/${id}/${action}/`),
}
