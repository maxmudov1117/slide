import { ApiError } from './types'
import type { Api, Brief, Checkout, Family, Me, Order, OutlineItem, Plan, Price, Theme, WorkBrief } from './types'

/** Test mode: the whole order flow without a server. Nothing leaves the phone, no money is involved. */
const PER_SLIDE = 700
const PER_PAGE = 1000 // sample: the owner has not set the coursework price yet
const FREE_LIMIT = 10
const OUTLINES_PER_DAY = 5
const KEY = 'yopdim-test-3'
const PLANS: Plan[] = [
  { id: 'start', slides: 30, price: 18_000, days: 30 },
  { id: 'student', slides: 60, price: 33_000, days: 30 },
  { id: 'exam', slides: 120, price: 60_000, days: 30 },
]
const THEMES: [string, string, Family, boolean, string[]][] = [
  ['tabiat_01', 'Tabiat 01', 'tabiat', false, ['biolog', 'tibb', 'ekolog', 'kimyo', 'geogr', 'медиц', 'хими']],
  ['akademik_01', 'Akademik 01', 'akademik', false, ['huquq', 'pedagog', 'filolog', 'bank', 'iqtisod', 'moliya', 'прав', 'эконом']],
  ['minimal_01', 'Minimal 01', 'minimal', false, ['menej', 'psixolog', 'falsafa', 'менедж', 'психолог']],
  ['tech_01', 'Tech 01', 'tech', true, ['dastur', 'informat', 'matemat', 'fizika', 'muhandis', 'програм', 'физик', 'матем']],
  ['tarixiy_01', 'Tarixiy 01', 'tarixiy', true, ['tarix', 'adabiyot', 'san’at', "san'at", 'madaniyat', 'истори', 'литерат']],
  ['ijodiy_01', 'Ijodiy 01', 'ijodiy', true, ['market', 'dizayn', 'til', 'jurnal', 'маркет', 'дизайн', 'язык']],
]
const PLANNED: Record<Brief['language'], { agenda: string; end: string; body: string[] }> = {
  'uz-Latn': { agenda: 'Reja', end: 'Xulosa', body: ['Mavzuning dolzarbligi', 'Asosiy tushunchalar', 'Tarixiy rivojlanishi', 'Tuzilishi va tarkibi', 'Hozirgi holat tahlili', 'Afzallik va kamchiliklari', 'Amaliy misol', 'Muammolar va yechimlar', 'O‘zbekiston tajribasi', 'Xorij tajribasi', 'Taqqoslash', 'Istiqbollar'] },
  'uz-Cyrl': { agenda: 'Режа', end: 'Хулоса', body: ['Мавзунинг долзарблиги', 'Асосий тушунчалар', 'Тарихий ривожланиши', 'Тузилиши ва таркиби', 'Ҳозирги ҳолат таҳлили', 'Афзаллик ва камчиликлари', 'Амалий мисол', 'Муаммолар ва ечимлар', 'Ўзбекистон тажрибаси', 'Хориж тажрибаси', 'Таққослаш', 'Истиқболлар'] },
  ru: { agenda: 'План', end: 'Выводы', body: ['Актуальность темы', 'Основные понятия', 'История развития', 'Структура и состав', 'Анализ текущего состояния', 'Преимущества и недостатки', 'Практический пример', 'Проблемы и решения', 'Опыт Узбекистана', 'Зарубежный опыт', 'Сравнение', 'Перспективы'] },
  en: { agenda: 'Agenda', end: 'Conclusion', body: ['Why the topic matters', 'Key concepts', 'Historical development', 'Structure and components', 'Current situation', 'Strengths and weaknesses', 'Practical example', 'Problems and solutions', 'The case of Uzbekistan', 'International experience', 'Comparison', 'Outlook'] },
}
const CHAPTERS: Record<Brief['language'], { intro: string; ch: [string, string]; one: string[]; two: string[]; end: string; glossary: string; sources: string; appendix: string }> = {
  'uz-Latn': { intro: 'Kirish', ch: ['I bob. Nazariy asoslar', 'II bob. Amaliy tahlil'], one: ['Asosiy tushunchalar va mohiyati', 'Rivojlanish bosqichlari', 'Huquqiy va uslubiy asoslari'], two: ['Hozirgi holat tahlili', 'Mavjud muammolar', 'Takomillashtirish yo‘llari'], end: 'Xulosa va takliflar', glossary: 'Glossariy', sources: 'Foydalanilgan adabiyotlar', appendix: 'Ilovalar' },
  'uz-Cyrl': { intro: 'Кириш', ch: ['I боб. Назарий асослар', 'II боб. Амалий таҳлил'], one: ['Асосий тушунчалар ва моҳияти', 'Ривожланиш босқичлари', 'Ҳуқуқий ва услубий асослари'], two: ['Ҳозирги ҳолат таҳлили', 'Мавжуд муаммолар', 'Такомиллаштириш йўллари'], end: 'Хулоса ва таклифлар', glossary: 'Глоссарий', sources: 'Фойдаланилган адабиётлар', appendix: 'Иловалар' },
  ru: { intro: 'Введение', ch: ['Глава I. Теоретические основы', 'Глава II. Практический анализ'], one: ['Основные понятия и сущность', 'Этапы развития', 'Правовые и методические основы'], two: ['Анализ текущего состояния', 'Существующие проблемы', 'Пути совершенствования'], end: 'Заключение и предложения', glossary: 'Глоссарий', sources: 'Список литературы', appendix: 'Приложения' },
  en: { intro: 'Introduction', ch: ['Chapter I. Theoretical background', 'Chapter II. Practical analysis'], one: ['Key concepts', 'Stages of development', 'Legal and methodological basis'], two: ['Current situation', 'Existing problems', 'Ways to improve'], end: 'Conclusion and recommendations', glossary: 'Glossary', sources: 'References', appendix: 'Appendices' },
}
const LANG = { 'uz-Latn': "O‘zbek (lotin)", 'uz-Cyrl': "O‘zbek (kirill)", ru: 'Rus', en: 'Ingliz' }

