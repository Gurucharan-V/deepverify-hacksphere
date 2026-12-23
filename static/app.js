const state = {
  specs: [],
  values: {},
  selectedMemberId: null,
};

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  return res.json();
}

function buildSliders(specs) {
  const form = document.getElementById("simulator-form");
  form.innerHTML = "";

  for (const spec of specs) {
    state.values[spec.key] = spec.default;

    const card = document.createElement("div");
    card.className = "slider-card";

    const top = document.createElement("div");
    top.className = "slider-top";

    const label = document.createElement("label");
    label.htmlFor = `input-${spec.key}`;
    label.textContent = spec.label;

    const valSpan = document.createElement("span");
    valSpan.className = "slider-val";
    valSpan.id = `val-${spec.key}`;
    valSpan.textContent = `${spec.default} ${spec.unit}`;

    top.append(label, valSpan);

    const input = document.createElement("input");
    input.type = "range";
    input.id = `input-${spec.key}`;
    input.name = spec.key;
    input.min = String(spec.min);
    input.max = String(spec.max);
    input.step = String(spec.step);
    input.value = String(spec.default);

    const updateProgressVar = () => {
      if (!CSS.supports("accent-color", "auto")) {
        const pct = ((Number(input.value) - spec.min) / (spec.max - spec.min)) * 100;
        input.style.setProperty("--progress", `${pct}%`);
      }
    };
    updateProgressVar();

    input.addEventListener("input", () => {
      const numeric = Number(input.value);
      state.values[spec.key] = numeric;
      valSpan.textContent = `${numeric} ${spec.unit}`;
      updateProgressVar();
      document.getElementById("active-profile-name").textContent = "Custom Scenario";
      state.selectedMemberId = null;
      highlightSelectedRow();
      runAnalysis();
    });

    card.append(top, input);
    form.appendChild(card);
  }
}

function setSliderValues(profileName, payload) {
  document.getElementById("active-profile-name").textContent = profileName;
  for (const spec of state.specs) {
    const val = Number(payload[spec.key]);
    state.values[spec.key] = val;
    const input = document.getElementById(`input-${spec.key}`);
    const valSpan = document.getElementById(`val-${spec.key}`);
    if (input && valSpan) {
      input.value = String(val);
      valSpan.textContent = `${val} ${spec.unit}`;
      if (!CSS.supports("accent-color", "auto")) {
        const pct = ((val - spec.min) / (spec.max - spec.min)) * 100;
        input.style.setProperty("--progress", `${pct}%`);
      }
    }
  }
  runAnalysis();
}

async function runAnalysis() {
  try {
    const result = await fetchJSON("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(state.values),
    });
    renderPrediction(result);
  } catch (err) {
    console.error("Analysis failed:", err);
  }
}

function renderPrediction(data) {
  const scoreEl = document.getElementById("risk-score-value");
  const progressEl = document.getElementById("risk-progress");
  const tierEl = document.getElementById("risk-tier-pill");

  scoreEl.textContent = `${data.risk_score}%`;
  progressEl.value = data.risk_score;
  progressEl.textContent = `${data.risk_score}%`;

  tierEl.textContent = `${data.risk_tier} Risk`;
  tierEl.className = `tier-pill tier-${data.risk_tier}`;

  const attrList = document.getElementById("attribution-list");
  attrList.innerHTML = "";
  const maxAbs = Math.max(0.5, ...data.attributions.map((a) => Math.abs(a.log_odds_impact)));

  for (const item of data.attributions) {
    const row = document.createElement("div");
    row.className = "attr-row";

    const name = document.createElement("span");
    name.textContent = `${item.label} (${item.value})`;

    const track = document.createElement("div");
    track.className = "attr-bar-track";

    const fill = document.createElement("div");
    const widthPct = Math.min(100, (Math.abs(item.log_odds_impact) / maxAbs) * 100);
    const fillClass =
      item.log_odds_impact > 0.05
        ? "fill-risk"
        : item.log_odds_impact < -0.05
          ? "fill-safe"
          : "fill-neutral";
    fill.className = `attr-bar-fill ${fillClass}`;
    fill.style.width = `${widthPct.toFixed(1)}%`;
    track.appendChild(fill);

    const delta = document.createElement("span");
    delta.className = "attr-delta";
    const sign = item.log_odds_impact > 0 ? "+" : "";
    delta.textContent = `${sign}${item.log_odds_impact.toFixed(2)}`;

    row.append(name, track, delta);
    attrList.appendChild(row);
  }

  const recList = document.getElementById("recommendations-list");
  recList.innerHTML = "";
  for (const rec of data.recommendations) {
    const li = document.createElement("li");
    li.textContent = rec;
    recList.appendChild(li);
  }
}

