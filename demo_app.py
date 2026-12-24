"""Demo Web Interaktif — Sistem Pakar Berbasis Aturan (KOM1327 Topik 3, Kelompok 17).

Menjalankan server lokal (Python stdlib, tanpa install library tambahan) yang
terhubung langsung ke mesin inferensi mandiri ``src/inference_engine.py`` dan
Knowledge Base 15 aturan ``src/knowledge_base.py``.

Cara menjalankan:
    python demo_app.py
Lalu buka browser ke: http://localhost:8501
"""

from __future__ import annotations

import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_prep import VALID_DOMAIN, build_standard_test_cases, encode_row_to_facts
from src.inference_engine import RuleBasedInferenceEngine
from src.knowledge_base import build_knowledge_base

RULES_NORMAL = build_knowledge_base()
RULES_REVERSED = list(reversed(RULES_NORMAL))
ENGINE_NORMAL = RuleBasedInferenceEngine(RULES_NORMAL)
ENGINE_REVERSED = RuleBasedInferenceEngine(RULES_REVERSED)
STANDARD_TCS = build_standard_test_cases()

HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Demo Interaktif — Sistem Pakar Topik 3 (Kelompok 17)</title>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
      --primary: #1e3a8a;
      --teal: #0f766e;
      --text: #0f172a;
      --muted: #64748b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    header {
      background: linear-gradient(135deg, #1e3a8a 0%, #0f766e 100%);
      color: #fff;
      padding: 18px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
    }
    header h1 { margin: 0; font-size: 1.3rem; }
    header p { margin: 2px 0 0 0; font-size: 0.88rem; opacity: 0.9; }
    .pill-info {
      background: rgba(255,255,255,0.16);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 600;
    }
    .container {
      max-width: 1260px;
      margin: 20px auto;
      padding: 0 18px 30px 18px;
      display: grid;
      grid-template-columns: 390px 1fr;
      gap: 18px;
    }
    @media (max-width: 920px) {
      .container { grid-template-columns: 1fr; }
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
      box-shadow: 0 1px 3px rgba(15,23,42,0.05);
      margin-bottom: 16px;
    }
    .card h2 {
      margin: 0 0 10px 0;
      font-size: 1.02rem;
      color: var(--primary);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .presets {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 12px;
    }
    .preset-btn {
      border: 1px solid #cbd5e1;
      background: #f1f5f9;
      color: #1e293b;
      padding: 5px 9px;
      border-radius: 6px;
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
    }
    .preset-btn:hover { background: #dbeafe; border-color: #3b82f6; color: #1e3a8a; }
    .preset-btn.conflict { background: #fef3c7; border-color: #f59e0b; color: #92400e; }
    .form-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .field label {
      display: block;
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--muted);
      margin-bottom: 3px;
      text-transform: uppercase;
    }
    .field select {
      width: 100%;
      padding: 7px 8px;
      border: 1px solid #cbd5e1;
      border-radius: 7px;
      font-size: 0.88rem;
      background: #fff;
    }
    .controls-box {
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px dashed var(--border);
    }
    .toggle-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 8px;
      font-size: 0.86rem;
      font-weight: 600;
      color: #334155;
      cursor: pointer;
    }
    .btn-primary {
      width: 100%;
      margin-top: 14px;
      padding: 10px 14px;
      border: none;
      border-radius: 8px;
      background: var(--primary);
      color: #fff;
      font-size: 0.95rem;
      font-weight: 700;
      cursor: pointer;
    }
    .btn-primary:hover { background: #1d4ed8; }
    .btn-teal {
      background: var(--teal);
      margin-top: 8px;
    }
    .btn-teal:hover { background: #0d9488; }
    .decision-banner {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 14px 18px;
      border-radius: 10px;
      margin-bottom: 14px;
      flex-wrap: wrap;
      gap: 10px;
    }
    .dec-not_recom { background: #fee2e2; border: 1.5px solid #ef4444; color: #991b1b; }
    .dec-spec_prior { background: #ede9fe; border: 1.5px solid #7c3aed; color: #5b21b6; }
    .dec-priority { background: #dbeafe; border: 1.5px solid #2563eb; color: #1e40af; }
    .dec-recommend { background: #dcfce7; border: 1.5px solid #16a34a; color: #166534; }
    .dec-undecided { background: #fef9c3; border: 1.5px solid #eab308; color: #854d0e; }
    .dec-label { font-size: 1.45rem; font-weight: 800; letter-spacing: 0.3px; }
    .dec-sub { font-size: 0.85rem; opacity: 0.9; }
    .metrics-row {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-bottom: 14px;
    }
    .metric {
      background: #f8fafc;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      text-align: center;
    }
    .metric .val { font-size: 1.12rem; font-weight: 800; color: var(--primary); }
    .metric .lbl { font-size: 0.74rem; color: var(--muted); }
    .conflict-alert {
      background: #fff7ed;
      border: 1.5px solid #f97316;
      border-radius: 8px;
      padding: 10px 13px;
      margin-bottom: 12px;
      font-size: 0.88rem;
      color: #9a3412;
    }
    .whynot-box {
      background: #fefce8;
      border: 1.5px solid #eab308;
      border-radius: 8px;
      padding: 10px 13px;
      margin-bottom: 12px;
      font-size: 0.86rem;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.84rem;
    }
    th, td {
      border-bottom: 1px solid var(--border);
      padding: 7px 8px;
      text-align: left;
      vertical-align: top;
    }
    th { background: #f1f5f9; font-weight: 700; color: #334155; }
    code {
      font-family: Consolas, monospace;
      background: #eff6ff;
      color: #1e3a8a;
      padding: 1px 4px;
      border-radius: 4px;
      font-size: 0.82rem;
    }
    .badge-l1 { background: #e0f2fe; color: #0369a1; padding: 2px 6px; border-radius: 4px; font-weight: 700; font-size: 0.75rem; }
    .badge-l2 { background: #dcfce7; color: #15803d; padding: 2px 6px; border-radius: 4px; font-weight: 700; font-size: 0.75rem; }
    .bc-result {
      margin-top: 10px;
      padding: 10px 12px;
      border-radius: 8px;
      background: #f8fafc;
      border: 1px solid var(--border);
      font-size: 0.85rem;
    }
    pre {
      margin: 6px 0 0 0;
      background: #0f172a;
      color: #e2e8f0;
      padding: 10px;
      border-radius: 6px;
      overflow-x: auto;
      font-size: 0.78rem;
    }
    .step-bar {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 10px;
      padding: 8px 10px;
      background: #f1f5f9;
      border-radius: 8px;
    }
    .step-btn {
      border: 1px solid #cbd5e1;
      background: #fff;
      color: #0f172a;
      padding: 6px 11px;
      border-radius: 6px;
      font-size: 0.82rem;
      font-weight: 700;
      cursor: pointer;
    }
    .step-btn:hover:not(:disabled) { background: #dbeafe; border-color: #3b82f6; color: #1e3a8a; }
    .step-btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .step-btn.next-main { background: #1e3a8a; color: #fff; border-color: #1e3a8a; }
    .step-btn.next-main:hover:not(:disabled) { background: #1d4ed8; color: #fff; }
    .step-counter {
      margin-left: auto;
      font-size: 0.82rem;
      font-weight: 700;
      color: #1e3a8a;
    }
    .spotlight {
      background: #eff6ff;
      border: 1.5px solid #3b82f6;
      border-radius: 8px;
      padding: 10px 13px;
      margin-bottom: 10px;
      font-size: 0.86rem;
    }
    .row-active { background: #dbeafe !important; }
    .row-future { opacity: 0.28; }
    .ethics-note {
      font-size: 0.78rem;
      color: var(--muted);
      margin-top: 8px;
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Demo Interaktif — Sistem Pakar Berbasis Aturan (Topik 3)</h1>
      <p>KOM1327 Kecerdasan Buatan · Kelompok 17 · IPB University (Agenda-Driven Indexed FC + Conflict Resolution + Memoized BC)</p>
    </div>
    <div class="pill-info">15 Aturan (R1–R15) · Fairness-Aware (Tanpa parents)</div>
  </header>

  <div class="container">
    <!-- PANEL KIRI: INPUT & KONTROL -->
    <div>
      <div class="card">
        <h2>1. Input Fakta Pendaftar</h2>
        <div class="presets">
          <button class="preset-btn" onclick="loadPreset('TC-01')">TC-01 Normal</button>
          <button class="preset-btn" onclick="loadPreset('TC-02')">TC-02 Priority</button>
          <button class="preset-btn" onclick="loadPreset('TC-03')">TC-03 Spec Prior</button>
          <button class="preset-btn" onclick="loadPreset('TC-04')">TC-04 Veto</button>
          <button class="preset-btn conflict" onclick="loadPreset('TC-05')">TC-05 Konflik!</button>
          <button class="preset-btn" onclick="loadPreset('TC-06')">TC-06 Undecided</button>
          <button class="preset-btn" onclick="loadPreset('TC-07')">TC-07 Parsial</button>
        </div>

        <div class="form-grid" id="attr-form"></div>

        <div class="controls-box">
          <div class="field">
            <label>Strategi Resolusi Konflik</label>
            <select id="strategy" onchange="runInference()">
              <option value="hierarchical">Hierarchical (Salience → Specificity → Recency)</option>
              <option value="specificity_only">Specificity-Only</option>
              <option value="rule_ordering">Rule Ordering (First-Match Baseline)</option>
            </select>
          </div>
          <label class="toggle-row">
            <input type="checkbox" id="reverse_kb" onchange="runInference()" />
            Balik Urutan Knowledge Base (R15 → R1) [Uji Order-Invariance]
          </label>
          <button class="btn-primary" onclick="runInference()">Jalankan Forward Chaining</button>
        </div>
        <p class="ethics-note">
          *Prototipe akademik (bukan kebijakan resmi). Atribut <code>parents</code> dikecualikan untuk mitigasi bias.
        </p>
      </div>

      <div class="card">
        <h2>2. Pengayaan: Memoized Backward Chaining</h2>
        <div class="field">
          <label>Uji Hipotesis Tunggal (Goal)</label>
          <select id="bc-goal">
            <option value="keputusan(spec_prior)">keputusan(spec_prior)</option>
            <option value="keputusan(not_recom)">keputusan(not_recom)</option>
            <option value="keputusan(priority)">keputusan(priority)</option>
            <option value="keputusan(recommend)">keputusan(recommend)</option>
          </select>
        </div>
        <button class="btn-primary btn-teal" onclick="runBackward()">Buktikan Hipotesis (Backward Chaining)</button>
        <div id="bc-output"></div>
      </div>
    </div>

    <!-- PANEL KANAN: HASIL & TRACE -->
    <div>
      <div class="card">
        <h2>Hasil Inferensi &amp; Perbandingan Efisiensi</h2>
        <div id="decision-area"></div>
        <div class="metrics-row" id="metrics-area"></div>
        <div id="conflict-area"></div>
        <div id="whynot-area"></div>
      </div>

      <div class="card">
        <h2>HOW Trace — Mode Step-by-Step Interaktif</h2>
        <div class="step-bar">
          <button class="step-btn" id="btn-reset" onclick="setStep(0)">⏮ Awal</button>
          <button class="step-btn" id="btn-prev" onclick="changeStep(-1)">← Prev</button>
          <button class="step-btn next-main" id="btn-next" onclick="changeStep(1)">Langkah Berikutnya →</button>
          <button class="step-btn" id="btn-all" onclick="setStep(lastData ? lastData.trace.length : 0)">⏭ Semua</button>
          <span class="step-counter" id="step-counter">Step 0 / 0</span>
        </div>
        <div class="spotlight" id="step-spotlight"></div>
        <div id="facts-summary" style="margin-bottom:10px; font-size:0.84rem; color:#475569;"></div>
        <table>
          <thead>
            <tr>
              <th>Step</th>
              <th>Aturan</th>
              <th>Fakta Cocok</th>
              <th>Konklusi Baru</th>
              <th>Conflict Set</th>
            </tr>
          </thead>
          <tbody id="trace-body"></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    const ATTRS = __ATTRS_JSON__;
    const PRESETS = __PRESETS_JSON__;
    let lastData = null;
    let currentStep = 0;

    const formEl = document.getElementById("attr-form");
    for (const [col, values] of Object.entries(ATTRS)) {
      const div = document.createElement("div");
      div.className = "field";
      const opts = ['<option value="">(Kosong / Tidak Diketahui)</option>']
        .concat(values.map(v => `<option value="${v}">${v}</option>`))
        .join("");
      div.innerHTML = `<label>${col}</label><select id="attr_${col}" onchange="runInference()">${opts}</select>`;
      formEl.appendChild(div);
    }

    function getRecord() {
      const rec = {};
      for (const col of Object.keys(ATTRS)) {
        const val = document.getElementById("attr_" + col).value;
        if (val) rec[col] = val;
      }
      return rec;
    }

    function loadPreset(tcId) {
      const tc = PRESETS[tcId];
      for (const col of Object.keys(ATTRS)) {
        document.getElementById("attr_" + col).value = tc.raw_input[col] || "";
      }
      runInference();
    }

    async function runInference() {
      const payload = {
        record: getRecord(),
        strategy: document.getElementById("strategy").value,
        reverse_kb: document.getElementById("reverse_kb").checked
      };
      const res = await fetch("/api/infer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      lastData = data;
      currentStep = 0; // Mulai dari Step 0 biar bisa klik Next Step satu-satu!
      renderState();
    }

    function changeStep(delta) {
      if (!lastData) return;
      setStep(Math.max(0, Math.min(lastData.trace.length, currentStep + delta)));
    }

    function setStep(step) {
      if (!lastData) return;
      currentStep = step;
      renderState();
    }

    function renderState() {
      const data = lastData;
      const totalSteps = data.trace.length;
      const isFinal = currentStep >= totalSteps;

      const decLabels = {
        not_recom: "Tidak Direkomendasikan (Veto Kesehatan)",
        spec_prior: "Prioritas Khusus",
        priority: "Prioritas Reguler",
        recommend: "Rekomendasi Reguler",
        undecided: "Belum Diputuskan (Perlu Review Manusia)"
      };

      if (isFinal) {
        document.getElementById("decision-area").innerHTML = `
          <div class="decision-banner dec-${data.decision}">
            <div>
              <div class="dec-label">${data.decision.toUpperCase()}</div>
              <div class="dec-sub">${decLabels[data.decision] || ""}</div>
            </div>
            <div style="text-align:right; font-size:0.86rem;">
              <div><strong>Aturan Pemenang:</strong> ${data.decision_rule_id || "-"}</div>
              <div><strong>Strategi:</strong> ${data.strategy} (${data.reverse_kb ? "KB Dibalik R15→R1" : "KB Normal R1→R15"})</div>
            </div>
          </div>
        `;
      } else {
        document.getElementById("decision-area").innerHTML = `
          <div class="decision-banner" style="background:#f1f5f9; border:1.5px dashed #94a3b8; color:#334155;">
            <div>
              <div class="dec-label">PROSES INFERENSI (STEP ${currentStep}/${totalSteps})</div>
              <div class="dec-sub">Klik <strong>"Langkah Berikutnya →"</strong> untuk melihat aturan terpicu satu per satu.</div>
            </div>
            <div style="text-align:right; font-size:0.86rem;">
              <div><strong>Strategi:</strong> ${data.strategy}</div>
              <div><strong>Urutan KB:</strong> ${data.reverse_kb ? "Dibalik (R15→R1)" : "Normal (R1→R15)"}</div>
            </div>
          </div>
        `;
      }

      const reduction = data.naive_evals > 0
        ? ((1 - data.indexed_evals / data.naive_evals) * 100).toFixed(1)
        : "0.0";

      document.getElementById("metrics-area").innerHTML = `
        <div class="metric"><div class="val">${data.indexed_evals}</div><div class="lbl">Eval Premis (Indexed FC)</div></div>
        <div class="metric"><div class="val">${data.naive_evals}</div><div class="lbl">Eval Premis (Naive FC)</div></div>
        <div class="metric"><div class="val">-${reduction}%</div><div class="lbl">Reduksi Evaluasi</div></div>
        <div class="metric"><div class="val">${data.elapsed_ms.toFixed(3)} ms</div><div class="lbl">Waktu Inferensi</div></div>
      `;

      const conflictArea = document.getElementById("conflict-area");
      if (isFinal && data.conflicts.length > 0) {
        conflictArea.innerHTML = data.conflicts.map(c => `
          <div class="conflict-alert">
            <strong>KONFLIK ATURAN TERDETEKSI &amp; DISELESAIKAN:</strong><br/>
            ${c.reason}<br/>
            <span style="font-size:0.82rem;">Aturan kalah: ${c.losers.map(l => `<code>${l[0]} (${l[1]})</code>`).join(", ")}</span>
          </div>
        `).join("");
      } else {
        conflictArea.innerHTML = "";
      }

      const whynotArea = document.getElementById("whynot-area");
      if (isFinal && data.why_not.length > 0) {
        whynotArea.innerHTML = `
          <div class="whynot-box">
            <strong>WHY-NOT DIAGNOSTICS (Aturan Keputusan Terdekat yang Gagal Terpicu):</strong>
            <ul style="margin:6px 0 0 18px; padding:0;">
              ${data.why_not.map(w => `
                <li><code>${w.rule_id}</code> → <code>${w.conclusion}</code> | kurang <strong>${w.missing_count}</strong> premis: ${w.missing_clauses.map(m => `<code>${m}</code>`).join(", ")}</li>
              `).join("")}
            </ul>
          </div>
        `;
      } else {
        whynotArea.innerHTML = "";
      }

      // Step controls & spotlight
      document.getElementById("step-counter").textContent = `Step ${currentStep} / ${totalSteps}`;
      document.getElementById("btn-reset").disabled = currentStep === 0;
      document.getElementById("btn-prev").disabled = currentStep === 0;
      document.getElementById("btn-next").disabled = isFinal;
      document.getElementById("btn-all").disabled = isFinal;

      const derivedSoFar = data.trace.slice(0, currentStep).map(s => s.conclusion);
      const spotlight = document.getElementById("step-spotlight");
      if (currentStep === 0) {
        const firstCS = totalSteps > 0 ? data.trace[0].conflict_set.map(r => `<code>${r}</code>`).join(" ") : "<em>(tidak ada)</em>";
        spotlight.innerHTML = `
          <strong>Step 0 — Inisialisasi Working Memory &amp; Fact Index:</strong><br/>
          ${data.initial_facts.length} fakta awal masuk ke <em>Working Memory</em> → lookup cepat ke <em>Inverted Fact Index</em> → aturan siap jalan di <strong>Conflict Set</strong>: ${firstCS}.
        `;
      } else {
        const s = data.trace[currentStep - 1];
        spotlight.innerHTML = `
          <strong>Step ${s.step} — Eksekusi <code>${s.fired_rule_id}</code> (Lapis ${s.layer}):</strong><br/>
          Dari Conflict Set [${s.conflict_set.map(r => `<code>${r}</code>`).join(", ")}], dipilih <code>${s.fired_rule_id}</code> (${s.resolution_reason}) karena cocok dengan ${s.matched_facts.map(f => `<code>${f}</code>`).join(" AND ")} → menambah fakta baru <code>${s.conclusion}</code> ke Working Memory.
        `;
      }

      document.getElementById("facts-summary").innerHTML =
        `<strong>Working Memory (${data.initial_facts.length + derivedSoFar.length} fakta):</strong> ` +
        (data.initial_facts.map(f => `<code>${f}</code>`).join(" ") || "<em>(kosong)</em>") +
        (derivedSoFar.length ? " &nbsp;+&nbsp; " + derivedSoFar.map(f => `<code style="background:#dcfce7;color:#166534;">${f}</code>`).join(" ") : "");

      const tbody = document.getElementById("trace-body");
      if (totalSteps === 0) {
        tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; color:#64748b;">Tidak ada aturan yang terpicu.</td></tr>`;
      } else {
        tbody.innerHTML = data.trace.map((t, idx) => {
          const cls = idx + 1 === currentStep ? "row-active" : (idx + 1 > currentStep ? "row-future" : "");
          return `
            <tr class="${cls}">
              <td><strong>#${t.step}</strong></td>
              <td><code>${t.fired_rule_id}</code> <span class="badge-l${t.layer}">L${t.layer}</span></td>
              <td>${t.matched_facts.map(f => `<code>${f}</code>`).join(" ")}</td>
              <td><code>${t.conclusion}</code></td>
              <td>${t.conflict_set.map(r => `<code>${r}</code>`).join(" ")}</td>
            </tr>
          `;
        }).join("");
      }
    }

    async function runBackward() {
      const payload = {
        record: getRecord(),
        goal: document.getElementById("bc-goal").value
      };
      const res = await fetch("/api/backward", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      const badge = data.proven
        ? `<strong style="color:#166534;">TERBUKTI (True)</strong>`
        : `<strong style="color:#991b1b;">TIDAK TERBUKTI (False)</strong>`;
      document.getElementById("bc-output").innerHTML = `
        <div class="bc-result">
          Goal <code>${data.goal}</code>: ${badge}<br/>
          <span style="font-size:0.8rem; color:#475569;">
            Aturan dicek: <strong>${data.rules_checked}</strong> · Fakta dicek: <strong>${data.facts_checked}</strong> · Waktu: <strong>${data.elapsed_ms.toFixed(3)} ms</strong>
          </span>
          <pre>${JSON.stringify(data.proof_tree, null, 2)}</pre>
        </div>
      `;
    }

    // Default langsung muat TC-05 (Konflik) biar langsung kelihatan seru!
    loadPreset("TC-05");
  </script>
</body>
</html>
"""


def _build_rendered_html() -> bytes:
    attrs = {k: list(v) for k, v in VALID_DOMAIN.items() if k != "parents"}
    presets = {tc["id"]: {"raw_input": tc["raw_input"], "category": tc["category"]} for tc in STANDARD_TCS}
    html = HTML_PAGE.replace("__ATTRS_JSON__", json.dumps(attrs)).replace(
        "__PRESETS_JSON__", json.dumps(presets)
    )
    return html.encode("utf-8")


RENDERED_HTML = _build_rendered_html()


class DemoHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return  # Keep terminal clean during demo

    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(RENDERED_HTML)))
            self.end_headers()
            self.wfile.write(RENDERED_HTML)
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        record = body.get("record", {})
        facts = encode_row_to_facts(record, include_parents=False) if record else []

        if self.path == "/api/infer":
            strategy = body.get("strategy", "hierarchical")
            reverse_kb = bool(body.get("reverse_kb", False))
            eng = ENGINE_REVERSED if reverse_kb else ENGINE_NORMAL
            res_idx = eng.infer_indexed(facts, strategy=strategy)
            res_naive = eng.infer_naive(facts, strategy=strategy)
            self._send_json(
                {
                    "decision": res_idx.decision,
                    "decision_rule_id": res_idx.decision_rule_id,
                    "strategy": res_idx.strategy,
                    "reverse_kb": reverse_kb,
                    "initial_facts": list(res_idx.initial_facts),
                    "indexed_evals": res_idx.premise_evaluations,
                    "naive_evals": res_naive.premise_evaluations,
                    "elapsed_ms": res_idx.elapsed_ms,
                    "trace": [
                        {
                            "step": s.step,
                            "fired_rule_id": s.fired_rule_id,
                            "layer": s.layer,
                            "matched_facts": list(s.matched_facts),
                            "conclusion": s.conclusion,
                            "conflict_set": list(s.conflict_set),
                            "resolution_reason": s.resolution_reason,
                        }
                        for s in res_idx.trace
                    ],
                    "conflicts": [
                        {"reason": c.reason, "losers": [list(x) for x in c.losers]}
                        for c in res_idx.conflicts
                    ],
                    "why_not": [
                        {
                            "rule_id": w.rule_id,
                            "conclusion": w.conclusion,
                            "missing_count": w.missing_count,
                            "missing_clauses": list(w.missing_clauses),
                        }
                        for w in res_idx.why_not
                    ],
                }
            )
            return

        if self.path == "/api/backward":
            goal = body.get("goal", "keputusan(spec_prior)")
            bc = ENGINE_NORMAL.prove_backward(facts, goal)
            self._send_json(
                {
                    "goal": bc.goal,
                    "proven": bc.proven,
                    "rules_checked": bc.rules_checked,
                    "facts_checked": bc.facts_checked,
                    "elapsed_ms": bc.elapsed_ms,
                    "proof_tree": bc.proof_tree,
                }
            )
            return

        self.send_error(404)


def main() -> None:
    port = 8501
    server = ThreadingHTTPServer(("127.0.0.1", port), DemoHandler)
    url = f"http://127.0.0.1:{port}"
    print(f"Demo Interaktif Sistem Pakar (Kelompok 17) berjalan di: {url}")
    print("Tekan Ctrl+C untuk berhenti.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer demo dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
