// Clean Slate · Letter Forge — frontend logic
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];

let DATA = { officials: [], types: [], models: [], default_model: "", states: [], mail: {} };
const selected = new Set();
let stateFilter = "all";

// ---------- boot ----------
init();
async function init() {
  try {
    DATA = await (await fetch("/api/data")).json();
    setStatus(DATA.models.length ? "ok" : "bad",
      DATA.models.length ? `Ollama up · ${DATA.models.length} models` : "Ollama not reachable");
  } catch {
    setStatus("bad", "server error");
  }
  renderModels();
  renderTypes();
  renderStateFilter();
  renderImportStates();
  renderMailSettings();
  renderRecipients();
  wire();
}

function setStatus(cls, text) {
  const d = $("#dot"); d.className = "dot " + cls;
  $("#statusText").textContent = text + (DATA.mail_configured ? " · email ready" : "");
}

function renderModels() {
  const sel = $("#model");
  sel.innerHTML = "";
  const models = DATA.models.length ? DATA.models : [DATA.default_model];
  for (const m of models) {
    const o = document.createElement("option");
    o.value = m; o.textContent = m;
    if (m === DATA.default_model) o.selected = true;
    sel.appendChild(o);
  }
}

function renderTypes() {
  const sel = $("#f_type");
  sel.innerHTML = "";
  for (const t of DATA.types) {
    const o = document.createElement("option");
    o.value = t; o.textContent = t.replace(/_/g, " ");
    sel.appendChild(o);
  }
}

let filterText = "";

function stateScope(o) {
  const raw = (o.state || o.scope || "").trim();
  if (raw) return raw.toUpperCase();
  const hay = `${o.title || ""} ${o.notes || ""}`;
  const m = hay.match(/\b(Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming)\b/i);
  if (m) return m[1].toUpperCase();
  if (/United States|U\.S\.|Federal|White House|President|Vice President|National/i.test(hay + " " + (o.name || ""))) return "NATIONAL";
  return "OTHER";
}

function renderStateFilter() {
  const sel = $("#stateFilter");
  if (!sel) return;
  const allStates = (DATA.states || []).map(s => s.name.toUpperCase());
  const scopes = [...new Set([...allStates, ...DATA.officials.map(stateScope)])].sort();
  sel.innerHTML = `<option value="all">All states + national</option>` +
    scopes.map(s => `<option value="${escAttr(s)}">${esc(s.replace(/_/g, " "))}</option>`).join("");
}

function renderImportStates() {
  const sel = $("#importState");
  if (!sel) return;
  sel.innerHTML = (DATA.states || []).map(s => `<option value="${escAttr(s.abbr)}">${esc(s.name)}</option>`).join("");
}

function renderMailSettings() {
  const m = DATA.mail || {};
  if ($("#mail_host")) $("#mail_host").value = m.host || "";
  if ($("#mail_port")) $("#mail_port").value = m.port || "587";
  if ($("#mail_user")) $("#mail_user").value = m.user || "";
  if ($("#mail_from")) $("#mail_from").value = m.from || "";
  if ($("#mail_reply")) $("#mail_reply").value = m.reply_to || "";
  if ($("#mail_ssl")) $("#mail_ssl").checked = !!m.ssl;
}

function visibleIndices() {
  const q = filterText.toLowerCase();
  const out = [];
  DATA.officials.forEach((o, i) => {
    if (stateFilter !== "all" && stateScope(o) !== stateFilter) return;
    const hay = (o.name + " " + o.title + " " + o.type + " " + (o.notes || "") + " " + (o.email || "") + " " + (o.contact_url || "")).toLowerCase();
    if (!q || hay.includes(q)) out.push(i);
  });
  return out;
}

function renderRecipients() {
  const wrap = $("#recipients");
  wrap.innerHTML = "";
  const vis = new Set(visibleIndices());
  DATA.officials.forEach((o, i) => {
    if (!vis.has(i)) return;
    const el = document.createElement("div");
    const hasPlaceholder = recipientHasPlaceholder(o);
    el.className = "chip" + (selected.has(i) ? " on" : "") + (hasPlaceholder ? " warn" : "");
    el.innerHTML = `
      <div class="tick">${selected.has(i) ? "✓" : ""}</div>
      <div class="chip-body">
        <div class="chip-name">${esc(o.name)}</div>
        <div class="chip-type">${esc((o.type || "default").replace(/_/g, " "))} · ${esc(o.title || "")}${o.email ? " · email" : ""}${o.contact_url ? " · contact" : ""}${hasPlaceholder ? " · needs edit" : ""}</div>
      </div>`;
    el.onclick = () => {
      selected.has(i) ? selected.delete(i) : selected.add(i);
      renderRecipients(); updateGenLabel();
    };
    wrap.appendChild(el);
  });
  updateGenLabel();
}

