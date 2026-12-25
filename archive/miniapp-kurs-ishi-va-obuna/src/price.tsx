import { useEffect, useState } from 'react'
import { api } from './api'
import type { Price } from './api'
import { money } from './i18n'
import { useApp } from './ui'

/** Price always comes from the server side of the API; the screen never multiplies anything itself. */
export function usePrice(count: number, theme: string | null) {
  const [p, set] = useState<Price | null>(null)
  useEffect(() => { let live = true; void api.price(count, theme).then((x) => { if (live) set(x) }); return () => { live = false } }, [count, theme])
  return p
}
export function PriceTag({ p, count }: { p: Price | null; count: number }) {
  const { t } = useApp()
  return <><span className="cap block">{p?.mode === 'subscription' ? t.tabs.plan : t.slides(count)}</span><b>{!p ? '…' : p.mode === 'pay' ? money(p.amount, t) : p.mode === 'free' ? t.free : t.slides(count)}</b></>
}
