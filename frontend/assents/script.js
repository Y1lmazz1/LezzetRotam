const API = "http://localhost:8000";
const CITIES = ["İstanbul", "İzmir", "Ankara", "Antalya", "Adana"];
let currentCity = "İstanbul";
let activeModel = "baseline";

const BADGE_MAP = {
  "Lezzet": "lezzet", "Hizmet": "hizmet", "Atmosfer": "atmosfer", "Fiyat": "fiyat"
};

function spinner() {
  return `<div class="spinner"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>`;
}

function stars(n) {
  const f = Math.round(n);
  return "★".repeat(f) + "☆".repeat(5 - f);
}

function badgeClass(label) {
  for (const [k, v] of Object.entries(BADGE_MAP)) {
    if (label.includes(k)) return v;
  }
  return "";
}

function buildCityTabs() {
  document.getElementById("cityTabs").innerHTML = CITIES.map(c =>
    `<button class="city-btn ${c === currentCity ? "active" : ""}" onclick="selectCity('${c}', this)">${c}</button>`
  ).join("");
}

function selectCity(city, el) {
  currentCity = city;
  document.querySelectorAll(".city-btn").forEach(t => t.classList.remove("active"));
  el.classList.add("active");
  document.getElementById("oneriSection").classList.add("hidden");
  document.getElementById("searchInput").value = `${city}'da `;
  document.getElementById("searchInput").focus();
}

function setTag(text) {
  document.getElementById("searchInput").value = text;
  getOneri();
}

function setModel(m) {
  activeModel = m;
  document.getElementById("btnBaseline").classList.toggle("active", m === "baseline");
  document.getElementById("btnBert").classList.toggle("active", m === "bert");
}

async function loadStats() {
  try {
    const d = await fetch(`${API}/api/stats`).then(r => r.json());
    document.getElementById("metricsArea").innerHTML = `
      <div class="stat-card"><span class="stat-val">${d.toplam_restoran.toLocaleString("tr-TR")}</span><span class="stat-lbl">Restoran</span></div>
      <div class="stat-card"><span class="stat-val">${d.toplam_yorum.toLocaleString("tr-TR")}</span><span class="stat-lbl">Yorum</span></div>
      <div class="stat-card"><span class="stat-val">${d.ortalama_puan}</span><span class="stat-lbl">Ort. puan</span></div>
      <div class="stat-card"><span class="stat-val">5</span><span class="stat-lbl">Şehir</span></div>`;
  } catch {
    document.getElementById("metricsArea").innerHTML =
      `<div class="stat-card skeleton"><span class="stat-val">—</span><span class="stat-lbl">API bağlantısı yok</span></div>`;
  }
}

async function loadChart() {
  const area = document.getElementById("chartArea");
  area.innerHTML = spinner();
  try {
    const d = await fetch(`${API}/api/sehir-stats`).then(r => r.json());
    const max = Math.max(...d.puanlar);
    area.innerHTML = d.sehirler.map((s, i) => `
      <div class="bar-row">
        <div class="bar-label">${s}</div>
        <div class="bar-track">
          <div class="bar-fill" style="width:0%" data-w="${(d.puanlar[i]/max*100).toFixed(1)}">
            <span class="bar-val">${d.puanlar[i]}</span>
          </div>
        </div>
      </div>`).join("");
    setTimeout(() => {
      document.querySelectorAll(".bar-fill").forEach(el => {
        el.style.width = el.dataset.w + "%";
      });
    }, 100);
  } catch {
    area.innerHTML = `<p class="error-msg">Grafik yüklenemedi.</p>`;
  }
}

// ── OTOFİLL ──────────────────────────────────────────────────
function geminiAutoFill(restoranAdi, searchIstek) {
  const istek = searchIstek || document.getElementById("searchInput").value.trim() || "restoran önerisi";
  const sehirMatch = istek.match(/(İstanbul|İzmir|Ankara|Antalya|Adana)/i);
  const sehir = sehirMatch ? sehirMatch[1] : currentCity;

  
  document.getElementById("aciklamaRestoran").value = restoranAdi;
  document.getElementById("aciklamaIstek").value = istek;
  document.getElementById("benzerRestoran").value = restoranAdi;
  document.getElementById("benzerSehir").value = sehir;

  document.querySelector(".ai-section-head")?.scrollIntoView({ behavior: "smooth", block: "start" });

  setTimeout(() => {
    oneriAcikla();
    benzerBul();
  }, 600);
}