function updateGenLabel() {
  const n = selected.size;
  $("#genBtn .lbl").textContent = n ? `Forge ${n} letter${n > 1 ? "s" : ""}` : "Forge selected letters";
  $("#genBtn").disabled = n === 0;
  const vis = visibleIndices().length;
  $("#count").textContent = `· ${DATA.officials.length} total, ${vis} shown, ${n} picked`;
}

const GROUP = {
  state_house: o => /House of Representatives|State House|Assembly|House, District/i.test(o.title) && !/U\.S\.|United States/i.test(o.title),
  state_senate: o => /State Senate|Senate, District|Senate District/i.test(o.title) && !/U\.S\.|United States/i.test(o.title),
  federal:  o => ["us_congress","president","vice_president","federal_agency"].includes(o.type) || /United States|U\.S\.|Federal|White House/i.test(o.title),
  justice: o => ["judiciary_committee", "corrections_agency"].includes(o.type),
  news: o => o.type === "news_outlet",
  adv: o => ["reform_org","faith_leader","business_leader","law_enforcement"].includes(o.type),
};

function wire() {
  $("#temp").oninput = e => $("#tempVal").textContent = (+e.target.value).toFixed(2);
  $("#selAll").onclick = () => { visibleIndices().forEach(i => selected.add(i)); renderRecipients(); };
  $("#selNone").onclick = () => { selected.clear(); renderRecipients(); };
  $("#search").oninput = e => { filterText = e.target.value.trim(); renderRecipients(); };
  $("#stateFilter").onchange = e => { stateFilter = e.target.value; renderRecipients(); };
  $("#importBtn").onclick = importSelectedState;
  $("#mailSave").onclick = saveMailSettings;
  $$(".groups button").forEach(b => b.onclick = () => {
    const pred = GROUP[b.dataset.group];
    DATA.officials.forEach((o, i) => { if (pred(o)) selected.add(i); });
    renderRecipients();
  });
  $("#genBtn").onclick = forgeSelected;
  $("#addBtn").onclick = addRecipient;
}

// ---------- generation ----------
const usedHooks = []; // anti-repetition across the session

async function forgeSelected() {
  const ids = [...selected].filter(i => {
    if (recipientHasPlaceholder(DATA.officials[i])) {
      toast("Edit placeholder recipients before forging");
      return false;
    }
    return true;
  });
  if (!ids.length) return;
  $("#empty")?.remove();
  $("#genBtn").disabled = true;
  for (const i of ids) {
    await forgeOne(DATA.officials[i]);
  }
  $("#genBtn").disabled = false;
}

async function forgeOne(official, existingCard) {
  const card = existingCard || makeCard(official);
  const state = $(".state", card);
  const ta = $(".letter", card);
  state.hidden = false; state.className = "state";
  state.innerHTML = `<span class="spinner"></span> forging on ${escAttr($("#model").value)}…`;
  $$(".card-actions button", card).forEach(b => b.disabled = true);

  try {
    const res = await fetch("/api/generate", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        official,
        model: $("#model").value,
        temperature: +$("#temp").value,
        avoid: usedHooks.slice(-12),
      }),
    });
    const j = await res.json();
    if (!res.ok) throw new Error(j.error || "generation failed");
    ta.value = j.letter;
    autosize(ta);
    if (j.hook) usedHooks.push(j.hook);
    if (j.style_warnings && j.style_warnings.length) {
      state.className = "state err";
      state.textContent = "Style check: " + j.style_warnings.join("; ");
    } else {
      state.hidden = true;
    }
  } catch (e) {
    state.className = "state err";
    state.textContent = "⚠ " + friendlyFetchError(e);
  } finally {
    $$(".card-actions button", card).forEach(b => b.disabled = false);
  }
}

function makeCard(official) {
  const tpl = $("#cardTpl").content.cloneNode(true);
  const card = tpl.querySelector(".card");
  $(".badge", card).textContent = (official.type || "default").replace(/_/g, " ");
  $(".cname", card).textContent = official.name;
  $(".ctitle", card).textContent = [official.title, official.email, official.contact_url].filter(Boolean).join(" · ");
  $(".act-regen", card).onclick = () => forgeOne(official, card);
  $(".act-copy", card).onclick = () => {
    navigator.clipboard.writeText($(".letter", card).value);
    toast("Copied to clipboard");
  };
  const emailBtn = $(".act-email", card);
  emailBtn.disabled = !official.email || !DATA.mail_configured;
  emailBtn.title = !official.email ? "This recipient has no email address" :
    !DATA.mail_configured ? "Add SMTP settings to local .env to enable sending" : "Send this letter by email";
  emailBtn.onclick = async () => {
    if (!confirm(`Send this letter to ${official.email}? Review it first. This cannot be undone.`)) return;
    emailBtn.disabled = true;
    emailBtn.textContent = "sending...";
    const r = await fetch("/api/email", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        official,
        to: official.email,
        subject: `Clean Slate letter for ${official.name}`,
        content: $(".letter", card).value,
      }),
    });
    const j = await r.json();
    toast(r.ok ? `Sent to ${j.to}` : "Email failed: " + (j.error || ""));
    emailBtn.disabled = !official.email || !DATA.mail_configured;
    emailBtn.textContent = "send";
  };
  $(".act-save", card).onclick = async () => {
    const r = await fetch("/api/save", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id: official.id || slug(official.name), content: $(".letter", card).value }),
    });
    const j = await r.json();
    toast(r.ok ? "Saved → output folder" : "Save failed: " + (j.error || ""));
  };
  $(".letter", card).addEventListener("input", e => autosize(e.target));
  $("#output").prepend(card);
  return card;
}

