/** The small part of Telegram's Web App object that we use. Everything also works in a plain browser. */
interface BackButton { show(): void; hide(): void; onClick(f: () => void): void; offClick(f: () => void): void }
interface WebApp {
  initData: string; colorScheme: 'light' | 'dark'; platform: string
  ready(): void; expand(): void
  setHeaderColor?(c: string): void; setBackgroundColor?(c: string): void; disableVerticalSwipes?(): void
  onEvent(e: 'themeChanged', f: () => void): void
  openTelegramLink(url: string): void
  openLink(url: string): void
  downloadFile?(p: { url: string; file_name: string }): void
  requestWriteAccess?(done: (ok: boolean) => void): void
  isVersionAtLeast(v: string): boolean
  BackButton: BackButton
  HapticFeedback: { selectionChanged(): void; impactOccurred(s: 'light' | 'medium'): void; notificationOccurred(s: 'success' | 'error'): void }
  initDataUnsafe: { user?: { first_name: string; language_code?: string; allows_write_to_pm?: boolean } }
}
const w = (window as unknown as { Telegram?: { WebApp?: WebApp } }).Telegram?.WebApp
export const tg = w && w.platform !== 'unknown' ? w : null

/** Asks once whether the bot may write to the student. True when there is nothing to ask. */
export const askToWrite = () => new Promise<boolean>((done) => {
  if (!tg?.requestWriteAccess || !tg.isVersionAtLeast('6.9')) done(true)
  else try { tg.requestWriteAccess(done) } catch { done(false) }
})
export function download(path: string, name: string) {
  const url = new URL(path, location.origin).href
  if (tg?.downloadFile && tg.isVersionAtLeast('8.0')) tg.downloadFile({ url, file_name: name })
  else if (tg) tg.openLink(url)
  else { const a = document.createElement('a'); a.href = url; a.download = name; a.click() }
}

export const haptic = {
  tap: () => tg?.HapticFeedback.selectionChanged(),
  press: () => tg?.HapticFeedback.impactOccurred('light'),
  good: () => tg?.HapticFeedback.notificationOccurred('success'),
  bad: () => tg?.HapticFeedback.notificationOccurred('error'),
}

/** iPhones do not scale a web page by themselves, so the size of the system's body text is measured. Android does it on its own. */
export function applyText() {
  const asked = import.meta.env.DEV ? Number(new URLSearchParams(location.search).get('text')) : 0 // ?text=2 for review
  let size = asked || 1
  if (!asked && (tg ? tg.platform === 'ios' : /iPhone|iPad/.test(navigator.userAgent))) {
    const probe = document.createElement('span')
    probe.style.font = '-apple-system-body'
    document.body.append(probe)
    size = (parseFloat(getComputedStyle(probe).fontSize) || 17) / 17
    probe.remove()
  }
  size = Math.min(2, Math.max(0.9, size))
  document.documentElement.style.setProperty('--text', String(size))
  document.documentElement.toggleAttribute('data-big', size > 1.3)
}

export type Look = 'auto' | 'light' | 'dark'
export function applyLook(look: Look) {
  const system = tg?.colorScheme ?? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
  const mode = look === 'auto' ? system : look
  document.documentElement.dataset.mode = mode
  const bg = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', bg)
  tg?.setHeaderColor?.(bg)
  tg?.setBackgroundColor?.(bg)
}