// ── RESTORAN PUAN GRAFİĞİ ────────────────────────────────────
function buildRestoranChart(oneriler) {
  if (!oneriler || oneriler.length === 0) return "";

  const max = Math.max(...oneriler.map(r => parseFloat(r.ortalama_puan)));
  const colors = [
    "var(--gold, #f59e0b)", "var(--silver, #94a3b8)", "var(--bronze, #b45309)",
    "var(--purple, #a78bfa)", "var(--green, #34d399)",
    "#60a5fa","#f472b6","#fb923c","#a3e635","#38bdf8"
  ];

  const bars = oneriler.slice(0, 10).map((r, i) => {
    const pct = ((parseFloat(r.ortalama_puan) / max) * 100).toFixed(1);
    const shortName = r.restoran.length > 18 ? r.restoran.slice(0, 16) + "…" : r.restoran;
    return `
      <div class="rc-bar-row">
        <div class="rc-bar-label" title="${r.restoran}">${shortName}</div>
        <div class="rc-bar-track">
          <div class="rc-bar-fill" style="width:0%;background:${colors[i % colors.length]}" data-w="${pct}">
            <span class="rc-bar-val">${r.ortalama_puan}</span>
          </div>
        </div>
        <div class="rc-bar-stars">${stars(r.ortalama_puan)}</div>
      </div>`;
  }).join("");

  return `
    <div class="restoran-chart-section">
      <div class="section-head" style="margin-bottom:16px">
        <h3 class="section-title" style="font-size:1.1rem">📊 Puan Karşılaştırması</h3>
        <div class="section-line"></div>
      </div>
      <div class="rc-bars">${bars}</div>
    </div>`;
}

// ── PODİYUM ──────────────────────────────────────────────────
function podiumCard(r, rank, searchIstek) {
  const badges = r.populer_ozellikler.map(b =>
    `<span class="badge badge-${badgeClass(b)}">${b}</span>`
  ).join("");
  const reviews = r.yorumlar.slice(0,2).map(y =>
    `<div class="rc-review"><span class="rc-review-stars">${stars(y.puan)}</span>${String(y.yorum).slice(0,100)}${y.yorum.length>100?"…":""}</div>`
  ).join("");

  const medals = {
    1: { icon:"🥇", cls:"gold",   label:"1. Sıra" },
    2: { icon:"🥈", cls:"silver", label:"2. Sıra" },
    3: { icon:"🥉", cls:"bronze", label:"3. Sıra" }
  };
  const m = medals[rank];
  const safeIstek = (searchIstek || "").replace(/'/g, "\\'").replace(/"/g, '\\"');
  const safeName  = r.restoran.replace(/'/g, "\\'").replace(/"/g, '\\"');

  return `
    <div class="podium-card podium-${m.cls} podium-rank-${rank}">
      <div class="podium-medal">${m.icon}</div>
      <div class="podium-rank-label">${m.label}</div>
      <div class="podium-name">${r.restoran}</div>
      <div class="podium-score">${stars(r.ortalama_puan)} <span>${r.ortalama_puan}</span></div>
      <div class="podium-adres">📍 ${r.adres}</div>
      <div class="rc-badges" style="justify-content:center;margin:8px 0">${badges}</div>
      <div class="podium-reviews">${reviews}</div>
      <button class="gemini-fill-btn" onclick="geminiAutoFill('${safeName}', '${safeIstek}')">
        🔍 AI ile İncele
      </button>
    </div>`;
}

// ── KOMPAKT SATIR ─────────────────────────────────────────────
function compactRow(r, idx, searchIstek) {
  const badges = r.populer_ozellikler.map(b =>
    `<span class="badge badge-${badgeClass(b)}">${b}</span>`
  ).join("");
  const safeIstek = (searchIstek || "").replace(/'/g, "\\'").replace(/"/g, '\\"');
  const safeName  = r.restoran.replace(/'/g, "\\'").replace(/"/g, '\\"');

  return `
    <div class="compact-card" style="animation-delay:${idx*0.06}s">
      <div class="compact-left">
        <div class="compact-num">${idx + 4}</div>
        <div>
          <div class="compact-name">${r.restoran}</div>
          <div class="compact-adres">📍 ${r.adres}</div>
          <div class="rc-badges" style="margin-top:5px">${badges}</div>
        </div>
      </div>
      <div class="compact-right">
        <div class="compact-puan">${stars(r.ortalama_puan)}<br><span class="compact-score">${r.ortalama_puan}</span></div>
        <button class="gemini-fill-btn compact-fill-btn" onclick="geminiAutoFill('${safeName}', '${safeIstek}')">🔍</button>
      </div>
    </div>`;
}

