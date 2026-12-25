import type { AppLang } from '../api'
import { APP_LANGS } from '../i18n'
import { Btn, Mark, Pick, Slide, useApp } from '../ui'

export function Welcome({ onStart }: { onStart(): void }) {
  const { t, lang, setLang } = useApp()
  return (
    <div className="welcome">
      <div className="wall" aria-hidden="true">
        {[['ijodiy_01', 'tabiat_01', 'akademik_01'], ['tarixiy_01', 'tech_01', 'minimal_01']].map((r, i) => <div key={i}>{[...r, ...r].map((c, n) => <Slide key={n} theme={c} />)}</div>)}
      </div>
      <div className="welcome-b">
        <Mark size={56} />
        <h1>{t.welcome.title}</h1>
        <p className="sub">{t.welcome.text}</p>
        <Pick<AppLang> label={t.welcome.lang} value={lang} onChange={setLang} options={APP_LANGS} />
        <Btn onClick={onStart}>{t.welcome.start}</Btn>
      </div>
    </div>
  )
}
