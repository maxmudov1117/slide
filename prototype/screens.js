/* Order form, outline, payment, status, coursework, orders, subscription, profile. Prices are samples. */
(function () {
  const { S, app, icon, sk, esc, byId, toast, render, errorBlock, orderRow, ORDERS, STATUS } = Y;
  const LANGS = ["O‘zbek (lotin)", "O‘zbek (kirill)", "Rus", "Ingliz"];
  const PRICE = { simple: 1000, premium: 1500, kurs: { 25: 50000, 30: 60000, 35: 70000, 40: 80000 } };
  const PLANS = [
    { id: "slayd", name: "Slayd", price: 39000, slides: 60, kurs: 0 },
    { id: "talaba", name: "Talaba", price: 89000, slides: 60, kurs: 40 },
    { id: "semestr", name: "Semestr oxiri", price: 149000, slides: 120, kurs: 80 },
  ];
  const som = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, " ") + " so‘m";

  Object.assign(S, {
    err: {}, tabFilter: "Hammasi", plan: "talaba", appLang: "O‘zbek", news: false, regen: 4, editing: null,
    form: { step: 1, fan: "Biologiya", topic: "Fotosintez", count: 10, lang: LANGS[0], format: "PPTX", extra: "3 ta jadval bo‘lsin" },
    kurs: { step: 1, fan: "Bank ishi", topic: "Kichik biznesni kreditlash amaliyoti", pages: 30, lang: LANGS[0], format: "DOCX", lead: "", kafedra: "", city: "Toshkent", glossary: false, appendix: false, extra: "" },
    profile: { name: "Yusupova Madina Akmal qizi", university: "Toshkent davlat iqtisodiyot universiteti", faculty: "Moliya va buxgalteriya", direction: "Bank ishi", course: "3", group: "BI-31" },
    current: ORDERS[0], bmi: { topic: "", direction: "Bank ishi" },
  });
  const OUTLINE = {
    slayd: ["Fotosintez", "Reja", "Fotosintez nima?", "Xloroplast tuzilishi", "Yorug‘lik bosqichi", "Qorong‘ilik bosqichi", "Tezlikka ta’sir qiluvchi omillar", "C3, C4 va CAM o‘simliklar", "Tabiat uchun ahamiyati", "Xulosa"].map((t, i) => ({ t, fixed: i < 2 || i === 9 })),
    kurs: [["Kirish", 1], ["I bob. Kreditlashning nazariy asoslari", 1], ["Bank kreditining mohiyati va turlari", 0], ["Kichik biznesning moliyaviy ehtiyojlari", 0], ["Kreditlashning huquqiy asoslari", 0], ["II bob. Kreditlash amaliyoti tahlili", 1], ["Kredit portfeli tarkibi", 0], ["Mijozning kreditga layoqatini baholash", 0], ["Kreditlash jarayonini takomillashtirish", 0], ["Xulosa va takliflar", 1], ["Foydalanilgan adabiyotlar", 1]].map(([t, f]) => ({ t, fixed: !!f })),
  };
  S.outline = structuredClone(OUTLINE[S.product]);

  // Jumping straight to a form (tabs, review panel) must also switch the product
  Y.sync = () => {
    const want = S.screen === "kurs" ? "kurs" : S.screen === "form" || S.screen === "gallery" ? "slayd" : S.product;
    if (want !== S.product) { S.product = want; S.outline = structuredClone(OUTLINE[want]); }
  };
  const isKurs = () => S.product === "kurs";
  const amount = () => (isKurs() ? PRICE.kurs[S.kurs.pages] : S.form.count * (S.picked && byId(S.picked).premium ? PRICE.premium : PRICE.simple));
  const units = () => (isKurs() ? `${S.kurs.pages} bet` : `${S.form.count} slayd`);
  const bySub = () => S.sub === "yes";

  // ── Shared pieces ───────────────────────────────────────────────────
  const top = (title, back, right = "") => `<header class="top glass">${back ? `<button class="round" ${back} aria-label="Orqaga">${icon("back")}</button>` : ""}<span class="ttl" ${back ? "" : 'style="padding-left:var(--s-4)"'}>${title}</span>${right}</header>`;
  const priceText = () => (bySub() ? `<span class="cap">Obunadan</span><b>${units()}</b>` : `<span class="cap">${units()}</span><b>${som(amount())}</b>`);
  Y.priceFoot = (label, action) => `<div class="float glass"><div class="price" aria-live="polite">${priceText()}</div><button class="btn pri" data-do="${action}">${label}</button></div>`;
  const foot = (label, action) => `<div class="float glass"><button class="btn pri" data-do="${action}">${label}</button></div>`;
  const steps = (n, all) => `<div class="steps" role="progressbar" aria-label="${n}-qadam, jami ${all}" aria-valuemin="1" aria-valuemax="${all}" aria-valuenow="${n}">${Array.from({ length: all }, (_, i) => `<i class="${i < n ? "on" : ""}"></i>`).join("")}</div>`;
  const get = (path) => path.split(".").reduce((x, y) => x[y], S);
  const field = (path, label, o = {}) => {
    const v = S.state === "empty" ? "" : get(path), id = path.replace(".", "-"), err = S.err[path] || (S.state === "error" && o.sample);
    const attrs = `id="${id}" data-f="${path}" maxlength="${o.max || 120}" ${err ? `aria-invalid="true" aria-describedby="${id}-e"` : ""} placeholder="${o.ph || ""}"`;
    return `<div class="field"><label for="${id}">${label}${o.opt ? ' <span class="cap">ixtiyoriy</span>' : ""}</label>${o.area ? `<textarea ${attrs} rows="${o.area}">${esc(v)}</textarea>` : `<input ${attrs} value="${esc(v)}" autocomplete="off">`}<div class="under">${err ? `<span class="err" id="${id}-e">${err}</span>` : `<span>${o.hint || ""}</span>`}${o.count ? `<span data-count="${path}">${v.length}/${o.max}</span>` : ""}</div></div>`;
  };
  const seg = (path, label, opts) => `<div class="field" role="group" aria-label="${label}"><span class="lab">${label}</span><div class="seg">${opts.map((o) => { const [v, t] = Array.isArray(o) ? o : [o, o]; return `<button data-set="${path}=${v}" aria-pressed="${String(get(path)) === String(v)}">${t}</button>`; }).join("")}</div></div>`;
  const choose = (path, label, sheet) => `<div class="field"><span class="lab">${label}</span><button class="select" data-sheet="${sheet}" aria-haspopup="dialog"><span>${get(path)}</span>${icon("down")}</button></div>`;
  const toggle = (path, label, sub) => `<button class="row" role="switch" aria-checked="${get(path)}" data-set="${path}=${!get(path)}"><span class="g"><b>${label}</b><span class="sub">${sub}</span></span><span class="sw" aria-hidden="true"></span></button>`;
  const formSkeleton = `<div class="pad form" aria-busy="true">${sk("60%", "28px")}${["52px", "104px", "52px", "52px"].map((h) => `<div>${sk("30%", "15px")}${sk("100%", h, "margin-top:var(--s-2);border-radius:var(--r-btn)")}</div>`).join("")}</div>`;
  const langSheet = (path) => ({ title: "Slayd tili", html: () => `<div class="body opts">${LANGS.map((l) => `<button class="opt" data-set="${path}=${l}" aria-pressed="${get(path) === l}">${l}${get(path) === l ? icon("check") : ""}</button>`).join("")}</div>` });
  Y.sheets.lang = langSheet("form.lang");
  Y.sheets.klang = { ...langSheet("kurs.lang"), title: "Kurs ishi tili" };

  // ── 2. Slide order form ─────────────────────────────────────────────
  Y.screens.form = () => {
    const f = S.form, head = top("Slayd", f.step === 1 ? 'data-go="home"' : 'data-do="formBack"', `<span class="stepno">${f.step}/3</span>`);
    if (S.state === "loading") return { html: head + formSkeleton };
    const net = S.state === "error" ? `<p class="note bad" role="alert">${icon("alert")}<span>Bir maydonni to‘g‘rilash kerak. Qolgan ma’lumot saqlangan.</span></p>` : "";
    const one = `<h1>Mavzuni yozing</h1>${net}
      ${field("form.fan", "Fan", { max: 100, ph: "Masalan, Biologiya" })}
      ${field("form.topic", "Mavzu", { max: 250, area: 3, count: 1, ph: "Masalan, Fotosintez bosqichlari", hint: "Aniq mavzu yaxshiroq reja beradi", sample: "Mavzu kamida 5 ta belgidan iborat bo‘lsin" })}`;
    const two = `<h1>Hajm va format</h1>
      <div class="field" role="group" aria-label="Slaydlar soni"><span class="lab">Slaydlar soni <span class="cap">titul bilan</span></span><div class="stepper"><button data-do="less" aria-label="Bitta kamaytirish" ${f.count <= 5 ? "disabled" : ""}>${icon("minus")}</button><output data-out>${f.count}</output><button data-do="more" aria-label="Bitta ko‘paytirish" ${f.count >= 30 ? "disabled" : ""}>${icon("plus")}</button></div>
      <input type="range" min="5" max="30" value="${f.count}" data-range aria-label="Slaydlar soni" style="--p:${((f.count - 5) / 25) * 100}%"><div class="under"><span>5</span><span>30</span></div></div>
      ${choose("form.lang", "Til", "lang")}
      ${seg("form.format", "Fayl", [["PPTX", "PPTX, tahrirlanadi"], ["PDF", "PDF"]])}
      ${field("form.extra", "Qo‘shimcha ma’lumot", { max: 1000, area: 3, count: 1, opt: 1, ph: "Masalan, 3 ta jadval bo‘lsin" })}`;
    return { html: `${head}<div class="pad form">${steps(f.step, 3)}${f.step === 1 ? one : two}</div>`, foot: Y.priceFoot(f.step === 1 ? "Davom etish" : "Dizayn tanlash", "formNext") };
  };

  function valid(prefix) {
    const o = S[prefix]; S.err = {};
    if (S.state === "empty") { o.fan = o.topic = ""; S.state = "ready"; }
    if (o.fan.trim().length < 2) S.err[prefix + ".fan"] = "Fan nomini yozing";
    if (o.topic.trim().length < 5) S.err[prefix + ".topic"] = "Mavzu kamida 5 ta belgidan iborat bo‘lsin";
    if (Object.keys(S.err).length) { render(true); app.querySelector('[aria-invalid="true"]').focus(); return false; }
    S.state = "ready";
    return true;
  }
  const setCount = (n) => { S.form.count = Math.min(30, Math.max(5, n)); };
  Object.assign(Y.actions, {
    startSlayd() { S.product = "slayd"; S.outline = structuredClone(OUTLINE.slayd); S.form.step = 1; S.form.count = 10; Y.go("form"); },
    startKurs() { S.product = "kurs"; S.outline = structuredClone(OUTLINE.kurs); S.kurs.step = 1; Y.go("kurs"); },
    formBack() { S.form.step = 1; render(); },
    formNext() { if (S.form.step === 1) { if (!valid("form")) return; S.form.step = 2; render(); } else { S.subject = S.form.fan.trim(); Y.go("gallery"); } },
    less() { setCount(S.form.count - 1); render(true); }, more() { setCount(S.form.count + 1); render(true); },
    makeOutline() {
      S.product = isKurs() ? "kurs" : "slayd"; S.state = "loading"; Y.go("outline");
      if (!isKurs()) {
        const base = structuredClone(OUTLINE.slayd), n = S.form.count, extra = ["Asosiy atamalar", "Jarayon sxemasi", "Tajriba: suv o‘tlarida kislorod ajralishi", "Taqqoslash jadvali", "Amaliy misol"];
        base[0].t = S.form.topic.trim();
        while (base.length > n) base.splice(base.length - 2, 1);
        for (let i = 0; base.length < n; i++) base.splice(base.length - 1, 0, { t: extra[i % 5] + (i > 4 ? `, ${Math.floor(i / 5) + 1}-qism` : ""), fixed: false });
        S.outline = base;
      }
      setTimeout(() => { if (S.screen === "outline" && S.state === "loading") { S.state = "ready"; render(); } }, 1200);
    },
  });

  app.addEventListener("input", (e) => {
    const t = e.target;
    if (t.dataset.f) {
      Y.put(t.dataset.f, t.value);
      if (S.state === "empty" || S.state === "error") S.state = "ready";
      const c = app.querySelector(`[data-count="${t.dataset.f}"]`); if (c) c.textContent = `${t.value.length}/${t.maxLength}`;
      if (t.getAttribute("aria-invalid")) { t.removeAttribute("aria-invalid"); delete S.err[t.dataset.f]; const u = t.parentElement.querySelector(".err"); if (u) u.textContent = ""; }
      const pv = app.querySelector("[data-titul]"); if (pv) pv.innerHTML = titul();
    }
    if (t.dataset.range !== undefined) {
      setCount(+t.value); t.style.setProperty("--p", ((S.form.count - 5) / 25) * 100 + "%");
      app.querySelector("[data-out]").textContent = S.form.count; app.querySelector(".price").innerHTML = priceText();
      app.querySelector('[data-do="less"]').disabled = S.form.count <= 5; app.querySelector('[data-do="more"]').disabled = S.form.count >= 30;
    }
    if (t.dataset.item !== undefined) S.outline[+t.dataset.item].t = t.value;
  });
  app.addEventListener("focusout", (e) => { if (e.target.dataset.item !== undefined) { const i = +e.target.dataset.item; if (!S.outline[i]?.t.trim()) S.outline[i].t = "Nomsiz band"; S.editing = null; setTimeout(() => S.screen === "outline" && S.editing === null && render(true), 0); } });
  app.addEventListener("keydown", (e) => {
    if (e.target.dataset.item !== undefined && e.key === "Enter") e.target.blur();
    if (e.target.dataset.grip !== undefined && (e.key === "ArrowUp" || e.key === "ArrowDown")) {
      e.preventDefault(); const i = +e.target.dataset.grip, j = i + (e.key === "ArrowUp" ? -1 : 1);
      if (move(i, j)) { render(true); app.querySelector(`[data-grip="${j}"]`).focus(); }
    }
  });

  // ── 4. Outline ──────────────────────────────────────────────────────
  const move = (i, j) => { const o = S.outline; if (!o[j] || o[i].fixed || o[j].fixed) return false; [o[i], o[j]] = [o[j], o[i]]; return true; };
  Y.screens.outline = () => {
    const k = isKurs(), head = top("Reja", k ? 'data-go="kurs"' : 'data-go="gallery"');
    if (S.state === "loading") return { html: `${head}<div class="pad form" aria-busy="true"><div><h1>Reja tuzilmoqda</h1><p class="sub" style="margin-top:var(--s-2)">Odatda 30 soniyadan oshmaydi.</p></div><div class="list flat">${[70, 40, 55, 65, 50, 60, 75, 45].map((w) => `<div class="oi">${sk("24px", "17px", "margin-left:var(--s-3)")}${sk(w + "%", "17px")}</div>`).join("")}</div></div>` };
    if (S.state === "error") return { html: `${head}<div class="msg" role="alert">${icon("alert")}<h2>Reja tuzilmadi</h2><p class="sub">Xizmat javob bermadi. Bu urinish kunlik limitdan yechilmadi.</p><button class="btn sec-b" data-retry>Qayta tuzish</button></div>` };
    const items = S.state === "empty" ? [] : S.outline;
    if (!items.length) return { html: `${head}<div class="msg">${icon("doc")}<h2>Rejada band yo‘q</h2><p class="sub">Rejani qayta tuzing, keyin o‘zingizga moslang.</p><button class="btn sec-b" data-retry>Qayta tuzish</button></div>` };
    let n = 0;
    const rows = items.map((x, i) => {
      const lab = k ? (x.fixed ? "" : `${i < 5 ? "1" : "2"}.${i < 5 ? i - 1 : i - 5}`) : i + 1; n++;
      const text = S.editing === i ? `<input data-item="${i}" value="${esc(x.t)}" maxlength="150" aria-label="${n}-band matni">` : `<button class="otext" data-do="edit" data-i="${i}" aria-label="${esc(x.t)}, tahrirlash">${esc(x.t)}</button>`;
      return `<div class="oi ${x.fixed ? "fix" : ""} ${k && x.fixed ? "head" : ""}" data-row="${i}">${x.fixed ? '<span class="gripless"></span>' : `<button class="grip" data-grip="${i}" aria-label="${n}-bandni surish. O‘qlar bilan ham suriladi">${icon("grip")}</button>`}<span class="no">${lab}</span>${text}${x.fixed || k ? "" : `<button class="round del" data-do="del" data-i="${i}" aria-label="${n}-bandni o‘chirish">${icon("trash")}</button>`}</div>`;
    }).join("");
    return {
      html: `${head}<div class="pad form"><div><h1 class="clamp">${esc(k ? S.kurs.topic : S.outline[0].t)}</h1><p class="sub" style="margin-top:var(--s-2)">Matnni o‘zgartirish uchun bandni bosing. Joyini almashtirish uchun chapidan suring.</p></div>
        <div class="list flat" data-list>${rows}</div>
        <div class="two">${k ? "" : `<button class="btn sec-b" data-do="add">${icon("plus")}Band qo‘shish</button>`}<button class="btn sec-b" data-do="regen" ${S.regen ? "" : "disabled"}>${icon("redo")}Qayta tuzish</button></div>
        <p class="cap">Bugun yana ${S.regen} marta qayta tuzish mumkin.</p></div>`,
      foot: Y.priceFoot("Rejani tasdiqlash", "confirm"),
    };
  };
  Object.assign(Y.actions, {
    edit(b) { S.editing = +b.dataset.i; render(true); const i = app.querySelector("[data-item]"); i.focus(); i.setSelectionRange(i.value.length, i.value.length); },
    del(b) {
      if (S.outline.length <= 5) return toast("Kamida 5 ta slayd bo‘lishi kerak");
      const i = +b.dataset.i, x = S.outline.splice(i, 1)[0]; S.form.count = S.outline.length; render(true);
      toast("Band o‘chirildi", () => { S.outline.splice(i, 0, x); S.form.count = S.outline.length; render(true); });
    },
    add() {
      if (S.outline.length >= 30) return toast("Ko‘pi bilan 30 ta slayd bo‘ladi");
      S.outline.splice(S.outline.length - 1, 0, { t: "", fixed: false }); S.form.count = S.outline.length; S.editing = S.outline.length - 2; render(true); app.querySelector("[data-item]").focus();
    },
    regen() { S.regen--; S.state = "loading"; render(); setTimeout(() => { S.state = "ready"; if (S.screen === "outline") render(); }, 1200); },
    confirm() {
      const k = isKurs();
      S.current = { no: k ? "KI-208" : "SL-1043", theme: k ? null : S.picked || "tabiat_01", topic: k ? S.kurs.topic : S.outline[0].t, info: k ? `${S.kurs.fan}, ${S.kurs.pages} bet` : `${S.form.fan}, ${S.form.count} slayd` };
      if (bySub()) { S.order = "queued"; Y.go("status"); } else Y.go("pay");
    },
  });
  // Drag to reorder: the row follows the finger, neighbours swap as it passes them
  app.addEventListener("pointerdown", (e) => {
    const g = e.target.closest("[data-grip]"); if (!g) return;
    let i = +g.dataset.grip, y = e.clientY, moved = false;
    const list = app.querySelector("[data-list]"), row = g.closest(".oi"), rows = [...list.children];
    row.classList.add("lift"); g.setPointerCapture(e.pointerId);
    const mv = (ev) => {
      const d = ev.clientY - y; row.style.transform = `translateY(${d}px)`;
      const j = i + (d > 0 ? 1 : -1), nb = rows[j];
      if (nb && Math.abs(d) > nb.offsetHeight / 2 && move(i, j)) {
        const h = nb.offsetHeight; d > 0 ? nb.after(row) : nb.before(row); rows.splice(i, 1); rows.splice(j, 0, row);
        y += d > 0 ? h : -h; i = j; moved = true; row.style.transform = `translateY(${ev.clientY - y}px)`; window.Telegram?.WebApp?.HapticFeedback?.selectionChanged();
      }
    };
    const up = () => { g.removeEventListener("pointermove", mv); row.classList.remove("lift"); row.style.transform = ""; if (moved) render(true); };
    g.addEventListener("pointermove", mv); g.addEventListener("pointerup", up, { once: true }); g.addEventListener("pointercancel", up, { once: true });
  });

  // ── 5. Payment ──────────────────────────────────────────────────────
  const message = () => {
    if (isKurs()) return `Assalomu alaykum!\nMenga kurs ishi kerak: ${S.kurs.pages} bet (${som(amount())}).\n\n🆔 Buyurtma: ${S.current.no}\n📚 Fan: ${S.kurs.fan}\n📝 Mavzu: ${S.kurs.topic}\n🌐 Til: ${S.kurs.lang}\n📄 Format: ${S.kurs.format}`;
    const t = byId(S.current.theme || S.picked || "tabiat_01");
    return `Assalomu alaykum!\nMenga ${t.premium ? "💎 Premium " : ""}taqdimot kerak: ${S.form.count} ta slayd (${som(amount())}).\n\n🆔 Buyurtma: ${S.current.no}\n📚 Fan: ${S.form.fan}\n📝 Mavzu: ${S.current.topic}\n🌐 Til: ${S.form.lang}\n🎨 Theme: ${t.name}\n📄 Format: ${S.form.format}${S.form.extra.trim() ? `\nℹ️ Qo‘shimcha ma’lumot: ${S.form.extra.trim()}` : ""}`;
  };
  Y.screens.pay = () => {
    const head = top("To‘lov", 'data-go="outline"');
    if (S.state === "loading") return { html: `${head}<div class="pad form" aria-busy="true">${sk("40%", "15px")}${sk("65%", "28px")}${sk("100%", "150px", "border-radius:var(--r-card)")}${sk("100%", "220px", "border-radius:var(--r-card)")}</div>` };
    if (S.state === "empty") return { html: `${head}<div class="msg">${icon("orders")}<h2>To‘lanadigan buyurtma yo‘q</h2><p class="sub">Bu buyurtma to‘langan yoki 48 soatlik muddati tugagan.</p><button class="btn sec-b" data-go="orders">Buyurtmalarni ko‘rish</button></div>` };
    const err = S.state === "error" ? `<p class="note bad" role="alert">${icon("alert")}<span>Admin chati ochilmadi. Xabarni nusxalab, @admin ga o‘zingiz yuboring.</span></p>` : "";
    return {
      html: `${head}<div class="pad form"><div><p class="sub">Buyurtma ${S.current.no}</p><h1>${som(amount())}</h1><p class="sub">${esc(S.current.topic)}, ${units()}</p></div>${err}
        <ol class="how"><li>Tayyor xabarni adminga yuboring</li><li>Admin yuborgan karta raqamiga pul o‘tkazing</li><li>Chekni shu chatga tashlang</li></ol>
        <section><div class="sec-h bare"><h2>Yuboriladigan xabar</h2><button class="link" data-do="copy">${icon("copy")}Nusxalash</button></div><pre class="bubble">${esc(message())}</pre></section>
        <p class="sub">Admin pul tushganini tekshirgach, ish boshlanadi. Buyurtma 48 soat saqlanadi.</p></div>`,
      foot: foot("Adminga yozish", "write"),
    };
  };
  Object.assign(Y.actions, {
    async copy() { try { await navigator.clipboard.writeText(message()); toast("Xabar nusxalandi"); } catch { toast("Nusxalanmadi. Matnni belgilab oling"); } },
    write() { S.order = "awaiting_payment"; S.state = "ready"; Y.go("status"); toast("Bu yerda Telegram’da admin chati ochiladi"); },
  });

  // ── 6. Order status ─────────────────────────────────────────────────
  Y.openOrder = (o) => { S.current = o; S.product = o.no.startsWith("KI") ? "kurs" : "slayd"; S.order = o.status; S.state = "ready"; Y.go("status"); };
  Y.screens.status = () => {
    const o = S.current, k = !o.theme, head = top(o.no, 'data-go="orders"');
    if (S.state === "loading") return { html: `${head}<div class="pad form" aria-busy="true">${sk("100%", "auto", "aspect-ratio:16/9")}${sk("55%", "28px")}${sk("90%", "17px")}${sk("100%", "200px", "border-radius:var(--r-card)")}</div>` };
    if (S.state === "error") return { html: head + errorBlock("Holat yangilanmadi", "Internetni tekshiring. Buyurtmangiz serverda saqlangan.") };
    if (S.state === "empty") return { html: `${head}<div class="msg">${icon("orders")}<h2>Buyurtma topilmadi</h2><p class="sub">U o‘chirilgan bo‘lishi mumkin.</p><button class="btn sec-b" data-go="orders">Buyurtmalarni ko‘rish</button></div>` };
    const T = {
      awaiting_payment: ["To‘lov kutilmoqda", "Admin pul tushganini tekshirgach, buyurtma navbatga tushadi. Xabarni hali yubormagan bo‘lsangiz, hozir yuboring.", ["Adminga yozish", "write"]],
      queued: ["Navbatda", "To‘lov tasdiqlandi. Ilovani yopsangiz ham bo‘ladi, fayl tayyor bo‘lsa bot yozadi.", null],
      generating: ["Tayyorlanmoqda", k ? "II bob yozilmoqda. 30 betlik ish 20 daqiqagacha vaqt oladi." : "Slaydlar matni va dizayni joylanmoqda. Odatda 3 daqiqagacha.", null],
      done: ["Tayyor", "Faylni bot chatingizga ham yubordik. U shu yerda 30 kun saqlanadi.", ["Faylni yuklab olish", "download"]],
      failed: ["Fayl tayyor bo‘lmadi", "3 marta urindik. Pulingiz yo‘qolmaydi: bepul qayta tayyorlang yoki pulni qaytarishni so‘rang.", ["Qayta tayyorlash", "again"]],
      rejected: ["To‘lov rad etildi", "Sababi: summa mos kelmadi. Farqni o‘tkazib, adminga yozing.", ["Adminga yozish", "write"]],
    }[S.order];
    const at = { awaiting_payment: 1, rejected: 1, queued: 2, generating: 3, failed: 3, done: 5 }[S.order], bad = S.order === "failed" || S.order === "rejected";
    const line = ["Buyurtma berildi", S.order === "rejected" ? "To‘lov rad etildi" : at > 1 ? "To‘lov tasdiqlandi" : "To‘lov tekshirilmoqda", at > 2 ? "Navbatdan o‘tdi" : "Navbatda", S.order === "failed" ? "Tayyorlashda xato" : at > 3 ? "Tayyorlandi" : "Tayyorlanmoqda", at > 3 ? "Yuborildi" : "Tayyor"];
    const t = k ? null : byId(o.theme), seen = { done: 4, generating: 2 }[S.order] || 1;
    const hero = k ? `<div class="paper"><div class="page big" aria-hidden="true" data-titul>${titul()}</div></div>`
      : `<div class="rail stage bleed">${t.slides.slice(0, S.order === "generating" ? 3 : seen).map((_, i) => (i < seen ? `<div class="frame ${["awaiting_payment", "queued", "rejected", "failed"].includes(S.order) ? "dim" : ""}">${slideHTML(t, i)}</div>` : `<div class="sk" style="aspect-ratio:16/9"></div>`)).join("")}</div>`;
    return {
      html: `${head}<div class="form">${hero}<div class="pad" aria-live="polite"><h1>${T[0]}</h1><p class="sub" style="margin-top:var(--s-2)">${T[1]}</p>${S.order === "generating" ? `<div class="bar" role="progressbar" aria-label="Tayyorlanish" aria-valuemin="0" aria-valuemax="100" aria-valuenow="60" style="margin-top:var(--s-4)"><i style="width:60%"></i></div><p class="cap" style="margin-top:var(--s-2)">${k ? "18 / 30 bet" : "6 / 10 slayd"}</p>` : ""}</div>
        <ol class="track pad">${line.map((x, i) => `<li class="${i < at ? "ok" : i === at ? (bad ? "bad" : "now") : ""}" ${i === at ? 'aria-current="step"' : ""}><i>${i < at ? icon("check") : i === at && bad ? icon("alert") : ""}</i>${x}</li>`).join("")}</ol>
        <div class="pad"><p class="sub">${esc(o.topic)}</p><p class="cap">${esc(o.info)}</p></div>
        <div class="pad two">${S.order === "failed" ? `<button class="btn sec-b" data-do="refund">Pulni qaytarishni so‘rash</button>` : S.order === "done" ? `<button class="btn sec-b" data-do="repeat">Yana shunday buyurtma</button>` : S.order === "queued" || S.order === "generating" ? `<button class="btn sec-b" data-go="home">Bosh sahifaga qaytish</button>` : ""}</div></div>`,
      foot: T[2] ? foot(...T[2]) : " ",
    };
  };
  Object.assign(Y.actions, {
    download() { toast("Prototipda fayl yo‘q. Ilovada yuklash boshlanadi"); }, refund() { toast("Bu yerda admin chati qaytarish so‘rovi bilan ochiladi"); },
    again() { S.order = "queued"; render(); }, repeat() { isKurs() ? Y.actions.startKurs() : Y.actions.startSlayd(); },
  });

  // ── 7. Coursework form ──────────────────────────────────────────────
  function titul() {
    const p = S.profile, k = S.kurs;
    return `O‘ZBEKISTON RESPUBLIKASI<br>OLIY TA’LIM, FAN VA INNOVATSIYALAR VAZIRLIGI<br><br>${esc(p.university.toUpperCase())}<br>${esc(p.faculty)} fakulteti<strong>KURS ISHI</strong>Fan: ${esc(k.fan)}<br>Mavzu: ${esc(k.topic)}<em>Bajardi: ${esc(p.group)} guruh talabasi<br>${esc(p.name)}<br>Ilmiy rahbar: ${esc(k.lead.trim()) || "______________"}</em><span>${esc(k.city)} – 2026</span>`;
  }
  const P_FIELDS = [["name", "F.I.Sh."], ["university", "OTM"], ["faculty", "Fakultet"], ["direction", "Yo‘nalish"], ["course", "Kurs"], ["group", "Guruh"]];
  Y.screens.kurs = () => {
    const k = S.kurs, head = top("Kurs ishi", k.step === 1 ? 'data-go="home"' : 'data-do="kursBack"', `<span class="stepno">${k.step}/3</span>`);
    if (S.state === "loading") return { html: head + formSkeleton };
    const one = `<h1>Mavzu va hajm</h1>
      ${field("kurs.fan", "Fan", { max: 100, ph: "Masalan, Bank ishi" })}
      ${field("kurs.topic", "Mavzu", { max: 250, area: 3, count: 1, ph: "Kafedra bergan mavzuni yozing", sample: "Mavzu kamida 5 ta belgidan iborat bo‘lsin" })}
      ${seg("kurs.pages", "Sahifalar soni", [25, 30, 35, 40])}
      ${choose("kurs.lang", "Til", "klang")}
      ${seg("kurs.format", "Fayl", [["DOCX", "DOCX, tahrirlanadi"], ["PDF", "PDF"]])}`;
    const noProfile = S.state === "empty";
    const two = `<h1>Titul varag‘i</h1>
      <div class="paper"><div class="page big" aria-hidden="true" data-titul>${titul()}</div></div>
      ${noProfile ? `<p class="note">${icon("user")}<span>Profil to‘ldirilmagan. Bir marta to‘ldirsangiz, keyingi ishlarda o‘zi chiqadi.</span></p><button class="btn sec-b" data-go="profile">Profilni to‘ldirish</button>`
        : `<section><div class="sec-h bare"><h2>Profildan olindi</h2><button class="link" data-go="profile">O‘zgartirish</button></div><dl class="dl">${P_FIELDS.map(([a, b]) => `<div><dt>${b}</dt><dd>${esc(S.profile[a])}</dd></div>`).join("")}</dl></section>`}
      ${field("kurs.lead", "Ilmiy rahbar", { opt: 1, ph: "F.I.Sh.", hint: "Bo‘sh qoldirsangiz, chiziq qo‘yiladi" })}
      ${field("kurs.kafedra", "Kafedra", { opt: 1, ph: "Masalan, Bank ishi va investitsiyalar" })}
      ${field("kurs.city", "Shahar")}`;
    const three = `<h1>Qo‘shimcha talablar</h1>
      <div class="list flat">${toggle("kurs.glossary", "Glossariy", "Asosiy atamalar izohi")}${toggle("kurs.appendix", "Ilovalar", "Qo‘shimcha jadval va hujjatlar")}</div>
      ${field("kurs.extra", "Kafedra talablari", { max: 1000, area: 4, count: 1, opt: 1, ph: "Masalan, 2-bobda bitta bank misolida tahlil bo‘lsin" })}
      <p class="note">${icon("doc")}<span>Bu qoralama va yordamchi material. Manba topilmagan joyga “[manba kerak]” belgisi qo‘yiladi, uni o‘zingiz to‘ldirasiz.</span></p>`;
    return { html: `${head}<div class="pad form">${steps(k.step, 3)}${[one, two, three][k.step - 1]}</div>`, foot: Y.priceFoot(k.step === 3 ? "Reja tuzish" : "Davom etish", "kursNext") };
  };
  Object.assign(Y.actions, {
    kursBack() { S.kurs.step--; render(); },
    kursNext() { S.product = "kurs"; if (S.kurs.step === 1 && !valid("kurs")) return; if (S.kurs.step < 3) { S.kurs.step++; render(); } else { S.outline = structuredClone(OUTLINE.kurs); Y.actions.makeOutline(); } },
  });

  // ── 8. My orders ────────────────────────────────────────────────────
  Y.screens.orders = () => {
    const head = top("Buyurtmalarim");
    if (S.state === "loading") return { html: `${head}<div class="form" aria-busy="true"><div class="list">${[70, 55, 80, 60, 45].map((w) => `<div class="row">${sk("72px", "40px", "flex:none")}<div class="g">${sk(w + "%", "17px")}${sk("40%", "13px", "margin-top:var(--s-2)")}</div></div>`).join("")}</div></div>` };
    if (S.state === "error") return { html: head + errorBlock("Buyurtmalar yuklanmadi", "Internetni tekshirib, qayta urinib ko‘ring.") };
    if (S.state === "empty") return { html: `${head}<div class="msg">${icon("orders")}<h2>Hali buyurtma yo‘q</h2><p class="sub">Slaydni taxminan 2 daqiqada buyurtma qilasiz.</p><button class="btn pri" data-do="startSlayd">Slayd buyurtma qilish</button></div>` };
    const F = { Hammasi: () => true, Jarayonda: (o) => ["awaiting_payment", "queued", "generating"].includes(o.status), Tayyor: (o) => o.status === "done", Muammoli: (o) => ["failed", "rejected"].includes(o.status) };
    const list = ORDERS.filter(F[S.tabFilter]);
    return { html: `${head}<div class="form"><div class="rail chips" role="group" aria-label="Holat bo‘yicha">${Object.keys(F).map((f) => `<button class="chip" data-set="tabFilter=${f}" aria-pressed="${S.tabFilter === f}">${f}</button>`).join("")}</div>
      ${S.tabFilter === "Hammasi" ? `<section><div class="sec-h"><h2>Qoralama</h2></div><div class="list"><button class="row" data-do="startKurs"><span class="thumb doc">${icon("doc")}</span><span class="g"><b class="clamp">Kichik biznesni kreditlash amaliyoti</b><span class="cap" style="display:block">Kurs ishi, davom ettirish mumkin</span></span>${icon("next")}</button></div></section><section><div class="sec-h"><h2>Buyurtmalar</h2></div><div class="list">${list.map(orderRow).join("")}</div></section>` : `<div class="list">${list.map(orderRow).join("")}</div>`}</div>` };
  };

  // ── 9. Subscription ─────────────────────────────────────────────────
  Y.screens.plan = () => {
    const head = top("Obuna");
    if (S.state === "loading") return { html: `${head}<div class="pad form" aria-busy="true">${sk("70%", "28px")}${sk("100%", "96px", "border-radius:var(--r-card)")}${sk("100%", "280px", "border-radius:var(--r-card)")}</div>` };
    if (S.state === "error") return { html: head + errorBlock("Tariflar yuklanmadi", "Internetni tekshirib, qayta urinib ko‘ring.") };
    if (S.state === "empty") return { html: `${head}<div class="msg">${icon("plan")}<h2>Hozir sotuvda tarif yo‘q</h2><p class="sub">Har buyurtmani alohida to‘lasangiz bo‘ladi.</p><button class="btn sec-b" data-go="home">Bosh sahifaga qaytish</button></div>` };
    const has = bySub(), p = PLANS.find((x) => x.id === S.plan);
    const limit = (n, a, b) => `<div><div class="lrow"><span>${n}</span><b>${a} bet qoldi</b></div><div class="bar" role="progressbar" aria-label="${n}" aria-valuemin="0" aria-valuemax="${b}" aria-valuenow="${a}"><i style="width:${(a / b) * 100}%"></i></div><p class="cap" style="margin-top:var(--s-1)">Jami ${b} bet</p></div>`;
    return { html: `${head}<div class="pad form">
      ${has ? `<div><h1>12-yanvargacha faol</h1><p class="sub" style="margin-top:var(--s-1)">“Talaba” tarifi, 19 kun qoldi</p></div><div class="stack">${limit("Slayd", 42, 60)}${limit("Kurs ishi", 30, 40)}</div>` : `<div><h1>30 kunlik obuna</h1><p class="sub" style="margin-top:var(--s-2)">Bir oyda bir nechta ish topshirsangiz, alohida to‘lashdan arzon.</p></div>`}
      <section>${has ? '<div class="sec-h bare"><h2>Uzaytirish</h2></div>' : ""}<div class="list flat" role="radiogroup" aria-label="Tarif">${PLANS.map((x) => `<button class="row plan" role="radio" aria-checked="${x.id === S.plan}" data-set="plan=${x.id}"><span class="radio" aria-hidden="true"></span><span class="g"><b>${x.name}</b><span class="sub">${x.slides} slayd${x.kurs ? `, ${x.kurs} bet kurs ishi` : ""}</span></span><b class="nw">${som(x.price)}</b></button>`).join("")}</div></section>
      <button class="btn pri" data-sheet="plansend" aria-haspopup="dialog">${has ? "Uzaytirishni so‘rash" : `“${p.name}” tarifini so‘rash`}</button>
      <ul class="facts2"><li>Karta avtomatik yechilmaydi.</li><li>Uzaytirsangiz, 30 kun eski muddat oxiriga qo‘shiladi.</li><li>Fayl tayyor bo‘lmasa, limit qaytadi.</li></ul></div>` };
  };
  const planMsg = () => `Assalomu alaykum!\nMenga ⭐ Oylik obuna kerak: ${PLANS.find((x) => x.id === S.plan).name} (${som(PLANS.find((x) => x.id === S.plan).price)}).\n\n🆔 So‘rov: OB-218`;
  Y.sheets.plansend = { title: "Obuna so‘rovi", html: () => `<div class="body pad"><p class="sub" style="margin-bottom:var(--s-3)">Shu xabar admin chatida tayyor turadi. Admin to‘lovni tasdiqlagach obuna yoqiladi.</p><pre class="bubble">${esc(planMsg())}</pre></div><div class="act"><button class="btn pri" data-do="sent">Adminga yozish</button></div>` };
  Y.sheets.bmi = { title: "BMI bo‘yicha so‘rov", html: () => `<div class="body pad form"><p class="sub">Mavzuni yozing. Muddat va narxni admin siz bilan chatda kelishadi.</p>${field("bmi.topic", "Mavzu", { max: 250, area: 2, ph: "Masalan, Tijorat banklarida risklarni boshqarish" })}${field("bmi.direction", "Yo‘nalish")}</div><div class="act"><button class="btn pri" data-do="sent">Adminga yozish</button></div>` };
  Y.actions.sent = () => { Y.close(); toast("Bu yerda Telegram’da admin chati ochiladi"); };

  // ── 10. Profile ─────────────────────────────────────────────────────
  Y.screens.profile = () => {
    const head = top("Profil");
    if (S.state === "loading") return { html: head + formSkeleton };
    if (S.state === "error") return { html: head + errorBlock("Profil yuklanmadi", "Internetni tekshirib, qayta urinib ko‘ring.") };
    return { html: `${head}<div class="pad form"><div><h1>${S.state === "empty" ? "Profilni to‘ldiring" : "Titul uchun ma’lumot"}</h1><p class="sub" style="margin-top:var(--s-2)">Bir marta yozasiz, har ishning titul varag‘iga o‘zi tushadi.</p></div>
      ${field("profile.name", "F.I.Sh.", { ph: "Familiya Ism Sharif" })}${field("profile.university", "OTM", { ph: "To‘liq nomi" })}${field("profile.faculty", "Fakultet")}${field("profile.direction", "Yo‘nalish")}
      <div class="pair">${field("profile.course", "Kurs", { max: 1 })}${field("profile.group", "Guruh", { max: 20 })}</div>
      <button class="btn pri" data-do="save">Profilni saqlash</button>
      <section><div class="sec-h bare"><h2>Ilova</h2></div>${seg("appLang", "Ilova tili", ["O‘zbek", "Ўзбек", "Русский"])}<div class="list flat" style="margin-top:var(--s-4)">${toggle("news", "Yangilik va chegirmalar", "Bot orqali, istalgan payt o‘chirasiz")}<button class="row" data-sheet="wipe" aria-haspopup="dialog"><span class="g danger">Ma’lumotlarimni o‘chirish</span></button></div></section></div>` };
  };
  Y.sheets.wipe = { title: "Hammasi o‘chirilsinmi?", html: () => `<div class="body pad"><p>Profil, buyurtmalar va fayllar butunlay o‘chadi. Qolgan obuna limiti ham yo‘qoladi. Buni qaytarib bo‘lmaydi.</p></div><div class="act two col"><button class="btn danger-b" data-do="wiped">Ma’lumotlarni o‘chirish</button><button class="btn sec-b" data-close>Bekor qilish</button></div>` };
  Object.assign(Y.actions, { save() { S.state = "ready"; render(true); toast("Profil saqlandi"); }, wiped() { Y.close(); toast("Prototipda hech narsa o‘chirilmadi"); } });
})();
