/** Uzbek Latin to Cyrillic, for our own interface texts only (the bot has the same table in backend/apps/bots/cyrl.py). */
const KEEP = /[\uE000-\uE0FF]|https?:\/\/\S+|@\w+|\b(?:Yopdim|PowerPoint|PPTX|PDF|Word|DOCX|SL-\d+|Telegram|Tech)\b/g
const PAIRS: [string, string][] = [['O‘', 'Ў'], ['o‘', 'ў'], ['G‘', 'Ғ'], ['g‘', 'ғ'], ['SH', 'Ш'], ['Sh', 'Ш'], ['sh', 'ш'], ['CH', 'Ч'], ['Ch', 'Ч'], ['ch', 'ч'],
  ['YO', 'Ё'], ['Yo', 'Ё'], ['yo', 'ё'], ['YU', 'Ю'], ['Yu', 'Ю'], ['yu', 'ю'], ['YA', 'Я'], ['Ya', 'Я'], ['ya', 'я'], ['YE', 'Е'], ['Ye', 'Е'], ['ye', 'е']]
const FROM = 'ABDEFGHIJKLMNOPQRSTUVXYZabdefghijklmnopqrstuvxyz’', TO = 'АБДЕФГҲИЖКЛМНОПҚРСТУВХЙЗабдефгҳижклмнопқрстувхйзъ'
const word = (s: string) => {
  let t = s.replace(/(^|[^A-Za-z‘’])E/g, '$1Э').replace(/(^|[^A-Za-z‘’])e/g, '$1э').replace(/([aeiou])e/g, '$1э').replace(/Yo‘/g, 'Йў').replace(/yo‘/g, 'йў')
  for (const [a, b] of PAIRS) t = t.replaceAll(a, b)
  return [...t].map((c) => { const i = FROM.indexOf(c); return i < 0 ? c : TO[i] }).join('')
}
export function toCyrillic(text: string): string {
  let out = '', at = 0
  for (const m of text.matchAll(KEEP)) { out += word(text.slice(at, m.index)) + m[0]; at = m.index + m[0].length }
  return out + word(text.slice(at))
}

type Fn = (...a: (string | number)[]) => string
/** Converts a whole dictionary. What a function receives, such as a topic, is left exactly as the student wrote it. */
export function cyrillicDict<V>(v: V): V {
  if (typeof v === 'string') return toCyrillic(v) as V
  if (typeof v === 'function') {
    return ((...a: (string | number)[]) => {
      const hide = a.map((x, i) => (typeof x === 'string' ? String.fromCharCode(0xE000 + i) : x))
      return toCyrillic((v as unknown as Fn)(...hide)).replace(/[\uE000-\uE0FF]/g, (c) => String(a[c.charCodeAt(0) - 0xE000]))
    }) as V
  }
  if (Array.isArray(v)) return v.map(cyrillicDict) as V
  return Object.fromEntries(Object.entries(v as object).map(([k, x]) => [k, cyrillicDict(x)])) as V
}
