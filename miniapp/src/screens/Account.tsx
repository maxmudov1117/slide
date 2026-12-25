import { useEffect, useState } from 'react'
import { ApiError, api } from '../api'
import type { AppLang } from '../api'
import { emptyWork, useDraft, useWork } from '../draft'
import { APP_LANGS, date, money, sum } from '../i18n'
import type { Look } from '../tg'
import { haptic } from '../tg'
import { Big, Btn, Cell, Group, Icon, LoadError, Sheet, Sk, useAdminChat, useApp, useLoad } from '../ui'

type Open = 'lang' | 'look' | 'rules' | 'wipe' | null
const LANG_NAME = Object.fromEntries(APP_LANGS) as Record<AppLang, string>
const initials = (name: string) => name.trim().split(/\s+/).slice(0, 2).map((x) => [...x][0] ?? '').join('').toUpperCase() || 'Y'

/** Only what Telegram already tells us: the app does not ask for a name or a university. */
export function Settings() {
  const { t, lang, setLang, look, setLook, toast, go, reset, fail, reloadMe, me, meError } = useApp()
  const { clear } = useDraft(), { setWork } = useWork()
  const [open, setOpen] = useState<Open>(null), [busy, setBusy] = useState(false), s = t.settings
  const orders = useLoad(() => api.orders(), []), price = useLoad(() => api.price(10, null), []), chat = useAdminChat()
  useEffect(() => { reloadMe() }, [reloadMe]) // the balance may have changed since the app was opened
  const problem = (me ? null : meError) ?? orders.error
  const looks: [Look, string][] = [['dark', s.dark], ['light', s.light], ['auto', s.auto]]
  const close = () => setOpen(null)
  const wipe = async () => {
    setBusy(true)
    try { await api.wipe(); clear(); setWork((d) => emptyWork(d.brief.language)); reloadMe(); toast(s.wiped); reset({ name: 'home' }) } catch (e) {
      close(); setBusy(false)
      if (e instanceof ApiError && e.code === 'invalid_transition') toast(s.busy)
      else fail(e)
    }
  }
  const choice = <V extends string>(now: V, all: [V, string][], pick: (v: V) => void) => (
    <div className="list cells inset" role="radiogroup">{all.map(([v, name]) => <button key={v} className="cell plain" role="radio" aria-checked={v === now} onClick={() => { haptic.tap(); pick(v); close() }}><span className="g"><b>{name}</b></span>{v === now && <Icon n="check" />}</button>)}</div>
  )
  const name = me?.first_name.trim() || s.guest
  return (
    <>
      <div className="scroll"><Big title={s.title} />
        {problem ? <LoadError error={problem} onRetry={() => { reloadMe(); orders.reload(); price.reload() }} /> : <>
          {me ? <div className="who"><span className="ava" aria-hidden="true">{initials(name)}</span><span className="g"><b>{name}</b>{me.username && <span className="sub block">@{me.username}</span>}</span>{me.has_free && <span className="pill">{t.free}</span>}</div>
            : <div className="who"><Sk w="60px" h={60} /><span className="g"><Sk w="60%" /></span></div>}
          <Group label={t.orders.title}>
            <Cell icon="coin" tone="green" title={t.balance.title} value={me ? <b className="money">{sum(me.balance, t)}</b> : '…'} onClick={() => go({ name: 'balance' })} />
            {(me?.plans_on || me?.subscription) && <Cell icon="star" tone="orange" title={t.plan.cell} sub={me.subscription ? t.plan.until(date(me.subscription.ends_at)) : undefined} value={me.subscription ? t.plan.left(me.subscription.remaining) : t.plan.off} onClick={() => go({ name: 'plan' })} />}
            <Cell icon="gift" tone="indigo" title={s.first} sub={me?.has_free ? s.upTo : undefined} value={me ? (me.has_free ? t.free : s.used) : '…'} />
            {!!price.data?.amount && <Cell icon="slide" tone="gray" title={s.price} value={money(price.data.amount, t)} />}
            <Cell icon="orders" tone="blue" title={s.orders} value={orders.data?.length ?? '…'} onClick={() => go({ name: 'orders' })} />
          </Group>
          <Group label={s.app}>
            <Cell icon="globe" tone="blue" title={s.lang} value={LANG_NAME[lang]} onClick={() => setOpen('lang')} />
            <Cell icon="moon" tone="indigo" title={s.theme} value={looks.find(([v]) => v === look)?.[1]} onClick={() => setOpen('look')} />
          </Group>
          <Group label={s.help}>
            <Cell icon="chat" tone="green" title={s.admin} value={me ? s.hours(me.support.work_start, me.support.work_end) : undefined} onClick={() => chat(s.hello)} />
            <Cell icon="shield" tone="orange" title={s.rules} onClick={() => setOpen('rules')} />
          </Group>
          <div className="sec"><div className="list cells"><button className="cell danger" onClick={() => setOpen('wipe')}><span className="g"><b>{s.wipe}</b></span></button></div></div>
        </>}
      </div>
      {open === 'lang' && <Sheet title={s.lang} onClose={close}>{choice<AppLang>(lang, APP_LANGS, setLang)}</Sheet>}
      {open === 'look' && <Sheet title={s.theme} onClose={close}>{choice<Look>(look, looks, setLook)}</Sheet>}
      {open === 'rules' && <Sheet title={s.rules} onClose={close} action={<Btn onClick={() => { close(); chat(s.hello) }}>{s.admin}</Btn>}><div className="pad"><p>{s.rulesX}</p></div></Sheet>}
      {open === 'wipe' && <Sheet title={s.wipeT} onClose={close} action={<div className="stack8"><Btn kind="danger" busy={busy} onClick={() => void wipe()}>{s.wipeOk}</Btn><Btn kind="soft" onClick={close}>{t.cancel}</Btn></div>}><div className="pad"><p>{s.wipeX}</p></div></Sheet>}
    </>
  )
}
