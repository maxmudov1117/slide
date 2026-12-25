import { useState } from 'react'
import { api } from '../api'
import type { AppLang } from '../api'
import { testTools } from '../api/test'
import { useDraft, useWork } from '../draft'
import { day, money } from '../i18n'
import type { Look } from '../tg'
import { haptic } from '../tg'
import { Btn, LoadError, Msg, Pick, Sheet, Sk, Top, useAdminChat, useApp, useLoad } from '../ui'
import { Bubble } from './Orders'

export function Plans() {
  const { t, lang, toast } = useApp()
  const chat = useAdminChat()
  const me = useLoad(() => api.me(), []), l = useLoad(() => api.plans(), [])
  const [id, setId] = useState('student'), [msg, setMsg] = useState<{ message: string; link: string | null } | null>(null)
  const sub = me.data?.subscription, err = l.error ?? me.error
  const p = l.data?.find((x) => x.id === id)
  return (
    <div className="scroll"><Top title={t.plan.title} />
      {err ? <LoadError title={t.plan.errT} onRetry={() => { l.reload(); me.reload() }} /> : l.first || me.first ? <div className="pad form" aria-busy="true"><Sk w="70%" h={28} /><Sk h={96} r /><Sk h={260} r /></div>
        : !l.data?.length ? <Msg icon="plan" title={t.plan.emptyT} text={t.plan.emptyX} />
          : <div className="pad form">
            {sub ? <div><h1>{t.plan.active(day(sub.endsAt, lang))}</h1><div className="bar gap-m" role="progressbar" aria-valuemin={0} aria-valuemax={sub.total} aria-valuenow={sub.left}><i style={{ width: `${(sub.left / sub.total) * 100}%` }} /></div><p className="sub gap-xs">{t.plan.left(sub.left, sub.total)}</p></div>
              : <div><h1>{t.plan.head}</h1><p className="sub gap-xs">{t.plan.text}</p></div>}
            <section>{sub && <div className="sec-h bare"><h2>{t.plan.extend}</h2></div>}
              <div className="list flat" role="radiogroup" aria-label={t.plan.title}>{l.data.map((x) => <button key={x.id} className="row" role="radio" aria-checked={x.id === id} onClick={() => { haptic.tap(); setId(x.id) }}><span className="radio" /><span className="g"><b>{t.slides(x.slides)}</b><span className="cap block">{t.plan.per(money(Math.round(x.price / x.slides), t))}</span></span><b className="nw">{money(x.price, t)}</b></button>)}</div></section>
            <Btn onClick={() => void api.requestPlan(id).then(setMsg)}>{sub ? t.plan.extend : t.plan.ask}</Btn>
            <ul className="facts2"><li>{t.plan.f1}</li><li>{t.plan.f2}</li><li>{t.plan.f3}</li></ul>
          </div>}
      {msg && p && <Sheet title={t.plan.sheet} sub={`${t.slides(p.slides)}, ${money(p.price, t)}`} onClose={() => setMsg(null)}
        action={<div className="stack8"><Btn onClick={() => { setMsg(null); chat(msg.link) }}>{t.pay.write}</Btn>{api.test && <Btn kind="soft" onClick={() => { testTools.subscribe(id); setMsg(null); me.reload(); toast(t.plan.on) }}>{t.plan.tSub}</Btn>}</div>}>
        <div className="pad stack8"><p className="sub">{t.plan.sheetX}</p><Bubble text={msg.message} /></div></Sheet>}
    </div>
  )
}

export function Settings() {
  const { t, lang, setLang, look, setLook, toast, reset } = useApp()
  const { clear } = useDraft(), { clearWork } = useWork()
  const [ask, setAsk] = useState(false), s = t.settings
  const wipe = async () => { try { await api.wipe(); clear(); clearWork(true); toast(s.wiped); reset({ name: 'home' }) } catch { setAsk(false); toast(t.errT) } }
  return (
    <>
      <div className="scroll"><Top title={s.title} />
        <div className="pad form">
          <Pick<AppLang> label={s.lang} value={lang} onChange={setLang} options={[['uz', 'O‘zbekcha'], ['ru', 'Русский']]} />
          <Pick<Look> label={s.theme} value={look} onChange={setLook} options={[['auto', s.auto], ['light', s.light], ['dark', s.dark]]} />
          <div className="list flat gap-m"><button className="row danger" onClick={() => setAsk(true)}>{s.wipe}</button></div>
        </div>
      </div>
      {ask && <Sheet title={s.wipeT} onClose={() => setAsk(false)} action={<div className="stack8"><Btn kind="danger" onClick={() => void wipe()}>{s.wipeOk}</Btn><Btn kind="soft" onClick={() => setAsk(false)}>{t.cancel}</Btn></div>}><div className="pad"><p>{s.wipeX}</p></div></Sheet>}
    </>
  )
}