interface Saved extends Order { paidAt?: number; fail?: boolean }
interface Db { seq: number; freeLeft: number; outlines: Record<string, number>; me: Omit<Me, 'freeLeft'>; orders: Saved[] }

const blank = (): Db => ({
  seq: 1001, freeLeft: 1, outlines: {}, orders: [],
  me: { firstName: '', subscription: null, titleInfo: { university: '', faculty: '', department: '', direction: '', course: '', group: '', name: '', lead: '', city: '' } },
})
let db: Db
try { db = JSON.parse(localStorage.getItem(KEY) ?? 'null') ?? blank() } catch { db = blank() }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(db)) } catch { /* private mode: keep it in memory */ } }

const force = new URLSearchParams(location.search).get('force') // loading | error | empty: for design review
const answer = <T,>(make: () => T, ms = 350): Promise<T> => new Promise((ok, no) => {
  if (force === 'loading') return
  setTimeout(() => {
    if (force === 'error') { no(new ApiError('network')); return }
    try { ok(structuredClone(make())) } catch (e) { no(e) }
  }, ms)
})
const today = () => new Date().toISOString().slice(0, 10)
const money = (n: number) => String(n).replace(/\B(?=(\d{3})+$)/g, ' ')
const themeOf = (code: string | null) => THEMES.find((t) => t[0] === code)

