import { useRef, useState } from 'react'
import { api } from '../api'
import type { Family, Theme } from '../api'
import { useDraft } from '../draft'
import { PriceTag, usePrice } from '../price'
import { haptic } from '../tg'
import { Btn, Foot, LoadError, Msg, SHOTS, Sheet, Sk, Slide, Steps, Top, useApp, useLoad } from '../ui'

export function Design() {
  const { t, go, fail, reset } = useApp()
  const { draft, patch } = useDraft()
  const [busy, setBusy] = useState(false)
  const [family, setFamily] = useState<Family | 'all'>('all'), [open, setOpen] = useState<string | null>(null)
  const list = useLoad(() => api.themes(draft.brief.subject), [draft.brief.subject])
  const price = usePrice(draft.brief.slides_count, draft.theme)
  const next = async () => {
    if (!draft.id) { reset({ name: 'form' }); return }
    setBusy(true)
    try { await api.edit(draft.id, { theme: draft.theme }); go({ name: 'outline', id: draft.id }) } catch (e) { fail(e) } finally { setBusy(false) }
  }
  const card = (x: Theme, wide?: boolean) => (
    <button key={x.code} className={`tap ${wide ? 'rec' : ''} ${draft.theme === x.code ? 'sel' : ''}`} aria-pressed={draft.theme === x.code} onClick={() => { haptic.tap(); setOpen(x.code) }}>
      <span className="frame"><Slide theme={x.code} lazy /></span><span className="meta"><b>{t.look[x.code]?.[0] ?? x.name}</b><span className="tag">{t.design[x.tier]}</span></span>
    </button>
  )
  const all = list.data ?? [], fit = all.filter((x) => x.suits), shown = all.filter((x) => family === 'all' || x.family === family)
  return (
    <>
      <div className="scroll">
        <Top back title={t.design.title} step="3/3" />
        <div className="pad form"><Steps n={3} all={3} /></div>
        {list.error ? <LoadError title={t.design.errT} error={list.error} onRetry={list.reload} /> : list.first ? <div aria-busy="true"><div className="pad gap-t"><Sk w="70%" h={28} /></div><div className="rail gap-t"><div className="rec"><Sk slide /></div><div className="rec"><Sk slide /></div></div><div className="grid gap-t">{[1, 2, 3, 4].map((i) => <Sk key={i} slide />)}</div></div>
          : <>
            {fit.length > 0 && <section className="gap-t"><div className="pad"><h1>{t.design.fit(draft.brief.subject.trim())}</h1></div><div className="rail gap-s">{fit.map((x) => card(x, true))}</div></section>}
            <section className="sec"><div className="sec-h"><h2>{t.design.every}</h2></div>
              <div className="rail chips" role="group" aria-label={t.design.every}>{(['all', ...Object.keys(t.family)] as (Family | 'all')[]).map((f) => <button key={f} className="chip" aria-pressed={family === f} onClick={() => { haptic.tap(); setFamily(f) }}>{f === 'all' ? t.all : t.family[f]}</button>)}</div>
              {shown.length ? <div className={`grid ${shown.length === 1 ? 'one' : ''}`}>{shown.map((x) => card(x))}</div> : <Msg title={t.design.emptyT} text={t.design.emptyX} />}
            </section></>}
      </div>
      {draft.theme && !list.error && <Foot price={<PriceTag quote={price} count={draft.brief.slides_count} />}><Btn busy={busy} onClick={() => void next()}>{t.design.makeOutline}</Btn></Foot>}
      {open && <ThemeSheet theme={all.find((x) => x.code === open)!} label={t.design.pick} onClose={() => setOpen(null)} onPick={() => { patch({ theme: open }); setOpen(null) }} />}
    </>
  )
}

export function ThemeSheet({ theme, label, onPick, onClose }: { theme: Theme; label: string; onPick(): void; onClose(): void }) {
  const { t } = useApp()
  const [i, setI] = useState(0)
  const [name, about] = t.look[theme.code] ?? [theme.name, '']
  const stage = useRef<HTMLDivElement>(null)
  const step = () => (stage.current?.firstElementChild as HTMLElement | null)?.offsetWidth ?? 1
  return (
    <Sheet title={name} sub={`${t.family[theme.family]}, ${t.design[theme.tier].toLowerCase()}`} onClose={onClose} action={<Btn onClick={onPick}>{label}</Btn>}>
      <div className="rail stage" ref={stage} onScroll={(e) => setI(Math.round(e.currentTarget.scrollLeft / (step() + 8)))}>{SHOTS.map((s) => <div key={s} className="frame"><Slide theme={theme.code} shot={s} alt={`${name}: ${t.design.kinds[s]}`} /></div>)}</div>
      <div className="pick">{SHOTS.map((s, n) => <button key={s} aria-pressed={n === i} onClick={() => stage.current?.scrollTo({ left: n * (step() + 8), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })}><Slide theme={theme.code} shot={s} small />{t.design.kinds[s]}</button>)}</div>
      <div className="facts">{about && <p>{about}</p>}<p className="sub">{t.design.subjects}: {t.fits[theme.family]}</p></div>
    </Sheet>
  )
}