// ── ÖNERİ ─────────────────────────────────────────────────────
async function getOneri() {
  const istek = document.getElementById("searchInput").value.trim();
  if (!istek) return;

  const btn = document.getElementById("searchBtn");
  btn.disabled = true;

  const sec = document.getElementById("oneriSection");
  const area = document.getElementById("oneriResults");
  sec.classList.remove("hidden");
  area.innerHTML = spinner();

  try {
    const res = await fetch(`${API}/api/oneri`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ istek, max_oneri: 10 }),
    });

    if (!res.ok) {
      const err = await res.json();
      area.innerHTML = `<p class="error-msg">${err.detail}</p>`;
      return;
    }

    const d = await res.json();
    document.getElementById("oneriTitle").textContent = `${d.sehir} için öneriler`;

    if (!d.oneriler.length) {
      area.innerHTML = `<p class="empty-msg">Sonuç bulunamadı.</p>`;
      return;
    }

    const top3 = d.oneriler.slice(0, 3);
    const rest = d.oneriler.slice(3);

    const podiumOrder = [top3[1], top3[0], top3[2]].filter(Boolean);
    const podiumRanks = [2, 1, 3];
    const chartHtml = buildRestoranChart(d.oneriler);

    let html = `
      ${chartHtml}
      <div class="podium-section">
        <div class="podium-stage">
          ${podiumOrder.map((r, i) => podiumCard(r, podiumRanks[i], istek)).join("")}
        </div>
        <div class="podium-base">
          <div class="base-block base-silver"><div class="base-inner">2</div></div>
          <div class="base-block base-gold"><div class="base-inner">1</div></div>
          <div class="base-block base-bronze"><div class="base-inner">3</div></div>
        </div>
      </div>`;

    if (rest.length) {
      html += `
        <div class="other-section">
          <div class="other-header">
            <div class="other-line"></div>
            <span class="other-title">Diğer Restoranlar</span>
            <div class="other-line"></div>
          </div>
          <div class="compact-list">
            ${rest.map((r, i) => compactRow(r, i, istek)).join("")}
          </div>
        </div>`;
    }

    area.innerHTML = html;
    setTimeout(() => {
      document.querySelectorAll(".rc-bar-fill").forEach(el => {
        el.style.width = el.dataset.w + "%";
      });
    }, 150);

    sec.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch {
    area.innerHTML = `<p class="error-msg">Backend'e bağlanılamadı.</p>`;
  } finally {
    btn.disabled = false;
  }
}