/** The worker, imitated from the clock: queue 3 s, then a slide every 0.7 s. */
function live(o: Saved): Order {
  if (o.paidAt && (o.status === 'queued' || o.status === 'generating')) {
    const t = (Date.now() - o.paidAt) / 1000 - 3, pace = o.kind === 'work' ? 0.3 : 0.7
    if (t < 0) o.status = 'queued'
    else {
      o.done = Math.min(o.count, Math.floor(t / pace))
      o.status = 'generating'
      if (o.fail && o.done > o.count / 2) {
        o.status = 'failed'
        if (o.price.mode === 'free') db.freeLeft = 1
        if (o.price.mode === 'subscription' && db.me.subscription) db.me.subscription.left += o.count
      } else if (o.done >= o.count) { o.status = 'done'; if (o.kind !== 'work') o.fileUrl = `/samples/${o.theme}.pptx` }
    }
    save()
  }
  return o
}
const find = (id: string): Saved => { const o = db.orders.find((x) => x.id === id); if (!o) throw new ApiError('not_found'); return o }

function price(count: number, theme: string | null): Price {
  const sub = db.me.subscription
  if (sub && sub.left >= count) return { mode: 'subscription', amount: 0, perUnit: PER_SLIDE, watermark: false }
  if (db.freeLeft > 0 && count <= FREE_LIMIT && !themeOf(theme)?.[3]) return { mode: 'free', amount: 0, perUnit: PER_SLIDE, watermark: true }
  return { mode: 'pay', amount: count * PER_SLIDE, perUnit: PER_SLIDE, watermark: true }
}

const workPrice = (pages: number): Price => ({ mode: 'pay', amount: pages * PER_PAGE, perUnit: PER_PAGE, watermark: false })
function countOutline(): number {
  const used = db.outlines[today()] ?? 0
  if (used >= OUTLINES_PER_DAY) throw new ApiError('outline_limit')
  db.outlines = { [today()]: used + 1 }
  save()
  return used
}

const message = (o: Order) => [
  'Assalomu alaykum!', `Menga ${o.kind === 'work' ? `kurs ishi kerak: ${o.count} bet` : `taqdimot kerak: ${o.count} ta slayd`} (${money(o.price.amount)} so‘m).`, '',
  `🆔 Buyurtma: ${o.number}`, `📚 Fan: ${o.subject}`, `📝 Mavzu: ${o.topic}`, `🌐 Til: ${LANG[o.language]}`,
  ...(o.kind === 'work' ? [] : [`🎨 Dizayn: ${themeOf(o.theme)?.[1] ?? ''}`]), `📄 Format: ${o.format}`, ...(o.extra ? [`ℹ️ Qo‘shimcha: ${o.extra}`] : []),
].join('\n')
const toPay = (o: Order): Checkout => ({ order: o, message: message(o), link: null }) // the admin account is not chosen yet

