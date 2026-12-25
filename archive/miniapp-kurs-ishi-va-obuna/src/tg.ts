/** The small part of Telegram's Web App object that we use. Everything also works in a plain browser. */
interface BackButton { show(): void; hide(): void; onClick(f: () => void): void; offClick(f: () => void): void }
interface WebApp {
  initData: string; colorScheme: 'light' | 'dark'; platform: string
  ready(): void; expand(): void
  setHeaderColor?(c: string): void; setBackgroundColor?(c: string): void; disableVerticalSwipes?(): void
  onEvent(e: 'themeChanged', f: () => void): void
  openTelegramLink(url: string): void
  BackButton: BackButton
  HapticFeedback: { selectionChanged(): void; impactOccurred(s: 'light' | 'medium'): void; notificationOccurred(s: 'success' | 'error'): void }
  initDataUnsafe: { user?: { first_name: string; language_code?: string } }
}
const w = (window as unknown as { Telegram?: { WebApp?: WebApp } }).Telegram?.WebApp
export const tg = w && w.platform !== 'unknown' ? w : null

export const haptic = {
  tap: () => tg?.HapticFeedback.selectionChanged(),
  press: () => tg?.HapticFeedback.impactOccurred('light'),
  good: () => tg?.HapticFeedback.notificationOccurred('success'),
  bad: () => tg?.HapticFeedback.notificationOccurred('error'),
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