async function importSelectedState() {
  const btn = $("#importBtn");
  const state = $("#importState").value;
  if (!state) return;
  btn.disabled = true;
  btn.textContent = "importing...";
  try {
    const r = await fetch("/api/import-state", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ state, mode: "replace-state" }),
    });
    const j = await r.json();
    if (!r.ok) throw new Error(j.error || "import failed");
    DATA.officials = j.officials || DATA.officials;
    renderStateFilter();
    stateFilter = (j.state || "").toUpperCase();
    $("#stateFilter").value = stateFilter;
    selected.clear();
    renderRecipients();
    toast(`Imported ${j.imported} ${j.state} recipients`);
  } catch (e) {
    toast("Import failed: " + friendlyFetchError(e));
  } finally {
    btn.disabled = false;
    btn.textContent = "import state";
  }
}

async function saveMailSettings() {
  const btn = $("#mailSave");
  btn.disabled = true;
  btn.textContent = "saving...";
  try {
    const payload = {
      host: $("#mail_host").value.trim(),
      port: $("#mail_port").value.trim() || "587",
      user: $("#mail_user").value.trim(),
      pass: $("#mail_pass").value,
      from: $("#mail_from").value.trim(),
      reply_to: $("#mail_reply").value.trim(),
      ssl: $("#mail_ssl").checked,
    };
    const r = await fetch("/api/mail-config", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const j = await r.json();
    if (!r.ok) throw new Error(j.error || "save failed");
    DATA.mail_configured = j.mail_configured;
    DATA.mail = j.mail || DATA.mail;
    $("#mail_pass").value = "";
    setStatus(DATA.models.length ? "ok" : "bad",
      DATA.models.length ? `Ollama up · ${DATA.models.length} models` : "Ollama not reachable");
    toast(DATA.mail_configured ? "Email connected" : "Saved, but email settings are incomplete");
  } catch (e) {
    toast("Email setup failed: " + friendlyFetchError(e));
  } finally {
    btn.disabled = false;
    btn.textContent = "save email";
  }
}

// ---------- add recipient ----------
async function addRecipient() {
  const name = $("#f_name").value.trim();
  if (!name) { toast("Name required"); return; }
  const o = {
    id: slug(name),
    name,
    title: $("#f_title").value.trim(),
    salutation: $("#f_sal").value.trim() || ("Dear " + name),
    type: $("#f_type").value,
    state: $("#f_state").value.trim(),
    email: $("#f_email").value.trim(),
    contact_url: $("#f_contact").value.trim(),
    source_url: $("#f_contact").value.trim(),
    notes: $("#f_notes").value.trim(),
  };
  DATA.officials.push(o);
  const r = await fetch("/api/officials", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ officials: DATA.officials }),
  });
  if (r.ok) {
    ["f_name", "f_title", "f_sal", "f_state", "f_email", "f_contact", "f_notes"].forEach(id => $("#" + id).value = "");
    renderStateFilter();
    renderRecipients();
    toast("Recipient saved");
  } else {
    toast("Could not save recipient");
  }
}

// ---------- utils ----------
function autosize(ta) { ta.style.height = "auto"; ta.style.height = ta.scrollHeight + "px"; }
function slug(s) { return s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
function esc(s) { return (s || "").replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c])); }
function escAttr(s) { return esc(s).replace(/"/g, "&quot;"); }
function recipientHasPlaceholder(o) {
  return /\[[^\]]+\]/.test([o.salutation, o.name, o.title, o.notes].join(" "));
}

function friendlyFetchError(e) {
  const msg = e && e.message ? e.message : String(e || "request failed");
  if (/failed to fetch/i.test(msg)) {
    return "Could not reach the local Clean Slate server. Open the app from http://localhost:8842, not by double-clicking web/index.html, and keep run.bat/server.py running.";
  }
  return msg;
}

let toastTimer;
function toast(msg) {
  let t = $(".toast");
  if (!t) { t = document.createElement("div"); t.className = "toast"; document.body.appendChild(t); }
  t.textContent = msg; requestAnimationFrame(() => t.classList.add("show"));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 2200);
}