async function getSentiment() {
  const yorum = document.getElementById("sentimentInput").value.trim();
  const area = document.getElementById("sentimentResult");
  if (!yorum) return;
  area.innerHTML = spinner();
  const endpoint = activeModel === "bert" ? "/api/bert-sentiment" : "/api/sentiment";
  try {
    const res = await fetch(`${API}${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ yorum }),
    });
    if (!res.ok) { area.innerHTML = `<p class="error-msg">${(await res.json()).detail}</p>`; return; }
    const d = await res.json();
    const pos = d.sonuc === "pozitif";
    area.innerHTML = `
      <div class="sentiment-result ${pos ? "pos" : "neg"}">
        ${pos ? "✨ Pozitif yorum" : "⚠️ Negatif yorum"}
        <div class="sentiment-sub">Güven: %${d.guven}</div>
        <div class="model-label">${d.model || ""}</div>
      </div>`;
  } catch {
    area.innerHTML = `<p class="error-msg">Bağlantı hatası.</p>`;
  }
}

async function getAspect() {
  const yorum = document.getElementById("aspectInput").value.trim();
  const area = document.getElementById("aspectResult");
  if (!yorum) return;
  area.innerHTML = spinner();
  try {
    const res = await fetch(`${API}/api/aspect`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ yorum }),
    });
    if (!res.ok) { area.innerHTML = `<p class="error-msg">${(await res.json()).detail}</p>`; return; }
    const d = await res.json();
    const labels = { lezzet: "🍽 Lezzet", hizmet: "👨‍🍳 Hizmet", atmosfer: "🏠 Atmosfer", fiyat: "💰 Fiyat" };
    area.innerHTML = `<div class="aspect-grid">${
      Object.entries(d.analiz).map(([k, v]) => `
        <div class="aspect-item">
          <div class="aspect-label">${labels[k] || k}</div>
          <div class="aspect-val ${v}">${v.charAt(0).toUpperCase() + v.slice(1)}</div>
        </div>`).join("")
    }</div>`;
  } catch {
    area.innerHTML = `<p class="error-msg">Bağlantı hatası.</p>`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("searchInput")?.addEventListener("keydown", e => {
    if (e.key === "Enter") getOneri();
  });
});

buildCityTabs();
loadStats();
loadChart();

// ── AI ÖZELLİKLERİ — BACKEND MODELİ ─────────────────────────
let activeTone = "pozitif";

function setTone(el) {
  document.querySelectorAll(".tone-btn").forEach(b => b.classList.remove("active"));
  el.classList.add("active");
  activeTone = el.dataset.tone;
}

// ── 1. YORUM ÜRETECİ — backend /api/yorum-uret ───────────────
async function yorumUret() {
  const restoran = document.getElementById("yorumRestoran").value.trim();
  const area = document.getElementById("yorumResult");
  if (!restoran) { area.innerHTML = `<p class="error-msg">Restoran adı girin.</p>`; return; }

  area.innerHTML = spinner();
  try {
    const res = await fetch(`${API}/api/yorum-uret`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ restoran, ton: activeTone })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Sunucu hatası");
    }

    const d = await res.json();
    const text = d.yorum || d.sonuc || d.text || JSON.stringify(d);
    area.innerHTML = `
      <div class="ai-result-box">
        <div style="font-size:11px;color:var(--purple);margin-bottom:8px;text-transform:uppercase;letter-spacing:0.08em">🤖 Model tarafından üretildi</div>
        ${text}
        <div style="margin-top:10px;display:flex;gap:8px">
          <button class="action-btn" style="padding:6px 12px;font-size:12px;margin:0" onclick="copyText(this, \`${text.replace(/`/g,'\\`')}\`)">📋 Kopyala</button>
          <button class="action-btn" style="padding:6px 12px;font-size:12px;margin:0" onclick="yorumUret()">🔄 Yenile</button>
        </div>
      </div>`;
  } catch(e) {
    area.innerHTML = `<p class="error-msg">Hata: ${e.message}</p>`;
  }
}

// ── 2. NEDEN ÖNERİLDİ — backend /api/oneri-acikla ────────────
async function oneriAcikla() {
  const restoran = document.getElementById("aciklamaRestoran").value.trim();
  const istek    = document.getElementById("aciklamaIstek").value.trim();
  const area     = document.getElementById("aciklamaResult");
  if (!restoran || !istek) { area.innerHTML = `<p class="error-msg">Her iki alanı da doldurun.</p>`; return; }

  area.innerHTML = spinner();
  try {
    const res = await fetch(`${API}/api/oneri-acikla`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ restoran, istek })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Sunucu hatası");
    }

    const d = await res.json();
    const text = d.aciklama || d.sonuc || d.text || JSON.stringify(d);
    area.innerHTML = `<div class="ai-result-box green">
      <div style="font-size:11px;color:var(--green);margin-bottom:8px;text-transform:uppercase;letter-spacing:0.08em">🤖 Model açıklaması</div>
      ${text}
    </div>`;
  } catch(e) {
    area.innerHTML = `<p class="error-msg">Hata: ${e.message}</p>`;
  }
}

// ── 3. BENZERİ BUL — backend /api/benzer ─────────────────────
async function benzerBul() {
  const restoran = document.getElementById("benzerRestoran").value.trim();
  const sehir    = document.getElementById("benzerSehir").value.trim();
  const area     = document.getElementById("benzerResult");
  if (!restoran) { area.innerHTML = `<p class="error-msg">Restoran adı girin.</p>`; return; }

  area.innerHTML = spinner();
  try {
    const res = await fetch(`${API}/api/benzer`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ restoran, sehir })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Sunucu hatası");
    }

    const d = await res.json();
    const liste = d.benzerler || d.oneriler || [];

    if (liste.length === 0) {
      area.innerHTML = `<p class="empty-msg">Benzer restoran bulunamadı.</p>`;
      return;
    }

    area.innerHTML = `<div class="similar-list">
      ${liste.map((r, i) => `
        <div class="similar-item">
          <div class="similar-name">${i+1}. ${r.restoran || r.name || r}</div>
          ${r.adres ? `<div class="similar-desc">📍 ${r.adres}</div>` : ""}
          ${r.ortalama_puan ? `<div class="similar-desc">⭐ ${r.ortalama_puan}</div>` : ""}
          ${r.neden ? `<div class="similar-desc">↳ ${r.neden}</div>` : ""}
        </div>`).join("")}
      <div style="font-size:11px;color:var(--purple);margin-top:6px">🤖 Model önerisi</div>
    </div>`;
  } catch(e) {
    area.innerHTML = `<p class="error-msg">Hata: ${e.message}</p>`;
  }
}

// ── YARDIMCI ─────────────────────────────────────────────────
function copyText(btn, text) {
  navigator.clipboard.writeText(text).then(() => {
    const orig = btn.textContent;
    btn.textContent = "✅ Kopyalandı";
    setTimeout(() => btn.textContent = orig, 1500);
  });
}