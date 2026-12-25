/* Clickable prototype: core, home and theme gallery. All orders, limits and prices are samples. */
(function () {
  const q = new URLSearchParams(location.search);
  const S = {
    screen: q.get("screen") || "home",
    state: q.get("state") || "ready", // ready | loading | empty | error
    mode: q.get("mode") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"),
    w: q.get("w") || "390",
    family: "Hammasi", subject: "Biologiya", picked: q.get("picked"), sheet: null,
    sub: q.get("sub") || "no", order: q.get("order") || "awaiting_payment", product: q.get("product") || "slayd",
  };
  const app = document.getElementById("app");
  const P = {
    home: '<path d="M4 11.5 12 5l8 6.5V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1Z"/>',
    orders: '<path d="M7 4h10a1.5 1.5 0 0 1 1.5 1.5V20l-3-2-3.5 2-3.5-2-3 2V5.500A1.500 1.500 0 0 1 7 4Z"/><path d="M9 9h6M9 13h4"/>',
    plan: '<rect x="3.500" y="5.500" width="17" height="14" rx="3"/><path d="M3.500 10h17M8 3.500v4M16 3.500v4M9 15l2 2 4-4"/>',
    user: '<circle cx="12" cy="8.500" r="3.750"/><path d="M5 20c.6-3.700 3.400-5.500 7-5.500s6.400 1.800 7 5.500"/>',
    next: '<path d="m9.500 6 6 6-6 6"/>', back: '<path d="m14.500 6-6 6 6 6"/>', down: '<path d="m6 9.500 6 6 6-6"/>',
    close: '<path d="m7 7 10 10M17 7 7 17"/>', check: '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
    clock: '<circle cx="12" cy="12" r="8.250"/><path d="M12 7.500V12l3 2"/>',
    doc: '<path d="M7 3.500h7l4.500 4.500v12a.5.5 0 0 1-.5.5H7a1.500 1.500 0 0 1-1.500-1.500V5A1.500 1.500 0 0 1 7 3.500Z"/><path d="M13.500 3.500V8.500h5M9 13h6M9 16.500h4"/>',
    chat: '<path d="M5.500 5h13A1.500 1.500 0 0 1 20 6.500v9a1.500 1.500 0 0 1-1.500 1.500H11l-4.500 3.500V17h-1A1.500 1.500 0 0 1 4 15.500v-9A1.500 1.500 0 0 1 5.500 5Z"/>',
    off: '<path d="M4 4l16 16M8.500 15.500a5 5 0 0 1 7 0M5.500 12.200a9.500 9.500 0 0 1 4-2.300M14.500 9.900a9.500 9.500 0 0 1 4 2.300M12 19h.01"/>',
    alert: '<path d="M12 4.500 20.500 19h-17Z"/><path d="M12 10v4M12 16.500h.01"/>', trash: '<path d="M5 7h14M10 7V4.500h4V7M7 7l.8 12.500h8.400L17 7M10.500 10.500v5.500M13.500 10.500v5.500"/>',
    grip: '<path d="M9 6.500h.01M15 6.500h.01M9 12h.01M15 12h.01M9 17.500h.01M15 17.500h.01" stroke-width="2.750"/>', plus: '<path d="M12 5.500v13M5.500 12h13"/>', minus: '<path d="M5.500 12h13"/>',
    redo: '<path d="M19 12a7 7 0 1 1-2.200-5.100M19 4v4h-4"/>', load: '<path d="M12 4.500v10M7.500 10.500 12 15l4.500-4.500M5 19.500h14"/>', copy: '<rect x="8.500" y="8.500" width="11" height="11" rx="2"/><path d="M15.500 5.500v-1h-11v11h1"/>',
    slide: '<rect x="3.500" y="5" width="17" height="11.500" rx="2"/><path d="M12 16.500V20M8.500 20h7"/>',
  };
  const icon = (n) => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${P[n]}</svg>`;
  const byId = (id) => THEMES.find((t) => t.id === id);
  const sk = (w, h, more = "") => `<div class="sk" style="width:${w};height:${h};${more}"></div>`;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const haptic = () => window.Telegram?.WebApp?.HapticFeedback?.selectionChanged();

  const TABS = [["home", "Bosh sahifa", "home"], ["orders", "Buyurtmalar", "orders"], ["plan", "Obuna", "plan"], ["profile", "Profil", "user"]];
  const tabs = () => `<nav class="tabs glass" aria-label="Asosiy bo‘limlar">${TABS.map(([id, t, i]) => `<button data-go="${id}" ${S.screen === id ? 'aria-current="page"' : ""}>${icon(i)}<span>${t}</span></button>`).join("")}</nav>`;

  const errorBlock = (title, text) => `<div class="msg" role="alert">${icon("off")}<h2>${title}</h2><p class="sub">${text}</p><button class="btn sec-b" data-retry>Qayta urinish</button></div>`;

  // ── Home ────────────────────────────────────────────────────────────
  const ORDERS = [
    { no: "SL-1042", theme: "tabiat_01", topic: "Fotosintez", info: "Biologiya, 10 slayd", status: "awaiting_payment" },
    { no: "SL-1038", theme: "tarixiy_01", topic: "Amir Temur davri me’morchiligi", info: "Tarix, 15 slayd", status: "done" },
    { no: "KI-207", topic: "Kichik biznesni kreditlash amaliyoti", info: "Bank ishi, 30 bet", status: "done" },
    { no: "SL-1036", theme: "tech_01", topic: "Ma’lumotlar tuzilmalari", info: "Dasturlash, 12 slayd", status: "generating" },
    { no: "SL-1031", theme: "akademik_01", topic: "Shartnoma tuzish tartibi", info: "Huquq, 10 slayd", status: "rejected" },
    { no: "SL-1027", theme: "ijodiy_01", topic: "Brend ovozi", info: "Marketing, 8 slayd", status: "failed" },
  ];
  const STATUS = {
    awaiting_payment: ["wait", "clock", "To‘lov kutilmoqda"], queued: ["", "clock", "Navbatda"], generating: ["", "clock", "Tayyorlanmoqda"],
    done: ["", "check", "Tayyor"], failed: ["bad", "alert", "Tayyor bo‘lmadi"], rejected: ["bad", "alert", "To‘lov rad etildi"],
  };
  const orderRow = (o) => { const st = STATUS[o.status]; return `<button class="row" data-order="${o.no}"><span class="thumb ${o.theme ? "" : "doc"}">${o.theme ? slideHTML(byId(o.theme), 0) : icon("doc")}</span><span class="g"><b class="clamp">${o.topic}</b><span class="cap" style="display:block">${o.no} · ${o.info}</span><span class="st ${st[0]}">${icon(st[1])}${st[2]}</span></span></button>`; };

  function homeTop() {
    return `<header class="top glass"><div class="ttl brand"><svg width="28" height="28" viewBox="0 0 512 512" aria-hidden="true"><path transform="translate(-5 10)" d="M142 150l104 122L380 124M246 272v116" fill="none" stroke="currentColor" stroke-width="64" stroke-linecap="round" stroke-linejoin="round"/></svg>Yopdim</div><button class="round" data-go="profile" aria-label="Profilni ochish">${icon("user")}</button></header>`;
  }

  function home() {
    const products = `
      <section class="slayd">
        <div class="fan">${["tarixiy_01", "ijodiy_01", "tabiat_01"].map((id) => `<div>${slideHTML(byId(id), 0)}</div>`).join("")}</div>
        <div class="pad"><h1>Slaydni 2 daqiqada buyurtma qiling</h1>
        <p class="sub" style="margin:var(--s-2) 0 var(--s-4)">Mavzuni yozing, dizayn tanlang, rejani tasdiqlang. PPTX yoki PDF olasiz.</p>
        <button class="btn pri" data-do="startSlayd">Slayd buyurtma qilish</button></div>
      </section>
      <button class="kurs tap" data-do="startKurs"><div class="g"><h2>Kurs ishi</h2><p class="sub">25–40 bet, DOCX yoki PDF. Titul profilingizdan to‘ladi.</p></div>
        <div class="page" aria-hidden="true">O‘ZBEKISTON RESPUBLIKASI<br>OLIY TA’LIM VAZIRLIGI<strong>KURS ISHI</strong>Mavzu: Kichik biznesni kreditlash<em>Bajardi: M. Yusupova</em></div></button>
      <button class="row pad" data-sheet="bmi" aria-haspopup="dialog" style="margin-top:var(--s-2)"><span class="g"><b>BMI</b><span class="sub">Shartlari admin bilan kelishiladi</span></span>${icon("next")}</button>`;

    if (S.state === "error") return `${homeTop()}${products}<section class="sec">${errorBlock("Ma’lumot yuklanmadi", "Internetni tekshiring. Yangi buyurtma berish ishlayveradi.")}</section>`;
    if (S.state === "loading") return `${homeTop()}${products}
      <section class="sec" aria-busy="true"><div class="sec-h"><h2>Obuna</h2></div><div class="list"><div>${sk("45%", "17px")}${sk("100%", "44px", "margin-top:var(--s-3)")}</div></div></section>
      <section class="sec"><div class="sec-h"><h2>Oxirgi buyurtmalar</h2></div><div class="list">${[70, 55, 80].map((w) => `<div class="row">${sk("72px", "40px", "flex:none")}<div class="g">${sk(w + "%", "17px")}${sk("40%", "13px", "margin-top:var(--s-2)")}</div></div>`).join("")}</div></section>`;

    const empty = S.state === "empty";
    const plan = S.sub === "no" || empty
      ? `<div class="list"><button class="row" data-go="plan"><span class="g"><b>Obuna yo‘q</b><span class="sub">Hozir har buyurtma alohida to‘lanadi</span></span>${icon("next")}</button></div>`
      : `<div class="list"><button style="width:100%;display:block" data-go="plan"><span class="row" style="min-height:0"><span class="g"><b>Oylik obuna</b><span class="sub">12-yanvargacha</span></span>${icon("next")}</span>
          <span class="lim" style="margin-top:var(--s-3)">${[["Slayd", 42, 60], ["Kurs ishi", 30, 40]].map(([n, a, b]) => `<span><span class="sub">${n}</span><b>${a} bet qoldi</b><span class="bar" style="display:block"><i style="width:${(a / b) * 100}%"></i></span></span>`).join("")}</span></button></div>`;
    const orders = empty
      ? `<div class="list"><div class="inline-msg">${icon("slide")}<p class="sub">Hali buyurtma yo‘q. Birinchi buyurtmangiz shu yerda chiqadi.</p></div></div>`
      : `<div class="list">${ORDERS.slice(0, 3).map(orderRow).join("")}</div>`;
    return `${homeTop()}${products}
      <section class="sec"><div class="sec-h"><h2>Obuna</h2></div>${plan}</section>
      <section class="sec"><div class="sec-h"><h2>Oxirgi buyurtmalar</h2>${empty ? "" : `<button class="link" data-go="orders">Hammasi${icon("next")}</button>`}</div>${orders}</section>`;
  }

  // ── Theme gallery ───────────────────────────────────────────────────
  const REC = {
    Biologiya: ["tabiat_01", "minimal_01", "akademik_01"], Tarix: ["tarixiy_01", "akademik_01", "minimal_01"],
    Dasturlash: ["tech_01", "minimal_01", "ijodiy_01"], Huquq: ["akademik_01", "minimal_01", "tarixiy_01"],
    Menejment: ["minimal_01", "ijodiy_01", "akademik_01"], Marketing: ["ijodiy_01", "minimal_01", "tech_01"],
  };
  const FAMILIES = ["Hammasi", ...THEMES.map((t) => t.family)];
  const tag = (t) => `<span class="tag">${t.premium ? "Premium" : "Oddiy"}</span>`;
  const sel = (t) => (S.picked === t.id ? "sel" : "");

  function gallery() {
    const top = `<header class="top glass"><button class="round" data-go="form" aria-label="Orqaga">${icon("back")}</button><span class="ttl">Dizayn tanlash</span></header>`;
    if (S.state === "error") return top + errorBlock("Dizaynlar yuklanmadi", "Internetni tekshirib, qayta urinib ko‘ring. Kiritgan ma’lumotingiz saqlangan.");
    if (S.state === "loading") return `${top}<div aria-busy="true"><div class="pad" style="padding-top:var(--s-6)">${sk("70%", "28px")}</div><div class="rail" style="margin-top:var(--s-5)">${sk("82%", "auto", "aspect-ratio:16/9;max-width:340px")}${sk("82%", "auto", "aspect-ratio:16/9;max-width:340px")}</div><div class="grid" style="margin-top:var(--s-8)">${Array(6).fill(`<div>${sk("100%", "auto", "aspect-ratio:16/9")}${sk("60%", "17px", "margin-top:var(--s-2)")}</div>`).join("")}</div></div>`;

    const recs = (REC[S.subject] || ["minimal_01", "akademik_01", "ijodiy_01"]).map(byId);
    const list = S.state === "empty" ? [] : THEMES.filter((t) => S.family === "Hammasi" || t.family === S.family);
    const one = list.length === 1;
    return `${top}
      <section style="padding-top:var(--s-5)">
        <div class="pad" style="margin-bottom:var(--s-3)"><button class="subj" data-sheet="subject" aria-haspopup="dialog"><h1>${esc(S.subject)} uchun mos</h1>${icon("down")}</button></div>
        <div class="rail">${recs.map((t) => `<button class="rec tap ${sel(t)}" data-theme="${t.id}"><div class="frame">${slideHTML(t, 0)}</div><span class="meta"><b>${t.name}</b>${tag(t)}</span></button>`).join("")}</div>
      </section>
      <section class="sec"><div class="sec-h"><h2>Barcha dizaynlar</h2></div>
        <div class="rail chips" role="group" aria-label="Dizayn oilasi">${FAMILIES.map((f) => `<button class="chip" data-family="${f}" aria-pressed="${S.family === f}">${f}</button>`).join("")}</div>
        ${list.length ? `<div class="grid ${one ? "one" : ""}">${list.map((t) => `<button class="tap ${sel(t)}" data-theme="${t.id}"><div class="frame">${slideHTML(t, 0)}</div>${one ? `<div class="mini">${[1, 2, 3].map((i) => `<div class="frame">${slideHTML(t, i)}</div>`).join("")}</div>` : ""}<span class="meta"><b>${t.name}</b>${tag(t)}</span></button>`).join("")}</div>`
        : `<div class="msg">${icon("slide")}<h2>Bu oilada dizayn yo‘q</h2><p class="sub">Boshqa oilani tanlang yoki hammasini ko‘ring.</p><button class="btn sec-b" data-family="Hammasi">Hammasini ko‘rish</button></div>`}
      </section>`;
  }

  // ── Sheets ──────────────────────────────────────────────────────────
  function sheet() {
    if (!S.sheet) return "";
    if (S.sheet === "subject") return `<div class="scrim" data-close></div><div class="sheet glass" role="dialog" aria-modal="true" aria-label="Fanni tanlang" tabindex="-1"><div class="grab"></div><div class="sheet-h"><h2 class="g">Fanni tanlang</h2><button class="round" data-close aria-label="Yopish">${icon("close")}</button></div><div class="body opts">${Object.keys(REC).map((s) => `<button class="opt" data-subject="${s}" aria-pressed="${S.subject === s}">${s}${S.subject === s ? icon("check") : ""}</button>`).join("")}</div></div>`;
    if (Y.sheets[S.sheet]) return `<div class="scrim" data-close></div><div class="sheet glass" role="dialog" aria-modal="true" aria-label="${Y.sheets[S.sheet].title}" tabindex="-1"><div class="grab"></div><div class="sheet-h"><h2 class="g">${Y.sheets[S.sheet].title}</h2><button class="round" data-close aria-label="Yopish">${icon("close")}</button></div>${Y.sheets[S.sheet].html()}</div>`;
    const t = byId(S.sheet);
    return `<div class="scrim" data-close></div><div class="sheet glass" role="dialog" aria-modal="true" aria-label="${t.name}" tabindex="-1"><div class="grab"></div>
      <div class="sheet-h"><div class="g"><h2>${t.name}</h2><span class="sub">${t.premium ? "Premium dizayn" : "Oddiy dizayn"}</span></div><button class="round" data-close aria-label="Yopish">${icon("close")}</button></div>
      <div class="body"><div class="rail stage">${t.slides.map((_, i) => `<div class="frame">${slideHTML(t, i)}</div>`).join("")}</div>
      <div class="pick">${SLIDE_NAMES.map((n, i) => `<button data-slide="${i}" aria-pressed="${i === 0}">${slideHTML(t, i)}${n}</button>`).join("")}</div>
      <div class="facts"><p>${t.about}</p><p class="sub">Mos fanlar: ${t.subjects.join(", ")}</p></div></div>
      <div class="act"><button class="btn pri" data-pick="${t.id}">Shu dizaynni tanlash</button></div></div>`;
  }

  // ── Render and events ───────────────────────────────────────────────
  let lastFocus = null;
  function render(keep) {
    document.documentElement.dataset.mode = S.mode;
    const y = keep ? app.querySelector(".scroll")?.scrollTop : 0;
    const chips = keep ? app.querySelector(".chips")?.scrollLeft : 0;
    const a = app.contains(document.activeElement) ? document.activeElement : null;
    const attr = a && [...a.attributes].find((x) => x.name.startsWith("data-"));
    Y.sync?.();
    const view = Y.screens[S.screen]();
    const foot = view.foot || (TABS.some((t) => t[0] === S.screen) ? tabs() : "");
    const old = keep && app.querySelector(".float");
    app.innerHTML = `<div class="scroll ${keep ? "" : "enter"}">${view.html}</div>${foot}<div id="layer"></div>`;
    if (old) app.querySelector(".float")?.style.setProperty("animation", "none");
    app.querySelector(".scroll").scrollTop = y || 0;
    const c = app.querySelector(".chips");
    if (c) c.scrollLeft = chips || 0;
    const on = c?.querySelector('[aria-pressed="true"]');
    if (on && (on.offsetLeft < c.scrollLeft || on.offsetLeft + on.offsetWidth > c.scrollLeft + c.clientWidth)) c.scrollLeft = on.offsetLeft - 16;
    openLayer();
    if (keep && attr && !S.sheet) [...app.querySelectorAll(`[${attr.name}]`)].find((x) => x.getAttribute(attr.name) === attr.value)?.focus({ preventScroll: true });
  }

  function openLayer() {
    const layer = app.querySelector("#layer");
    layer.innerHTML = sheet();
    app.querySelector(".scroll").inert = !!S.sheet;
    const el = layer.querySelector(".sheet");
    if (!el) return;
    el.focus({ preventScroll: true });
    drag(el);
    const stage = el.querySelector(".stage");
    stage?.addEventListener("scroll", () => {
      const i = Math.round(stage.scrollLeft / (stage.firstElementChild.offsetWidth + 8));
      el.querySelectorAll("[data-slide]").forEach((b, n) => b.setAttribute("aria-pressed", n === i));
    }, { passive: true });
  }

  function close() { S.sheet = null; openLayer(); lastFocus && app.querySelector(lastFocus)?.focus({ preventScroll: true }); }

  function drag(el) {
    const g = el.querySelector(".grab");
    let y0 = null;
    g.onpointerdown = (e) => { y0 = e.clientY; g.setPointerCapture(e.pointerId); };
    g.onpointermove = (e) => { if (y0 !== null) el.style.transform = `translateY(${Math.max(0, e.clientY - y0)}px)`; };
    g.onpointerup = (e) => {
      const d = e.clientY - y0; y0 = null;
      if (d > 90) close(); else { el.classList.add("back"); el.style.transform = ""; }
    };
    g.onpointercancel = () => { y0 = null; el.style.transform = ""; };
  }

  function toast(text, undo) {
    app.querySelector(".toast")?.remove();
    const t = document.createElement("div");
    t.className = "toast"; t.setAttribute("role", "status"); t.textContent = text;
    if (undo) { const b = document.createElement("button"); b.textContent = "Qaytarish"; b.onclick = () => { t.remove(); undo(); }; t.append(b); }
    app.append(t); setTimeout(() => t.remove(), undo ? 5000 : 2600);
  }

  app.addEventListener("click", (e) => {
    const b = e.target.closest("[data-go],[data-theme],[data-family],[data-sheet],[data-subject],[data-close],[data-pick],[data-slide],[data-set],[data-do],[data-order],[data-retry]");
    if (!b) return;
    const d = b.dataset;
    haptic();
    if (d.go) Y.go(d.go);
    else if (d.theme) { lastFocus = `[data-theme="${d.theme}"]`; S.sheet = d.theme; openLayer(); }
    else if (d.sheet) { lastFocus = "[data-sheet]"; S.sheet = d.sheet; openLayer(); }
    else if (d.family) { S.family = d.family; if (S.state === "empty") S.state = "ready"; panel(); render(true); }
    else if (d.subject) { S.subject = d.subject; S.form.fan = d.subject; S.sheet = null; render(true); }
    else if (d.pick) { S.picked = d.pick; S.sheet = null; render(true); }
    else if (d.slide) { const s = app.querySelector(".stage"); s.scrollTo({ left: d.slide * (s.firstElementChild.offsetWidth + 8), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); }
    else if (d.set) { const [k, v] = d.set.split("="); Y.put(k, v); S.sheet = null; render(true); }
    else if (d.do) Y.actions[d.do](b);
    else if (d.order) { const o = ORDERS.find((x) => x.no === d.order); Y.openOrder(o); }
    else if (d.retry !== undefined) { S.state = "loading"; panel(); render(true); setTimeout(() => { S.state = "ready"; panel(); render(true); }, 900); }
    else close();
  });
  addEventListener("keydown", (e) => {
    if (!S.sheet) return;
    if (e.key === "Escape") close();
    if (e.key === "Tab") {
      const f = [...app.querySelectorAll(".sheet button")], i = f.indexOf(document.activeElement);
      if (e.shiftKey ? i <= 0 : i === f.length - 1) { e.preventDefault(); f[e.shiftKey ? f.length - 1 : 0].focus(); }
    }
  });

  // Review switches, outside the phone
  function panel() {
    const set = (name, title, o) => `<fieldset><legend>${title}</legend>${o.map(([v, t]) => `<label><input type="radio" name="${name}" value="${v}" ${S[name] === v ? "checked" : ""}>${t}</label>`).join("")}</fieldset>`;
    document.querySelector(".review").innerHTML = set("screen", "Ekran", [["home", "Bosh sahifa"], ["form", "Slayd formasi"], ["gallery", "Dizayn galereyasi"], ["outline", "Reja"], ["pay", "To‘lov"], ["status", "Buyurtma holati"], ["kurs", "Kurs ishi formasi"], ["orders", "Buyurtmalarim"], ["plan", "Obuna"], ["profile", "Profil"]]) + set("state", "Holat", [["ready", "Tayyor"], ["loading", "Yuklanmoqda"], ["empty", "Bo‘sh"], ["error", "Xato"]]) + (S.screen === "status" ? set("order", "Buyurtma holati", Object.entries(STATUS).map(([k, v]) => [k, v[2]])) : set("sub", "Obuna", [["yes", "Bor"], ["no", "Yo‘q"]])) + set("mode", "Rejim", [["light", "Yorug‘"], ["dark", "Qorong‘i"]]) + set("w", "Kenglik", [["360", "360 px"], ["390", "390 px"], ["430", "430 px"]]);
    document.body.style.setProperty("--w", S.w + "px");
  }
  document.querySelector(".review").addEventListener("change", (e) => { S[e.target.name] = e.target.value; S.sheet = null; S.err = {}; panel(); render(); });
  if (!q.has("bare")) document.body.classList.add("framed");
  const Y = window.Y = {
    S, app, icon, sk, esc, byId, tag, tabs, toast, render, openLayer, close, errorBlock, orderRow, ORDERS, STATUS, sheets: {}, actions: {},
    screens: { home: () => ({ html: home() }), gallery: () => ({ html: gallery(), foot: S.picked && S.state === "ready" ? Y.priceFoot("Reja tuzish", "makeOutline") : " " }) },
    go(screen) { S.screen = screen; S.sheet = null; S.err = {}; panel(); render(); },
    put(path, v) { const k = path.split("."); const last = k.pop(); const o = k.reduce((x, y) => x[y], S); o[last] = typeof o[last] === "number" ? +v : typeof o[last] === "boolean" ? v === "true" : v; },
    start() { panel(); render(); },
  };
  window.__S = S; window.__render = render; window.__open = (id) => { S.sheet = id; openLayer(); };
})();
