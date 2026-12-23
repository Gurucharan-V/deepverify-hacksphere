const PROMPTS = {
  en: "Read out the random word below. If the caller's reply does not match, tap Panic immediately.",
  ta: "கீழே உள்ள வார்த்தையைப் படியுங்கள். அழைப்பாளர் சரியான பதிலைச் சொல்லாவிட்டால் உடனே பானிக் பட்டனை அழுத்தவும்.",
  hi: "नीचे दिया गया शब्द बोलें। यदि कॉल करने वाले का जवाब मेल न खाए, तो तुरंत पैनिक बटन दबाएँ।",
};

const state = {
  elderWords: ["MANGO", "TIGER", "LOTUS", "RAIN", "TEMPLE"],
  wordIndex: 0,
};

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

function currentWord() {
  return state.elderWords[state.wordIndex % state.elderWords.length];
}

async function refreshChallenges() {
  const word = currentWord();
  document.getElementById("elder-word-display").textContent = word;
  const data = await fetchJSON(`/api/challenges?word=${encodeURIComponent(word)}`);
  if (data.elder_words?.length) state.elderWords = data.elder_words;

  const container = document.getElementById("contacts-list");
  const select = document.getElementById("verify-contact");
  const familyList = document.getElementById("family-status-list");
  const prevVal = select.value;

  container.innerHTML = "";
  select.innerHTML = "";
  familyList.innerHTML = "";

  for (const c of data.contacts) {
    const card = document.createElement("article");
    card.className = "contact-card";
    card.innerHTML = `
      <div class="contact-name">${c.name}</div>
      <div class="contact-rel">${c.relation}</div>
      <div class="phrase-code">${c.phrase}</div>
      <div class="pin-code">Reply PIN: ${c.pin}</div>
    `;
    container.appendChild(card);

    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = c.name;
    select.appendChild(opt);

    const fRow = document.createElement("div");
    fRow.className = "family-row";
    fRow.innerHTML = `
      <div>
        <strong>${c.name}</strong>
        <div><span class="status-chip">${c.status} (Clue only)</span></div>
      </div>
      <button type="button" class="btn-secondary ping-btn">Where is ${c.name.split(" ")[0]}?</button>
    `;
    fRow.querySelector(".ping-btn").addEventListener("click", async () => {
      const res = await fetchJSON("/api/ping-member", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ contact_id: c.id }),
      });
      const box = document.getElementById("ping-result");
      box.hidden = false;
      box.textContent = `[${res.timestamp}] ${res.member} tapped: "${res.reply}"`;
    });
    familyList.appendChild(fRow);
  }

  if (prevVal) select.value = prevVal;
  if (data.contacts.length) {
    document.getElementById("totp-timer").textContent = `${data.contacts[0].expires_in}s`;
  }
  renderRedFlags(data.red_flags || {});
  renderAlerts(data.alerts || []);
}

let redFlagsBuilt = false;
function renderRedFlags(catalog) {
  if (redFlagsBuilt) return;
  const list = document.getElementById("redflag-list");
  list.innerHTML = "";
  for (const [key, info] of Object.entries(catalog)) {
    const label = document.createElement("label");
    label.className = "check-item";
    label.innerHTML = `<input type="checkbox" value="${key}"><span>${info.label}</span>`;
    label.querySelector("input").addEventListener("change", evaluateChecklist);
    list.appendChild(label);
  }
  redFlagsBuilt = true;
}

async function evaluateChecklist() {
  const checked = [...document.querySelectorAll("#redflag-list input:checked")].map((el) => el.value);
  const res = await fetchJSON("/api/red-flags", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ flags: checked }),
  });
  const out = document.getElementById("redflag-output");
  out.className = `alert-box alert-${res.severity}`;
  out.innerHTML = `<strong>${res.risk_level}</strong> — ${res.next_step}`;
}

function renderAlerts(alerts) {
  const log = document.getElementById("alert-log");
  if (!alerts.length) return;
  log.innerHTML = "";
  for (const a of [...alerts].reverse()) {
    const li = document.createElement("li");
    li.textContent = `[${a.timestamp}] ${a.message}`;
    log.appendChild(li);
  }
}

