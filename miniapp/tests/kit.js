/* Shared helpers: drive the real app inside a frame, the way a finger would. */
export const wait = (ms) => new Promise((r) => setTimeout(r, ms))
export class Phone {
  constructor(w = 390) { this.f = document.createElement('iframe'); this.f.style.cssText = `width:${w}px;height:844px;border:0;flex:none`; document.body.append(this.f) }
  get w() { return this.f.contentWindow } get d() { return this.f.contentDocument }
  async open(q = '', keep = false, store = {}) {
    if (!keep) for (const k of Object.keys(localStorage)) if (k.startsWith('yopdim')) localStorage.removeItem(k)
    for (const [k, v] of Object.entries(store)) localStorage.setItem(k, JSON.stringify(v))
    await new Promise((r) => { this.f.onload = r; if (this.fake) window.yopdimFake = this.fake; this.f.src = `/?${q}${this.extra ?? ''}&r=${Math.random()}${this.fake ? '&fake=1' : ''}` }); const st = this.d.createElement('style'); st.textContent = '*,*::before,*::after{animation:none!important;transition:none!important}'; this.d.head.append(st) // a hidden tab freezes animations half way
    await this.until(() => this.d.querySelector('.app h1, .app .sk, .app .msg, .app .card'))
  }
  async until(f, ms = 9000) { const t = Date.now(); for (;;) { const v = f(); if (v) return v; if (Date.now() - t > ms) throw Error('kutish tugadi: ' + f); await wait(40) } }
  btn(t) { return [...this.d.querySelectorAll('button')].filter((b) => !b.closest('[inert]')).find((b) => (b.textContent + ' ' + (b.ariaLabel ?? '')).replace(/\u00a0/g, ' ').includes(t)) }
  async tap(t) { const b = await this.until(() => this.btn(t)); b.click(); await wait(60) }
  type(label, v) { const l = [...this.d.querySelectorAll('label')].find((x) => x.textContent.startsWith(label)), i = this.d.getElementById(l.htmlFor); this.set(i, v) }
  set(i, v) { Object.getOwnPropertyDescriptor(Object.getPrototypeOf(i), 'value').set.call(i, v); i.dispatchEvent(new this.w.Event('input', { bubbles: true })) }
  has(t) { return this.d.querySelector('.app').textContent.replace(/\u00a0/g, ' ').includes(t) }
  see(t, ms) { return this.until(() => this.has(t), ms) }
}