export const testApi: Api = {
  test: true,
  me: () => answer(() => ({ ...db.me, freeLeft: db.freeLeft }), 200),
  themes: (subject) => answer((): Theme[] => {
    if (force === 'empty') return []
    const s = subject.toLowerCase()
    const list = THEMES.map(([code, name, family, premium, subjects]) => ({ code, name, family, premium, subjects, recommended: false }))
    const rank = [...list].sort((a, b) => Number(b.subjects.some((x) => s.includes(x))) - Number(a.subjects.some((x) => s.includes(x))))
    rank.slice(0, 3).forEach((t) => { t.recommended = true })
    return rank
  }),
  price: (count, theme) => Promise.resolve(price(count, theme)),
  outline: (b) => answer(() => {
    const used = countOutline()
    const p = PLANNED[b.language], n = b.count - 3
    const body = Array.from({ length: n }, (_, i) => p.body[i % 12] + (i >= 12 ? ` (${Math.floor(i / 12) + 1})` : ''))
    const items: OutlineItem[] = [b.topic, p.agenda, ...body, p.end].map((title, i, all) => ({ id: `${used}-${i}`, title, fixed: i < 2 || i === all.length - 1 }))
    return { items, left: OUTLINES_PER_DAY - used - 1 }
  }, 1800),
  checkout: (b, theme, outline) => answer(() => {
    const pr = price(b.count, theme)
    const o: Saved = { ...b, kind: 'slides', id: String(db.seq), number: `SL-${db.seq}`, theme, price: pr, outline, done: 0, createdAt: new Date().toISOString(), status: 'awaiting_payment' }
    db.seq += 1
    if (pr.mode !== 'pay') {
      o.status = 'queued'
      o.paidAt = Date.now()
      if (pr.mode === 'free') db.freeLeft = 0
      else if (db.me.subscription) db.me.subscription.left -= b.count
    }
    db.orders.unshift(o)
    save()
    return toPay(o)
  }),
  workPrice: (pages) => Promise.resolve(workPrice(pages)),
  workOutline: (b: WorkBrief) => answer(() => {
    const used = countOutline(), c = CHAPTERS[b.language]
    const row = (title: string, no?: string): Omit<OutlineItem, 'id'> => ({ title, fixed: !no, ...(no ? { no } : {}) })
    const items = [row(c.intro), row(c.ch[0]), ...c.one.map((x, i) => row(x, `1.${i + 1}`)), row(c.ch[1]), ...c.two.map((x, i) => row(x, `2.${i + 1}`)), row(c.end),
      ...(b.glossary ? [row(c.glossary)] : []), row(c.sources), ...(b.appendix ? [row(c.appendix)] : [])]
    return { items: items.map((x, i) => ({ ...x, id: `w${used}-${i}` })), left: OUTLINES_PER_DAY - used - 1 }
  }, 1800),
  workCheckout: (b, titleInfo, outline) => answer(() => {
    const o: Saved = { ...b, kind: 'work', titleInfo, id: String(db.seq), number: `KI-${db.seq}`, theme: '', price: workPrice(b.count), outline, done: 0, createdAt: new Date().toISOString(), status: 'awaiting_payment' }
    db.seq += 1
    db.me.titleInfo = titleInfo
    db.orders.unshift(o)
    save()
    return toPay(o)
  }),
  orders: () => answer(() => (force === 'empty' ? [] : db.orders.map(live)), 250),
  order: (id) => answer(() => live(find(id)), 120),
  payMessage: (id) => answer(() => toPay(live(find(id))), 150),
  retry: (id) => answer(() => { const o = find(id); o.fail = false; o.status = 'queued'; o.done = 0; o.paidAt = Date.now(); save() }),
  plans: () => answer(() => (force === 'empty' ? [] : PLANS)),
  requestPlan: (id) => answer(() => {
    const p = PLANS.find((x) => x.id === id)
    if (!p) throw new ApiError('not_found')
    return { message: `Assalomu alaykum!\nMenga ⭐ obuna kerak: ${p.slides} slayd, ${p.days} kun (${money(p.price)} so‘m).\n\n🆔 So‘rov: OB-${db.seq}`, link: null }
  }, 150),
  requestThesis: (topic) => answer(() => ({ message: `Assalomu alaykum!\nBMI bo‘yicha maslahat kerak.\n\n📝 Mavzu: ${topic}`, link: null }), 150),
  wipe: () => answer(() => { db = blank(); save() }),
}

/** Buttons of the test panel: what the admin and the worker will do in the real app. */
export const testTools = {
  confirm(id: string) { const o = find(id); o.status = 'queued'; o.paidAt = Date.now(); delete o.reason; save() },
  reject(id: string) { const o = find(id); o.status = 'rejected'; o.reason = 'amount'; save() },
  failNext(id: string) { const o = find(id); o.fail = true; o.status = 'queued'; o.paidAt = Date.now(); save() },
  subscribe(planId: string) {
    const p = PLANS.find((x) => x.id === planId) ?? PLANS[1]
    const old = db.me.subscription, from = old ? Math.max(Date.now(), Date.parse(old.endsAt)) : Date.now()
    db.me.subscription = { plan: p.id, left: (old?.left ?? 0) + p.slides, total: (old?.left ?? 0) + p.slides, endsAt: new Date(from + p.days * 864e5).toISOString() }
    save()
  },
}
