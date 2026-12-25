import { useEffect, useState } from 'react'
import { api } from './api'
import type { Product, Quote } from './api'
import { money, sum } from './i18n'
import { useApp } from './ui'

/** The server decides how a deck is paid and what it costs; dragging the slider asks only when the finger rests. */
export function usePrice(count: number, theme: string | null, product: Product = 'slides') {
  const [p, set] = useState<Quote | null>(null)
  useEffect(() => {
    let live = true
    const h = setTimeout(() => { api.price(count, theme, product).then((x) => { if (live) set(x) }, () => { if (live) set(null) }) }, 200)
    return () => { live = false; clearTimeout(h) }
  }, [count, theme, product])
  return p
}
export function PriceTag({ quote: q, count, pages }: { quote: Quote | null; count: number; pages?: boolean }) {
  const { t } = useApp()
  const plan = q?.mode === 'plan' && q.left !== null
  return <><span className="cap block">{pages ? t.pages(count) : t.slides(count)}{plan ? `, ${t.plan.rest((q.left ?? 0) - count)}` : q?.mode === 'free' ? `, ${t.look1.file(sum(q.full, t))}` : ''}</span><b>{!q ? '…' : plan ? t.plan.from : q.mode === 'free' ? t.look1.tag : money(q.amount, t)}</b></>
}
