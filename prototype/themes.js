/* Six themes, one per family. Each has four slides: title, two columns, chart, summary. */
(function () {
  const ul = (a) => "<ul>" + a.map((x) => `<li>${x}</li>`).join("") + "</ul>";
  const note = (color, css) => `<small class="abs" style="color:${color};${css}">Namuna ma’lumot</small>`;
  // Eight-pointed star, the base of girih ornament
  const star = (cx, cy, r) => {
    const p = [];
    for (let i = 0; i < 16; i++) {
      const a = (Math.PI / 8) * i, q = i % 2 ? r * 0.72 : r;
      p.push((cx + q * Math.sin(a)).toFixed(1) + "," + (cy - q * Math.cos(a)).toFixed(1));
    }
    return p.join(" ");
  };
  const girih = `<svg width="100%" height="100%" aria-hidden="true"><defs><pattern id="ID" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="scale(SC)"><g fill="none" stroke="currentColor" stroke-width="2"><polygon points="${star(20, 20, 17)}"/><polygon points="${star(20, 20, 8)}"/><path d="M0 20h3M37 20h3M20 0v3M20 37v3M0 0l8 8M40 0l-8 8M0 40l8-8M40 40l-8-8"/></g></pattern></defs><rect width="100%" height="100%" fill="url(#ID)"/></svg>`;
  let gid = 0;
  const band = (pos) => `<div class="abs band" style="${pos}"><svg viewBox="0 0 1000 50" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${Array.from({ length: 21 }, (_, i) => `<g fill="none" stroke="currentColor" stroke-width="2"><polygon points="${star(i * 50, 25, 21)}"/><polygon points="${star(i * 50, 25, 9)}"/></g>`).join("")}</svg></div>`;
  const leaf = (color, vein, css) => `<svg class="abs" style="${css}" viewBox="0 0 200 200" aria-hidden="true"><path d="M8 192C-8 80 60 6 194 6c4 128-66 198-186 186Z" fill="${color}"/><path d="M8 192C60 140 110 90 160 40M50 150c4-26 2-46-6-66M50 150c26 0 46 4 66 10M88 112c4-24 2-42-4-58M88 112c24 0 42 2 58 8" fill="none" stroke="${vein}" stroke-width="3" stroke-linecap="round"/></svg>`;

  const T = [];

  T.push({
    id: "akademik_01", name: "Akademik 01", family: "Akademik", premium: false,
    about: "Serif sarlavha, ingichka chiziqlar, oq fon",
    subjects: ["Huquq", "Pedagogika", "Filologiya"], fonts: "Source Serif 4",
    slides: [
      `<div class="abs mark" style="top:7cqw">§</div>
       <div class="abs" style="left:19cqw;right:7cqw;top:7.4cqw;font-style:italic">Fuqarolik huquqi</div>
       <h4 class="abs" style="left:19cqw;right:9cqw;top:16cqw;font-size:6.8cqw">Shartnoma tuzish tartibi va uning shartlari</h4>
       <div class="abs" style="left:19cqw;right:7cqw;bottom:6cqw;border-top:1px solid #1B2A41;padding-top:2cqw;display:flex;justify-content:space-between"><span>Madina Yusupova</span><span>Toshkent</span></div>`,
      `<div class="abs mark" style="top:6.6cqw">1.2</div><div class="abs head"><h4>Shartnomaning ikki shakli</h4></div>
       <div class="abs cols"><div><b>Og‘zaki shakl</b>${ul(["Bitim darhol bajariladi", "Isbotlash qiyinroq", "Kundalik oldi-sotdi"])}</div>
       <div><b>Yozma shakl</b>${ul(["Taraflar imzolaydi", "Shartlar aniq qayd etiladi", "Notarial tasdiq mumkin"])}</div></div>`,
      `<div class="abs mark" style="top:6.6cqw">2.1</div><div class="abs head"><h4>Nizo sabablari</h4></div>
       <div class="abs" style="left:19cqw;right:7cqw;top:20.5cqw;display:grid;gap:2.7cqw">${[["Muddat buzilishi", 84], ["Sifat bo‘yicha", 61], ["To‘lov kechikishi", 47], ["Boshqa", 22]].map(([a, b], i) => `<div style="display:grid;grid-template-columns:24cqw 1fr;align-items:center"><span>${a}</span><span style="border-bottom:1px solid #C9CFDA;display:block;height:3.4cqw"><i style="display:block;height:100%;width:${b}%;background:${i ? "#1B2A41" : "#7A1F2B"}"></i></span></div>`).join("")}</div>${note("#5C6577", "left:19cqw;bottom:4cqw")}`,
      `<div class="abs mark" style="top:6.6cqw">3</div><div class="abs head"><h4>Xulosa</h4></div>
       <div class="abs" style="left:19cqw;right:9cqw;top:20.5cqw;display:grid;gap:2.6cqw;font-size:3cqw">${["Shartnoma taraflar kelishganda tuzilgan hisoblanadi", "Yozma shakl nizoda asosiy dalil bo‘ladi", "Muhim shartlar oldindan aniqlanishi kerak"].map((x, i) => `<div style="display:grid;grid-template-columns:6cqw 1fr"><i style="color:#7A1F2B">${["I", "II", "III"][i]}.</i><span>${x}</span></div>`).join("")}</div>`,
    ],
  });

  T.push({
    id: "minimal_01", name: "Minimal 01", family: "Minimal", premium: false,
    about: "Yirik shrift, ko‘p bo‘sh joy, bitta urg‘u rangi",
    subjects: ["Menejment", "Psixologiya"], fonts: "Manrope",
    slides: [
      `<h4 class="abs" style="left:6cqw;bottom:5cqw;font-size:15.5cqw;line-height:.94">Vaqtni<br>boshqarish</h4><i class="abs dot" style="width:7cqw;height:7cqw;right:6cqw;top:6cqw"></i><div class="abs lbl" style="left:6.6cqw;top:7.6cqw">Menejment</div>`,
      `<div class="abs lbl" style="left:6cqw;top:7cqw">Ustuvorlik</div>
       <div class="abs" style="left:6cqw;top:17cqw;width:40cqw"><h4 style="font-size:6.8cqw">Muhim</h4><p style="margin-top:3cqw;font-size:3cqw">Natijaga olib boradi. Oldindan rejalashtiriladi.</p></div>
       <div class="abs" style="left:54cqw;top:17cqw;width:40cqw;color:#6A6862"><h4 style="font-size:6.8cqw">Shoshilinch</h4><p style="margin-top:3cqw;font-size:3cqw">Darhol javob so‘raydi. Har doim ham muhim emas.</p></div><i class="abs dot" style="width:2.4cqw;height:2.4cqw;left:6cqw;bottom:7cqw"></i>`,
      `<div class="abs lbl" style="left:6cqw;top:7cqw">Kun taqsimoti</div><h4 class="abs" style="left:6cqw;bottom:6cqw;font-size:6.4cqw;width:42cqw">Diqqat talab qiladigan ish ertalab</h4>
       <svg class="abs" style="right:7cqw;top:7.5cqw;width:41cqw;height:41cqw" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="40" fill="none" stroke="#DEDBD3" stroke-width="13"/><circle cx="50" cy="50" r="40" fill="none" stroke="#E2491F" stroke-width="13" stroke-dasharray="95.5 300" transform="rotate(-90 50 50)"/></svg>${note("#6A6862", "right:7cqw;bottom:3cqw")}`,
      `<i class="abs dot" style="width:44cqw;height:44cqw;right:-12cqw;top:-14cqw"></i><h4 class="abs" style="left:6cqw;bottom:6cqw;font-size:9.4cqw;line-height:1;width:80cqw">Avval muhimini tugating</h4>`,
    ],
  });

  const curve = (f) => Array.from({ length: 33 }, (_, i) => `${i ? "L" : "M"}${(i * 3.125).toFixed(1)} ${(60 - f(i)).toFixed(1)}`).join("");
  T.push({
    id: "tech_01", name: "Tech 01", family: "Tech", premium: true,
    about: "To‘q fon, to‘r chiziqlar, monospace detallar",
    subjects: ["Dasturlash", "Muhandislik", "Matematika"], fonts: "IBM Plex Sans, JetBrains Mono",
    slides: [
      `<div class="abs mono" style="left:5cqw;top:5.6cqw">dasturlash / 04</div>
       <h4 class="abs" style="left:5cqw;top:20cqw;width:50cqw;font-size:7.4cqw">Ma’lumotlar tuzilmalari</h4><div class="abs mono" style="left:5cqw;bottom:5.4cqw;color:#A9B6C6">stek, navbat, daraxt</div>
       <svg class="abs" style="right:5cqw;top:7.5cqw;width:36cqw" viewBox="0 0 180 200" aria-hidden="true"><g stroke="#8496AD" stroke-width="2" fill="none"><path d="M90 30 45 95M90 30l45 65M45 95l-25 65M45 95l25 65M135 95l-20 65M135 95l25 65"/></g><g fill="#0E141B" stroke="#FFB547" stroke-width="2.5">${[[90, 30], [45, 95], [135, 95], [20, 160], [70, 160], [115, 160], [160, 160]].map(([x, y]) => `<rect x="${x - 16}" y="${y - 16}" width="32" height="32"/>`).join("")}</g><g fill="#E7ECF2" font-family="JetBrains Mono, monospace" font-size="14" text-anchor="middle">${[[90, 30, 8], [45, 95, 3], [135, 95, 10], [20, 160, 1], [70, 160, 6], [115, 160, 9], [160, 160, 14]].map(([x, y, n]) => `<text x="${x}" y="${y + 5}">${n}</text>`).join("")}</g></svg>`,
      `<div class="abs mono" style="left:5cqw;top:4.6cqw">taqqoslash</div><h4 class="abs" style="left:5cqw;top:8.4cqw">Stek va navbat</h4>
       <div class="abs box" style="left:5cqw;top:20cqw;width:43.5cqw;height:31cqw"><span class="mono">LIFO</span><h4 style="font-size:4cqw;margin:.6cqw 0 1.6cqw">Stek</h4>${ul(["Oxirgi kirgan birinchi chiqadi", "push, pop", "Funksiya chaqiruvlari"])}</div>
       <div class="abs box" style="right:5cqw;top:20cqw;width:43.5cqw;height:31cqw"><span class="mono">FIFO</span><h4 style="font-size:4cqw;margin:.6cqw 0 1.6cqw">Navbat</h4>${ul(["Birinchi kirgan birinchi chiqadi", "enqueue, dequeue", "Vazifalar navbati"])}</div>`,
      `<div class="abs mono" style="left:5cqw;top:4.6cqw">murakkablik</div><h4 class="abs" style="left:5cqw;top:8.4cqw">Qidiruv qadamlari soni</h4>
       <svg class="abs" style="left:5cqw;top:19cqw;width:66cqw;height:31cqw" viewBox="0 0 100 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0V60H100" fill="none" stroke="#8496AD" vector-effect="non-scaling-stroke"/><path d="${curve((i) => i * 1.8)}" fill="none" stroke="#8496AD" stroke-width="2" vector-effect="non-scaling-stroke"/><path d="${curve((i) => Math.log2(i + 1) * 1.8 * 1)}" fill="none" stroke="#FFB547" stroke-width="3" vector-effect="non-scaling-stroke"/></svg>
       <div class="abs mono" style="left:74cqw;top:19.6cqw;color:#A9B6C6">O(n)<br>ketma-ket</div><div class="abs mono" style="left:74cqw;top:42cqw">O(log n)<br>ikkilik</div>`,
      `<div class="abs mono" style="left:5cqw;top:4.6cqw">xulosa</div><h4 class="abs" style="left:5cqw;top:8.4cqw">Qaysi birini tanlash kerak?</h4>
       <div class="abs" style="left:5cqw;right:5cqw;top:20cqw;border:1px solid #44536A;background:#0E141B">${[["stek", "amalni ortga qaytarish"], ["navbat", "tartib bilan bajarish"], ["daraxt", "tez qidirish"]].map(([a, b], i) => `<div style="display:grid;grid-template-columns:22cqw 1fr;padding:2.5cqw 3cqw;${i ? "border-top:1px solid #44536A" : ""}"><span class="mono" style="font-size:2.8cqw">${a}</span><span style="font-size:3cqw">${b}</span></div>`).join("")}</div>`,
    ],
  });

  T.push({
    id: "tabiat_01", name: "Tabiat 01", family: "Tabiat", premium: false,
    about: "Organik shakllar, iliq va yashil ranglar",
    subjects: ["Biologiya", "Tibbiyot", "Ekologiya"], fonts: "Nunito",
    slides: [
      `${leaf("#2F6B42", "#F5F1E4", "right:-13cqw;top:-7cqw;width:58cqw")}${leaf("#C96A3D", "#F5F1E4", "right:37cqw;bottom:-9cqw;width:19cqw;transform:rotate(70deg)")}
       <h4 class="abs" style="left:6cqw;top:12cqw;font-size:9.6cqw">Fotosintez</h4><p class="abs" style="left:6cqw;top:25cqw;width:35cqw;font-weight:600;font-size:3.2cqw">Yorug‘lik energiyasi qanday oziqqa aylanadi</p>`,
      `<h4 class="abs" style="left:6cqw;top:5.6cqw">Fotosintez bosqichlari</h4>
       <div class="abs pan" style="left:6cqw;top:16.5cqw;width:42.5cqw;height:34cqw;background:#2F6B42;color:#F5F1E4"><b>Yorug‘lik bosqichi</b>${ul(["Tilakoidda kechadi", "ATF hosil bo‘ladi", "Kislorod ajraladi"])}</div>
       <div class="abs pan" style="right:6cqw;top:16.5cqw;width:42.5cqw;height:34cqw;background:#E9DFC2;border-radius:3cqw 9cqw 3cqw 9cqw"><b>Qorong‘ilik bosqichi</b>${ul(["Stromada kechadi", "CO₂ o‘zlashtiriladi", "Glyukoza sintezlanadi"])}</div>`,
      `<h4 class="abs" style="left:6cqw;top:5.6cqw;width:80cqw">Yorug‘lik va fotosintez tezligi</h4>
       <svg class="abs" style="left:0;bottom:0;width:100cqw;height:36cqw" viewBox="0 0 100 36" preserveAspectRatio="none" aria-hidden="true"><path d="M0 36C10 36 16 8 44 6S80 6 100 6V36Z" fill="#2F6B42"/><path d="M0 36C14 36 22 20 50 18S84 18 100 18V36Z" fill="#8DB36B"/></svg>
       <span class="abs" style="right:6cqw;bottom:21.5cqw;color:#F5F1E4;font-weight:800">CO₂ ko‘p</span><span class="abs" style="right:6cqw;bottom:9cqw;font-weight:800">CO₂ kam</span>${note("#23402B", "right:6cqw;bottom:2.6cqw")}`,
      `<div class="abs" style="inset:0;background:#23492F"></div>${leaf("#2F6B42", "#23492F", "left:-14cqw;bottom:-16cqw;width:56cqw;transform:rotate(-8deg)")}
       <div class="abs" style="left:36cqw;right:7cqw;top:9cqw;color:#F5F1E4"><h4 style="font-size:7cqw">Xulosa</h4><div style="margin-top:3.6cqw;display:grid;gap:2.4cqw;font-weight:600;font-size:3.1cqw">${["Fotosintez ikki bosqichda kechadi", "Kislorod suvdan ajraladi", "Glyukoza o‘simlik uchun energiya zaxirasi"].map((x) => `<div style="display:grid;grid-template-columns:5cqw 1fr;align-items:center"><svg viewBox="0 0 200 200" style="width:3cqw" aria-hidden="true"><path d="M8 192C-8 80 60 6 194 6c4 128-66 198-186 186Z" fill="#E8955F"/></svg><span>${x}</span></div>`).join("")}</div></div>`,
    ],
  });

  T.push({
    id: "tarixiy_01", name: "Tarixiy 01", family: "Tarixiy", premium: true,
    about: "Qog‘oz tusi, girih naqshi, peshtoq shakli",
    subjects: ["Tarix", "Adabiyot", "San’at"], fonts: "Forum, Lora",
    slides: [
      `${band("top:0")}${band("bottom:0")}<div class="abs arch" style="left:17cqw;right:17cqw;top:9cqw;bottom:5cqw;padding-top:12cqw"><small style="color:#8A3B1C;font-size:2.4cqw">O‘zbekiston tarixi</small><h4 style="margin-top:1.8cqw;font-size:7cqw">Amir Temur davri me’morchiligi</h4></div>`,
      `${band("top:0")}<h4 class="abs" style="left:6cqw;right:6cqw;top:7.4cqw;font-size:5.6cqw">Me’morchilik unsurlari</h4>
       <div class="abs arch" style="left:7cqw;width:41cqw;top:16.5cqw;bottom:0"><b>Peshtoq</b><p>Baland kirish qismi</p><p>Koshin va bitiklar</p><p>Binoning yuzi</p></div>
       <div class="abs arch" style="right:7cqw;width:41cqw;top:16.5cqw;bottom:0"><b>Gumbaz</b><p>Ikki qavatli qurilish</p><p>Qovurg‘ali sirt</p><p>Moviy koshin</p></div>`,
      `${band("top:0")}<h4 class="abs" style="left:6cqw;right:6cqw;top:7.4cqw;font-size:5.6cqw">Qurilish davri</h4>
       <div class="abs" style="left:7cqw;right:7cqw;top:18cqw;text-align:left;display:grid;gap:2.4cqw">${[["Oqsaroy", 0, 64], ["Ahmad Yassaviy", 36, 64], ["Bibixonim", 76, 20]].map(([a, l, w], i) => `<div style="display:grid;grid-template-columns:24cqw 1fr;align-items:center"><span>${a}</span><span style="position:relative;height:5.4cqw;border-bottom:1px solid #B79B73"><i style="position:absolute;left:${l}%;width:${w}%;top:0;bottom:0;background:${["#1F4E6B", "#A3542F", "#3F7F86"][i]};border-radius:2.7cqw 2.7cqw 0 0"></i></span></div>`).join("")}<div style="display:flex;justify-content:space-between;padding-left:24cqw"><small>1380</small><small>1405</small></div></div>${note("#6B5238", "left:7cqw;bottom:3.4cqw")}`,
      `<div class="abs" style="inset:0;background:#1F4E6B"></div><div class="abs" style="inset:0;color:#3C6A87;opacity:.75">${girih.replace(/ID/g, "g1").replace("SC", ".9")}</div>
       <div class="abs" style="left:14cqw;right:14cqw;top:8cqw;bottom:8cqw;background:#F8F0DE;border:1px solid #D9B26A;outline:1px solid #D9B26A;outline-offset:1cqw;display:flex;flex-direction:column;justify-content:center;gap:2.4cqw;padding:0 7cqw"><h4>Xulosa</h4><p style="font-size:3cqw">Temuriylar davri me’morchiligi ulkan hajm, aniq mutanosiblik va moviy koshinni birlashtirdi.</p></div>`,
    ],
  });

  T.push({
    id: "ijodiy_01", name: "Ijodiy 01", family: "Ijodiy", premium: true,
    about: "Yorqin bloklar, katta raqamlar",
    subjects: ["Marketing", "Dizayn", "Chet tili"], fonts: "Unbounded, Manrope",
    slides: [
      `<div class="abs" style="left:0;top:0;width:58cqw;bottom:0;background:#FFD337"></div><div class="abs" style="left:58cqw;right:0;top:0;height:31cqw;background:#F2573F"></div><div class="abs" style="left:58cqw;right:0;top:31cqw;bottom:0;background:#17151F"></div>
       <h4 class="abs" style="left:5cqw;top:6cqw;width:52cqw;font-size:9cqw;line-height:1.02">Brend ovozi</h4><p class="abs" style="left:5cqw;bottom:5cqw;width:44cqw;font-size:3cqw">Mijoz sizni matningizdan taniydi</p><span class="abs num" style="left:61cqw;top:5.6cqw;font-size:26cqw">01</span><p class="abs" style="left:62cqw;bottom:5cqw;color:#FFD337">Marketing</p>`,
      `<div class="abs blk" style="left:0;top:0;bottom:0;width:50cqw;background:#17151F;color:#FFFFFF"><h4 style="font-size:5.4cqw">Rasmiy</h4>${ul(["To‘liq gaplar", "Aniq atamalar", "Bank, sug‘urta"])}</div>
       <div class="abs blk" style="right:0;top:0;bottom:0;width:50cqw;background:#F2573F"><h4 style="font-size:5.4cqw">Do‘stona</h4>${ul(["Qisqa gaplar", "Jonli murojaat", "Kafe, kiyim"])}</div>`,
      `<h4 class="abs" style="left:5cqw;top:5cqw;width:32cqw;font-size:3.9cqw">Qaysi kanal ko‘proq sotadi?</h4>
       <div class="abs" style="left:40cqw;right:0;bottom:0;height:52cqw;display:grid;grid-template-columns:repeat(3,1fr);align-items:end">${[["Reels", 96, "#F2573F", "#17151F"], ["Kanal", 62, "#17151F", "#FFFFFF"], ["Banner", 34, "#FFFFFF", "#17151F"]].map(([a, h, b, c]) => `<div style="height:${h}%;background:${b};color:${c};padding:2.4cqw"><p>${a}</p></div>`).join("")}</div>${note("#17151F", "left:5cqw;bottom:4cqw;font-family:Manrope,sans-serif;font-weight:700")}`,
      `<div class="abs" style="inset:0;display:grid;grid-template-columns:repeat(3,1fr)">${[["Ohangni tanlang", "#FFD337", "#17151F"], ["Qoidani yozing", "#F2573F", "#17151F"], ["Hamma joyda saqlang", "#17151F", "#FFFFFF"]].map(([a, b, c], i) => `<div class="blk" style="background:${b};color:${c}"><span class="num" style="font-size:22cqw">${i + 1}</span><p style="font-size:3.4cqw;line-height:1.2">${a}</p></div>`).join("")}</div>`,
    ],
  });

  const names = ["Titul", "Ikki ustun", "Grafik", "Xulosa"];
  window.THEMES = T;
  window.SLIDE_NAMES = names;
  window.slideHTML = (t, i) => {
    const html = t.slides[i].replace(/g1/g, "g" + ++gid); // SVG ids must stay unique on the page
    return `<div class="slide t-${t.family.toLowerCase()}" role="img" aria-label="${t.name}: ${names[i]} slaydi"><div class="in" aria-hidden="true">${html}</div></div>`;
  };
})();
