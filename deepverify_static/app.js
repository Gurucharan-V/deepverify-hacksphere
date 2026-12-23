const PROMPTS = {
  en: "Ask the caller for today's Rotating Challenge phrase. If they hesitate or refuse, tap the Panic Button immediately.",
  ta: "அழைப்பாளரிடம் இன்றைய சுழற்சி சவால் வார்த்தையைக் கேளுங்கள். தயங்கினால் உடனே பானிக் பட்டனை அழுத்தவும்.",
  hi: "कॉल करने वाले से आज का रोटेटिंग चैलेंज शब्द पूछें। यदि वे मना करें या घबराएँ, तो तुरंत पैनिक बटन दबाएँ।",
};

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function refreshChallenges() {
  const data = await fetchJSON("/api/challenges");
  const container = document.getElementById("contacts-list");
  const select = document.getElementById("verify-contact");
  const prevVal = select.value;

  container.innerHTML = "";
  select.innerHTML = "";

  for (const c of data.contacts) {
    const card = document.createElement("article");
    card.className = "contact-card";
    card.innerHTML = `
      <div class="contact-name">${c.name}</div>
      <div class="contact-rel">${c.relation}</div>
      <div class="phrase-code">${c.phrase}</div>
      <div class="pin-code">PIN: ${c.pin}</div>
    `;
    container.appendChild(card);

    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = c.name;
    select.appendChild(opt);
  }
  if (prevVal) select.value = prevVal;
  if (data.contacts.length > 0) {
    document.getElementById("totp-timer").textContent = `${data.contacts[0].expires_in}s`;
  }
  renderAlerts(data.alerts || []);
}

function renderAlerts(alerts) {
  const log = document.getElementById("alert-log");
  if (!alerts.length) return;
  log.innerHTML = "";
  for (const a of [...alerts].reverse()) {
    const li = document.createElement("li");
    li.textContent = `[${a.timestamp}] ${a.message} (${a.status})`;
    log.appendChild(li);
  }
}

async function loadRehearsals() {
  const data = await fetchJSON("/api/rehearsal");
  const list = document.getElementById("rehearsal-list");
  list.innerHTML = "";
  for (const s of data.scenarios) {
    const card = document.createElement("article");
    card.className = "rehearsal-card";
    card.innerHTML = `
      <h4>${s.title}</h4>
      <p class="rehearsal-claim">${s.caller_claim}</p>
      <p class="rehearsal-action">Defense: ${s.correct_action}</p>
    `;
    list.appendChild(card);
  }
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

  document.getElementById("verify-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const contact_id = document.getElementById("verify-contact").value;
    const candidate = document.getElementById("verify-input").value;
    const res = await fetchJSON("/api/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ contact_id, candidate }),
    });
    const out = document.getElementById("verify-result");
    if (res.verified) {
      out.className = "verify-result verify-ok";
      out.textContent = `VERIFIED: Caller matched ${res.matched_phrase} (${res.matched_pin}). Safe to proceed.`;
    } else {
      out.className = "verify-result verify-fail";
      out.textContent = `ALERT: ${res.reason}`;
    }
  });

  document.getElementById("panic-btn").addEventListener("click", async () => {
    const res = await fetchJSON("/api/panic", { method: "POST" });
    const toast = document.getElementById("panic-toast");
    toast.hidden = false;
    toast.textContent = `${res.alert.severity} [${res.alert.timestamp}]: ${res.alert.message}`;
    refreshChallenges();
  });

  await Promise.all([refreshChallenges(), loadRehearsals()]);
  setInterval(refreshChallenges, 5000);
}

init();