async function loadRehearsals() {
  const data = await fetchJSON("/api/rehearsal");
  const list = document.getElementById("rehearsal-list");
  list.innerHTML = "";
  for (const s of data.scenarios.slice(0, 2)) {
    const card = document.createElement("article");
    card.className = "rehearsal-card";
    card.innerHTML = `
      <h4>${s.title} (${s.difficulty})</h4>
      <p>${s.caller_claim}</p>
    `;
    list.appendChild(card);
  }
  if (data.drill_stats) {
    document.getElementById("drill-badge").textContent = `${data.drill_stats.passed}/${data.drill_stats.completed} Passed`;
  }
}

async function checkUpi(upiId) {
  const res = await fetchJSON("/api/check-upi", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ upi_id: upiId }),
  });
  const out = document.getElementById("upi-output");
  out.hidden = false;
  out.className = `alert-box alert-${res.severity}`;
  out.textContent = res.message;
}

async function triggerPanic(endpoint) {
  const res = await fetchJSON(endpoint, { method: "POST" });
  const toast = document.getElementById("panic-toast");
  toast.hidden = false;
  toast.textContent = `${res.alert.severity} [${res.alert.timestamp}]: ${res.alert.message}`;
  refreshChallenges();
}

async function init() {
  const params = new URLSearchParams(window.location.search);
  const elderBtn = document.getElementById("elder-toggle");
  if (params.get("elder") === "1") {
    document.body.classList.add("elder-mode");
    elderBtn.setAttribute("aria-pressed", "true");
    elderBtn.textContent = "Elder Mode: ON";
  }

  elderBtn.addEventListener("click", () => {
    const active = document.body.classList.toggle("elder-mode");
    elderBtn.setAttribute("aria-pressed", String(active));
    elderBtn.textContent = `Elder Mode: ${active ? "ON" : "OFF"}`;
  });

  document.querySelectorAll(".lang-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".lang-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      document.getElementById("voice-prompt-text").textContent = PROMPTS[chip.dataset.lang] || PROMPTS.en;
    });
  });

  document.getElementById("new-word-btn").addEventListener("click", () => {
    state.wordIndex += 1;
    refreshChallenges();
  });

  document.getElementById("verify-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await fetchJSON("/api/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contact_id: document.getElementById("verify-contact").value,
        candidate: document.getElementById("verify-input").value,
        elder_word: currentWord(),
      }),
    });
    const out = document.getElementById("verify-result");
    out.className = `verify-result ${res.verified ? "verify-ok" : "verify-fail"}`;
    out.textContent = res.verified
      ? `VERIFIED: Matched ${res.matched_phrase} (${res.matched_pin}).`
      : `ALERT: ${res.reason}`;
  });

  document.getElementById("upi-form").addEventListener("submit", (e) => {
    e.preventDefault();
    checkUpi(document.getElementById("upi-input").value);
  });

  document.querySelectorAll(".sample-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("upi-input").value = btn.dataset.upi;
      checkUpi(btn.dataset.upi);
    });
  });

  document.getElementById("drill-pass-btn").addEventListener("click", async () => {
    const res = await fetchJSON("/api/drill", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ outcome: "passed" }),
    });
    document.getElementById("drill-badge").textContent = `${res.drill_stats.passed}/${res.drill_stats.completed} Passed`;
  });

  document.getElementById("drill-fail-btn").addEventListener("click", async () => {
    const res = await fetchJSON("/api/drill", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ outcome: "failed" }),
    });
    document.getElementById("drill-badge").textContent = `${res.drill_stats.passed}/${res.drill_stats.completed} Passed`;
  });

  document.getElementById("panic-btn").addEventListener("click", () => triggerPanic("/api/panic"));
  document.getElementById("missed-call-btn").addEventListener("click", () => triggerPanic("/api/missed-call-panic"));

  await Promise.all([refreshChallenges(), loadRehearsals()]);
  setInterval(refreshChallenges, 5000);
}

init();