function renderModelMetrics(summary) {
  const m = summary.metrics;
  document.getElementById("kpi-auc").textContent = m.roc_auc.toFixed(3);
  document.getElementById("kpi-acc").textContent = `Accuracy ${(m.accuracy * 100).toFixed(1)}% (n=${m.test_samples} test)`;
  document.getElementById("model-algo-label").textContent = `${summary.algorithm} · ${summary.dataset_size} samples`;

  const grid = document.getElementById("model-metrics-grid");
  const cards = [
    ["Accuracy", `${(m.accuracy * 100).toFixed(1)}%`],
    ["Precision", `${(m.precision * 100).toFixed(1)}%`],
    ["Recall", `${(m.recall * 100).toFixed(1)}%`],
    ["F1-Score", `${(m.f1_score * 100).toFixed(1)}%`],
    ["ROC-AUC", m.roc_auc.toFixed(3)],
    ["Train/Test", `${m.train_samples}/${m.test_samples}`],
  ];
  grid.innerHTML = "";
  for (const [label, value] of cards) {
    const box = document.createElement("div");
    box.className = "metric-box";
    const span = document.createElement("span");
    span.textContent = label;
    const strong = document.createElement("strong");
    strong.textContent = value;
    box.append(span, strong);
    grid.appendChild(box);
  }

  const impList = document.getElementById("global-importance-list");
  impList.innerHTML = "";
  for (const feat of summary.feature_importances) {
    const row = document.createElement("div");
    row.className = "attr-row";

    const name = document.createElement("span");
    name.textContent = feat.label;

    const track = document.createElement("div");
    track.className = "attr-bar-track";
    const fill = document.createElement("div");
    fill.className = "attr-bar-fill fill-brand";
    fill.style.width = `${Math.min(100, feat.importance_pct * 2.2).toFixed(1)}%`;
    track.appendChild(fill);

    const pct = document.createElement("span");
    pct.className = "attr-delta";
    pct.textContent = `${feat.importance_pct}%`;

    row.append(name, track, pct);
    impList.appendChild(row);
  }
}

function highlightSelectedRow() {
  const rows = document.querySelectorAll("#cohort-tbody tr");
  for (const row of rows) {
    row.classList.toggle("selected-row", row.dataset.memberId === state.selectedMemberId);
  }
}

function renderCohort(cohort) {
  document.getElementById("kpi-total").textContent = String(cohort.summary.total_members);
  document.getElementById("kpi-avg").textContent = `${cohort.summary.avg_risk_score}%`;
  document.getElementById("kpi-high").textContent = String(cohort.summary.high_risk_count);

  const tbody = document.getElementById("cohort-tbody");
  tbody.innerHTML = "";

  for (const member of cohort.members) {
    const tr = document.createElement("tr");
    tr.dataset.memberId = member.id;
    tr.tabIndex = 0;

    const th = document.createElement("th");
    th.textContent = member.name;

    const roleTd = document.createElement("td");
    roleTd.textContent = member.role;

    const hrsTd = document.createElement("td");
    hrsTd.textContent = `${member.weekly_hours}h`;

    const sleepTd = document.createElement("td");
    sleepTd.textContent = `${member.sleep_hours}h`;

    const lateTd = document.createElement("td");
    lateTd.textContent = `${member.late_night_sessions}/wk`;

    const scoreTd = document.createElement("td");
    scoreTd.textContent = `${member.risk_score}%`;

    const tierTd = document.createElement("td");
    const pill = document.createElement("span");
    pill.className = `tier-pill tier-${member.risk_tier}`;
    pill.textContent = member.risk_tier;
    tierTd.appendChild(pill);

    tr.append(th, roleTd, hrsTd, sleepTd, lateTd, scoreTd, tierTd);

    const selectMember = () => {
      state.selectedMemberId = member.id;
      highlightSelectedRow();
      setSliderValues(`${member.name} (${member.role})`, member);
    };

    tr.addEventListener("click", selectMember);
    tr.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        selectMember();
      }
    });

    tbody.appendChild(tr);
  }
}

async function init() {
  try {
    const [modelSummary, cohort] = await Promise.all([
      fetchJSON("/api/model-metrics"),
      fetchJSON("/api/cohort"),
    ]);
    state.specs = modelSummary.feature_specs;
    buildSliders(state.specs);
    renderModelMetrics(modelSummary);
    renderCohort(cohort);

    // Load first team member (Gurucharan V) as initial demonstration
    if (cohort.members.length > 0) {
      const first = cohort.members[0];
      state.selectedMemberId = first.id;
      highlightSelectedRow();
      setSliderValues(`${first.name} (${first.role})`, first);
    } else {
      runAnalysis();
    }

    document.getElementById("reset-btn").addEventListener("click", () => {
      const defaults = {};
      for (const spec of state.specs) {
        defaults[spec.key] = spec.default;
      }
      state.selectedMemberId = null;
      highlightSelectedRow();
      setSliderValues("Baseline Defaults", defaults);
    });
  } catch (err) {
    document.getElementById("api-status").textContent = "API Error";
    console.error("Initialization error:", err);
  }
}

init();
