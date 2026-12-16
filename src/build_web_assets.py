import os
"""
Generador de la Aplicación Web Oficial PHQ-9 / PHQ-8 / GAD-7 / PHQ-ADS (v1.0)
y copia sincronizada de los entregables descargables al portal somosbivec.com.

Inyecta 100 % programáticamente desde:
  - spec/instrument_spec.json
  - build/psychometric_results.lock.json

Genera:
  - scratch/bivec_portal/test-phq-gad-es/index.html
  - scratch/bivec_portal/test-phq-gad-es/archivos/* (PDFs, Excel, SPSS, R, Python, JSON, Open Norms)
  - scratch/bivec_portal/phq-gad/img/fig1..fig5.png
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTAL = Path(os.environ.get("BIVEC_PORTAL_DIR", "./build/portal_out"))
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
LOCK = json.loads((ROOT / "build" / "psychometric_results.lock.json").read_text(encoding="utf-8"))

APP_DIR = PORTAL / "test-phq-gad-es"
ARCH_DIR = APP_DIR / "archivos"
OPEN_NORMS_DEST = ARCH_DIR / "open_norms"
HUB_IMG_DIR = PORTAL / "phq-gad" / "img"


def copy_deliverables() -> None:
    ARCH_DIR.mkdir(parents=True, exist_ok=True)
    OPEN_NORMS_DEST.mkdir(parents=True, exist_ok=True)
    HUB_IMG_DIR.mkdir(parents=True, exist_ok=True)

    for p in sorted((ROOT / "output").glob("*")):
        if p.is_file():
            shutil.copy2(p, ARCH_DIR / p.name)
    for p in sorted((ROOT / "build" / "open_norms").glob("*")):
        if p.is_file():
            shutil.copy2(p, OPEN_NORMS_DEST / p.name)
    for p in sorted((ROOT / "build" / "figures").glob("*.png")):
        shutil.copy2(p, HUB_IMG_DIR / p.name)
    print(f"[OK] Copied {len(list(ARCH_DIR.glob('*')))-1} deliverables + open_norms + 5 PNG figures to portal.")


def build_webapp() -> None:
    phq_items_js = json.dumps(
        [{"n": it["num"], "code": it["code"], "text": it["text_es"], "dsm": it["dsm5"], "cluster": it["cluster"]}
         for it in SPEC["phq9"]["items"]],
        ensure_ascii=False,
    )
    gad_items_js = json.dumps(
        [{"n": it["num"], "code": it["code"], "text": it["text_es"], "dsm": it["dsm5"]}
         for it in SPEC["gad7"]["items"]],
        ensure_ascii=False,
    )
    phq_cw_js = json.dumps(
        [[r["raw"], r["pct_adults_gen_es"], r["pct_university_es"], r["promis_t"], r["promis_se"], r["bdi2_anchor"]]
         for r in LOCK["crosswalk_tables"]["phq9_double_metric"]],
        ensure_ascii=False,
    )
    gad_cw_js = json.dumps(
        [[r["raw"], r["pct_adults_gen_es"], r["pct_university_es"], r["promis_t"], r["promis_se"]]
         for r in LOCK["crosswalk_tables"]["gad7_double_metric"]],
        ensure_ascii=False,
    )
    helplines_js = json.dumps(SPEC["crisis_helplines_2026"], ensure_ascii=False)
    rci_js = json.dumps({
        "phq9": LOCK["rci_and_precision"]["phq9_adults_gen"]["rci95_rtt_int"],
        "phq9_omega": LOCK["rci_and_precision"]["phq9_adults_gen"]["rci95_omega_int"],
        "gad7": LOCK["rci_and_precision"]["gad7_adults_gen"]["rci95_rtt_int"],
        "gad7_omega": LOCK["rci_and_precision"]["gad7_adults_gen"]["rci95_omega_int"],
        "ads16": LOCK["rci_and_precision"]["phq_ads16_paired"]["rci95_rtt_int"],
        "ads16_omega": LOCK["rci_and_precision"]["phq_ads16_paired"]["rci95_omega_int"],
    }, ensure_ascii=False)
    pfizer_notice = json.dumps(SPEC["legal"]["verbatim_pfizer_notice"], ensure_ascii=False)
    imp_prompt = json.dumps(SPEC["functional_impairment_item"]["prompt_panhispanic"], ensure_ascii=False)

    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>Test PHQ-9 y GAD-7 en Español Gratis (con PHQ-ADS y PDF) | BIVEC</title>
  <meta name="description" content="Aplica gratis en español el PHQ-9 (depresión), GAD-7 (ansiedad), PHQ-8 o la escala combinada PHQ-ADS. Informe clínico PDF, percentiles hispanos, PROMIS T, cambio confiable RCI y Excel/SPSS.">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="https://somosbivec.com/test-phq-gad-es/">
  <link rel="alternate" hreflang="es" href="https://somosbivec.com/test-phq-gad-es/">
  <link rel="alternate" hreflang="x-default" href="https://somosbivec.com/test-phq-gad-es/">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <meta name="theme-color" content="#FFFFFF">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" media="print" onload="this.media='all'">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"></noscript>
  <link rel="preconnect" href="https://api.somosbivec.com" crossorigin>
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_ES">
  <meta property="og:site_name" content="BIVEC Open Lab">
  <meta property="og:title" content="Test PHQ-9 y GAD-7 en Español Gratis (PDF, Baremos Hispanos y RCI)">
  <meta property="og:description" content="Cribado estandarizado de depresión (PHQ-9 / PHQ-8) y ansiedad (GAD-7) en 2 minutos. Sin registro obligatorio, protocolo de crisis automático e informe PDF.">
  <meta property="og:url" content="https://somosbivec.com/test-phq-gad-es/">
  <meta property="og:image" content="https://somosbivec.com/og-bivec.png">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": "SoftwareApplication",
        "@id": "https://somosbivec.com/test-phq-gad-es/#app",
        "name": "Evaluador Abierto PHQ-9, PHQ-8, GAD-7 y PHQ-ADS en Español",
        "applicationCategory": "HealthApplication",
        "operatingSystem": "Web",
        "inLanguage": "es",
        "url": "https://somosbivec.com/test-phq-gad-es/",
        "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
        "author": {{ "@type": "Person", "name": "Jaime Alexander Imbaquingo Castro", "sameAs": "https://orcid.org/0009-0001-3526-946X" }},
        "publisher": {{ "@type": "Organization", "name": "BIVEC Open Lab", "url": "https://somosbivec.com/" }},
        "license": "https://opensource.org/licenses/MIT"
      }},
      {{
        "@type": "BreadcrumbList",
        "itemListElement": [
          {{ "@type": "ListItem", "position": 1, "name": "BIVEC Open Lab", "item": "https://somosbivec.com/" }},
          {{ "@type": "ListItem", "position": 2, "name": "Tests", "item": "https://somosbivec.com/evaluacion/" }},
          {{ "@type": "ListItem", "position": 3, "name": "PHQ-9 y GAD-7", "item": "https://somosbivec.com/test-phq-gad-es/" }}
        ]
      }}
    ]
  }}
  </script>
  <style>
    @font-face {{ font-family:"InterFallback"; src:local("Arial"); size-adjust:107%; ascent-override:90%; descent-override:22%; line-gap-override:0%; }}
    :root {{
      --bg:#FFFFFF; --subtle:#F8FAFC; --ink:#0F172A; --muted:#475569; --muted-2:#64748B;
      --line:#E2E8F0; --line-strong:#CBD5E1; --brand:#142B47; --brand-h:#0D1E33; --brand-soft:#F1F5F9;
      --teal:#0F766E; --teal-soft:#F0FDFA; --warn:#92400E; --warn-soft:#FFFBEB;
      --err:#991B1B; --err-soft:#FEF2F2; --ok:#166534; --ok-soft:#F0FDF4;
      --font:"Inter","InterFallback",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
    }}
    *, *::before, *::after {{ box-sizing:border-box; -webkit-tap-highlight-color:transparent !important; }}
    *:focus:not(:focus-visible) {{ outline:none !important; }}
    *:focus-visible {{ outline:2px solid var(--brand); outline-offset:2px; }}
    body {{ margin:0; font-family:var(--font); background:var(--bg); color:var(--ink); line-height:1.58; -webkit-font-smoothing:antialiased; }}
    a {{ color:inherit; text-decoration:none; }}
    button {{ font-family:inherit; cursor:pointer; touch-action:manipulation; }}

    header {{ position:sticky; top:0; z-index:40; height:60px; padding:0 1.15rem; background:rgba(255,255,255,0.95); backdrop-filter:saturate(180%) blur(12px); border-bottom:1px solid var(--line); }}
    .head-in {{ max-width:960px; height:100%; margin:0 auto; display:flex; align-items:center; justify-content:space-between; gap:0.75rem; }}
    .brand {{ display:inline-flex; align-items:center; gap:0.4rem; white-space:nowrap; }}
    .brand-parent {{ font-weight:700; font-size:0.96rem; letter-spacing:-0.025em; color:var(--ink); }}
    .brand-arm {{ font-weight:400; font-size:0.9rem; color:var(--muted-2); }}
    .head-links {{ display:flex; align-items:center; gap:0.55rem; }}
    .pill-link {{ display:inline-flex; align-items:center; gap:0.35rem; height:34px; padding:0 0.85rem; border-radius:9px; border:1px solid var(--line-strong); font-size:0.81rem; font-weight:600; color:var(--brand); background:#fff; white-space:nowrap; }}
    .pill-link:hover {{ background:var(--subtle); border-color:var(--brand); }}

    main {{ max-width:780px; margin:0 auto; padding:1.75rem 1.1rem 4rem; }}
    .hidden {{ display:none !important; }}

    .card {{ background:#fff; border:1px solid var(--line); border-radius:16px; padding:1.5rem; margin-bottom:1.15rem; }}
    .card-soft {{ background:var(--subtle); border:1px solid var(--line); border-radius:14px; padding:1.15rem 1.25rem; margin-bottom:1rem; }}
    .eyebrow {{ display:inline-flex; align-items:center; gap:0.4rem; font-size:0.75rem; font-weight:600; color:var(--teal); background:var(--teal-soft); padding:0.24rem 0.65rem; border-radius:999px; margin-bottom:0.75rem; }}
    h1 {{ font-size:clamp(1.45rem, 3.2vw, 1.95rem); font-weight:700; letter-spacing:-0.025em; margin:0 0 0.55rem; line-height:1.2; }}
    h2 {{ font-size:1.15rem; font-weight:700; letter-spacing:-0.02em; margin:0 0 0.5rem; }}
    .lead {{ font-size:0.94rem; color:var(--muted); margin:0 0 1.25rem; }}

    .mode-grid {{ display:grid; grid-template-columns:repeat(2, 1fr); gap:0.65rem; margin-bottom:1.15rem; }}
    .mode-btn {{ text-align:left; padding:0.9rem 1rem; border-radius:12px; border:1.5px solid var(--line); background:#fff; transition:border-color 0.14s, background 0.14s; }}
    .mode-btn strong {{ display:block; font-size:0.9rem; color:var(--ink); margin-bottom:0.18rem; }}
    .mode-btn span {{ display:block; font-size:0.78rem; color:var(--muted); line-height:1.4; }}
    .mode-btn.active {{ border-color:var(--brand); background:var(--brand-soft); }}
    .mode-btn:hover {{ border-color:var(--line-strong); }}

    .btn-row {{ display:flex; flex-wrap:wrap; gap:0.55rem; align-items:center; }}
    .btn {{ display:inline-flex; align-items:center; justify-content:center; gap:0.42rem; height:44px; padding:0 1.25rem; border-radius:10px; border:none; background:var(--brand); color:#fff; font-size:0.89rem; font-weight:600; transition:background 0.14s, transform 0.1s; }}
    .btn:hover {{ background:var(--brand-h); }}
    .btn:active {{ transform:scale(0.985); }}
    .btn-sec {{ background:#fff; color:var(--ink); border:1px solid var(--line-strong); }}
    .btn-sec:hover {{ background:var(--subtle); border-color:#94A3B8; }}
    .btn-teal {{ background:var(--teal); color:#fff; }}
    .btn-teal:hover {{ background:#0D5F59; }}
    .btn-sm {{ height:36px; padding:0 0.9rem; font-size:0.81rem; border-radius:8px; }}

    .notice-ymyl {{ font-size:0.81rem; color:var(--muted); background:var(--subtle); border-left:3px solid var(--teal); padding:0.75rem 0.95rem; border-radius:0 10px 10px 0; margin-top:1rem; line-height:1.55; }}
    .crisis-box {{ background:var(--err-soft); border:1.5px solid #FCA5A5; border-left:5px solid var(--err); border-radius:14px; padding:1.2rem 1.3rem; margin:1rem 0 1.25rem; }}
    .crisis-box h3 {{ margin:0 0 0.4rem; color:var(--err); font-size:1rem; }}
    .crisis-box p {{ margin:0 0 0.65rem; font-size:0.88rem; color:#7F1D1D; }}
    .crisis-phone {{ display:inline-flex; align-items:center; gap:0.5rem; background:var(--err); color:#fff; font-weight:700; font-size:0.95rem; padding:0.55rem 1rem; border-radius:10px; margin-bottom:0.65rem; }}
    .crisis-select {{ font-size:0.82rem; padding:0.35rem 0.6rem; border-radius:8px; border:1px solid #FCA5A5; background:#fff; color:var(--ink); }}

    /* PROGRESS & QUESTION ENGINE */
    .prog-wrap {{ margin-bottom:1.1rem; }}
    .prog-meta {{ display:flex; justify-content:space-between; font-size:0.79rem; color:var(--muted); font-weight:500; margin-bottom:0.4rem; }}
    .prog-bar {{ height:6px; background:var(--line); border-radius:99px; overflow:hidden; }}
    .prog-fill {{ height:100%; background:var(--brand); width:0%; transition:width 0.22s ease; }}
    .q-recall {{ font-size:0.8rem; font-weight:600; color:var(--teal); text-transform:none; margin-bottom:0.45rem; }}
    .q-text {{ font-size:clamp(1.08rem, 2.5vw, 1.28rem); font-weight:600; color:var(--ink); margin:0 0 1.25rem; line-height:1.42; min-height:2.8em; }}
    .opt-grid {{ display:grid; grid-template-columns:repeat(4, 1fr); gap:0.55rem; }}
    .opt-btn {{ display:flex; flex-direction:column; align-items:center; justify-content:center; gap:0.35rem; min-height:76px; padding:0.65rem 0.45rem; border-radius:12px; border:1.5px solid var(--line); background:#fff; color:var(--ink); text-align:center; transition:border-color 0.12s, background 0.12s; }}
    .opt-num {{ display:inline-flex; align-items:center; justify-content:center; width:28px; height:28px; border-radius:999px; background:var(--subtle); border:1px solid var(--line-strong); font-weight:700; font-size:0.86rem; color:var(--brand); }}
    .opt-lbl {{ font-size:0.78rem; font-weight:500; color:var(--muted); line-height:1.25; }}
    .opt-btn.selected {{ border-color:var(--brand); background:var(--brand-soft); }}
    .opt-btn.selected .opt-num {{ background:var(--brand); color:#fff; border-color:var(--brand); }}
    .opt-btn.selected .opt-lbl {{ color:var(--ink); font-weight:600; }}
    .q-nav {{ display:flex; justify-content:space-between; align-items:center; margin-top:1.25rem; padding-top:1rem; border-top:1px solid var(--line); gap:0.5rem; }}

    /* RESULTS */
    .kpi-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(195px, 1fr)); gap:0.75rem; margin-bottom:1.15rem; }}
    .kpi {{ border:1px solid var(--line); border-radius:14px; padding:1.05rem 1.1rem; background:#fff; }}
    .kpi-lbl {{ font-size:0.76rem; font-weight:600; color:var(--muted-2); text-transform:uppercase; letter-spacing:0.03em; }}
    .kpi-val {{ font-size:1.75rem; font-weight:700; color:var(--brand); line-height:1.2; margin:0.2rem 0; }}
    .kpi-band {{ display:inline-block; font-size:0.77rem; font-weight:600; padding:0.18rem 0.55rem; border-radius:999px; background:var(--brand-soft); color:var(--brand); }}
    .kpi-band.ok {{ background:var(--ok-soft); color:var(--ok); }}
    .kpi-band.warn {{ background:var(--warn-soft); color:var(--warn); }}
    .kpi-band.err {{ background:var(--err-soft); color:var(--err); }}
    .kpi-sub {{ font-size:0.77rem; color:var(--muted); margin-top:0.45rem; line-height:1.42; }}

    .bar-track {{ height:8px; background:var(--line); border-radius:99px; overflow:hidden; margin:0.45rem 0 0.25rem; }}
    .bar-fill {{ height:100%; border-radius:99px; background:var(--brand); }}

    .norm-switch {{ display:inline-flex; padding:3px; background:var(--subtle); border:1px solid var(--line); border-radius:10px; margin-bottom:0.85rem; }}
    .norm-tab {{ border:none; background:transparent; padding:0.35rem 0.8rem; border-radius:7px; font-size:0.8rem; font-weight:600; color:var(--muted); }}
    .norm-tab.active {{ background:#fff; color:var(--ink); box-shadow:0 1px 2px rgba(15,23,42,0.08); }}

    .rci-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:0.65rem; margin-top:0.65rem; }}
    .field label {{ display:block; font-size:0.78rem; font-weight:600; color:var(--muted); margin-bottom:0.28rem; }}
    .field input, .field select {{ width:100%; height:40px; padding:0 0.75rem; border:1px solid var(--line-strong); border-radius:9px; font:inherit; font-size:0.88rem; color:var(--ink); background:#fff; }}

    table.res-tbl {{ width:100%; border-collapse:collapse; font-size:0.82rem; margin-top:0.5rem; }}
    table.res-tbl th, table.res-tbl td {{ padding:0.52rem 0.55rem; border-bottom:1px solid var(--line); text-align:left; }}
    table.res-tbl th {{ font-size:0.74rem; color:var(--muted-2); font-weight:600; text-transform:uppercase; background:var(--subtle); }}
    .badge-i9 {{ display:inline-block; background:var(--err-soft); color:var(--err); font-weight:700; font-size:0.72rem; padding:0.15rem 0.45rem; border-radius:6px; }}

    .legal-foot {{ margin-top:2rem; padding-top:1.1rem; border-top:1px solid var(--line); font-size:0.74rem; color:var(--muted-2); line-height:1.55; }}
    .toast {{ position:fixed; bottom:1.25rem; left:50%; transform:translateX(-50%); background:#0F172A; color:#fff; padding:0.6rem 1.05rem; border-radius:999px; font-size:0.82rem; font-weight:500; z-index:99; display:none; }}
    .toast.show {{ display:block; }}

    @media (max-width:640px) {{
      .mode-grid {{ grid-template-columns:1fr; }}
      .opt-grid {{ grid-template-columns:1fr; }}
      .opt-btn {{ flex-direction:row; justify-content:flex-start; min-height:52px; padding:0.6rem 0.9rem; gap:0.75rem; text-align:left; }}
      .opt-lbl {{ font-size:0.88rem; }}
      .card {{ padding:1.15rem; }}
      .btn-row .btn {{ flex:1 1 auto; }}
    }}
  </style>
</head>
<body>

<header>
  <div class="head-in">
    <a class="brand" href="../" aria-label="BIVEC Open Lab, inicio">
      <span class="brand-parent">BIVEC</span>
      <span class="brand-arm">Open Lab</span>
    </a>
    <div class="head-links">
      <a class="pill-link" href="../phq-gad/">Manual y Excel</a>
      <a id="navSuiteBtn" class="pill-link" href="../app/">Mi cuenta</a>
    </div>
  </div>
</header>

<main>
  <!-- VISTA 1: INICIO / SELECCIÓN DE MODALIDAD -->
  <section id="viewStart" class="card">
    <span class="eyebrow">Cribado clínico y seguimiento abierto · v1.0</span>
    <h1 id="startTitle">PHQ-9 y GAD-7 en Español</h1>
    <p id="startLead" class="lead">Evalúa síntomas de depresión y ansiedad de las últimas 2 semanas en 2 a 3 minutos. Sin registro obligatorio, con percentiles hispanos, equivalencia PROMIS, seguimiento RCI e informe PDF.</p>

    <div id="studyBanner" class="card-soft hidden">
      <strong id="studyTitleLbl" style="display:block;font-size:0.95rem;color:var(--brand);"></strong>
      <span id="studyMetaLbl" style="font-size:0.82rem;color:var(--muted);"></span>
    </div>

    <div id="modePickerWrap">
      <div style="font-size:0.8rem;font-weight:600;color:var(--muted);margin-bottom:0.5rem;">Elige qué escala aplicar ahora</div>
      <div class="mode-grid" role="radiogroup" aria-label="Modalidad de evaluación">
        <button type="button" class="mode-btn active" data-mode="combined" onclick="selectMode('combined')">
          <strong>PHQ-9 + GAD-7 (Combinado · PHQ-ADS)</strong>
          <span>16 ítems · Depresión, ansiedad y carga global de malestar.</span>
        </button>
        <button type="button" class="mode-btn" data-mode="phq9" onclick="selectMode('phq9')">
          <strong>Solo PHQ-9 (Depresión)</strong>
          <span>9 ítems · Cribado y seguimiento de síntomas depresivos (0 a 27).</span>
        </button>
        <button type="button" class="mode-btn" data-mode="gad7" onclick="selectMode('gad7')">
          <strong>Solo GAD-7 (Ansiedad)</strong>
          <span>7 ítems · Cribado y seguimiento de ansiedad generalizada (0 a 21).</span>
        </button>
        <button type="button" class="mode-btn" data-mode="phq8" onclick="selectMode('phq8')">
          <strong>PHQ-8 + GAD-7 (Sin ítem 9)</strong>
          <span>15 ítems · Recomendado para encuestas masivas sin guardia clínica.</span>
        </button>
      </div>
    </div>

    <div id="participantMetaWrap" class="card-soft hidden">
      <div class="rci-grid">
        <div class="field">
          <label for="inpPCode">Código o iniciales (sin nombre completo)</label>
          <input id="inpPCode" type="text" maxlength="32" placeholder="Ej. P-014 o J.M.">
        </div>
        <div class="field">
          <label for="inpAge">Edad (opcional)</label>
          <input id="inpAge" type="number" min="13" max="99" placeholder="Ej. 24">
        </div>
        <div class="field">
          <label for="inpSex">Sexo (opcional)</label>
          <select id="inpSex">
            <option value="N">Prefiero no indicar</option>
            <option value="F">Mujer</option>
            <option value="M">Hombre</option>
            <option value="O">Otro</option>
          </select>
        </div>
      </div>
    </div>

    <div class="btn-row">
      <button type="button" class="btn" onclick="startAssessment()">Comenzar evaluación →</button>
      <a class="btn btn-sec" href="../app/">Evaluar pacientes o grupo (Suite)</a>
    </div>

    <div class="notice-ymyl">
      <strong>Aviso clínico:</strong> PHQ-9, PHQ-8 y GAD-7 son escalas estandarizadas de cribado y seguimiento sintomático. <strong>No constituyen un diagnóstico médico ni psicológico.</strong> Tus respuestas en autoevaluación se calculan localmente en tu dispositivo.
    </div>
  </section>

  <!-- VISTA 2: CUESTIONARIO PASO A PASO -->
  <section id="viewQuiz" class="card hidden" aria-live="polite">
    <div class="prog-wrap">
      <div class="prog-meta">
        <span id="qSectionLbl">PHQ-9 · Depresión</span>
        <span id="qCountLbl">1 de 17</span>
      </div>
      <div class="prog-bar"><div id="qProgFill" class="prog-fill"></div></div>
    </div>
    <div id="qRecallLbl" class="q-recall">Durante las últimas 2 semanas, ¿con qué frecuencia le han molestado los siguientes problemas?</div>
    <div id="qText" class="q-text"></div>
    <div id="qOptions" class="opt-grid"></div>
    <div class="q-nav">
      <button type="button" id="btnPrev" class="btn btn-sec btn-sm" onclick="prevQuestion()">← Anterior</button>
      <button type="button" id="btnSkip" class="btn btn-sec btn-sm" onclick="skipQuestion()">Omitir ítem</button>
      <button type="button" id="btnFinish" class="btn btn-teal btn-sm hidden" onclick="finishAssessment()">Ver resultados →</button>
    </div>
  </section>

  <!-- VISTA 3: RESULTADOS + PROTOCOLO DE CRISIS + RCI + PDF -->
  <section id="viewResult" class="hidden">
    <!-- TARJETA DE CRISIS OBLIGATORIA SI ITEM 9 >= 1 (SIEMPRE VISIBLE INCLUSO EN SOLO COMPROBANTE) -->
    <div id="crisisCard" class="crisis-box hidden" role="alert">
      <h3>Apoyo gratuito y confidencial disponible ahora</h3>
      <p>Marcaste que has tenido pensamientos de muerte o de lastimarte en las últimas dos semanas. No tienes que atravesar esto en soledad: puedes hablar gratis y de forma confidencial con profesionales de apoyo inmediato.</p>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:0.65rem;margin-bottom:0.55rem;">
        <a id="crisisTelLink" class="crisis-phone" href="tel:911"></a>
        <select id="crisisCountrySel" class="crisis-select" aria-label="Cambiar país de línea de crisis" onchange="renderCrisisCountry(this.value)"></select>
      </div>
      <div id="crisisDetails" style="font-size:0.81rem;color:#7F1D1D;"></div>
    </div>

    <!-- SOLO COMPROBANTE (si estudio ocultó resultados al participante) -->
    <div id="receiptOnlyCard" class="card hidden">
      <span class="eyebrow">Respuestas enviadas correctamente</span>
      <h2>Gracias por completar la evaluación</h2>
      <p class="lead" style="margin-bottom:0.75rem;">Tus respuestas fueron registradas para el profesional o equipo responsable de este estudio.</p>
      <div class="card-soft" style="margin-bottom:0.75rem;">
        <strong>Código de comprobante:</strong> <code id="receiptCodeTxt" style="font-weight:700;color:var(--brand);"></code>
      </div>
      <p style="font-size:0.82rem;color:var(--muted);margin:0;">Si deseas consultar sobre tus resultados, comunícate con quien te compartió este enlace.</p>
    </div>

    <!-- INFORME COMPLETO -->
    <div id="fullReportWrap">
      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.75rem;margin-bottom:0.85rem;">
          <div>
            <span class="eyebrow" id="resModeTag">Informe de cribado · PHQ-9 + GAD-7</span>
            <h2 style="margin:0;">Resultados de la evaluación</h2>
          </div>
          <div class="norm-switch" role="tablist" aria-label="Estrato de baremo hispano">
            <button type="button" class="norm-tab active" id="tabNormGen" onclick="setNormStratum('gen')">Adultos general</button>
            <button type="button" class="norm-tab" id="tabNormUni" onclick="setNormStratum('uni')">Universitarios</button>
          </div>
        </div>

        <div id="kpiGrid" class="kpi-grid"></div>

        <div id="somaticNote" class="card-soft hidden" style="font-size:0.84rem;color:var(--muted);"></div>

        <div class="btn-row" style="margin-top:0.85rem;">
          <button type="button" class="btn" onclick="downloadClinicalPdf()">Descargar informe PDF</button>
          <button type="button" class="btn btn-sec" onclick="exportSingleExcel()">Exportar Excel / SPSS</button>
          <button type="button" class="btn btn-sec" onclick="resetAssessment()">Nueva aplicación</button>
        </div>
        <div id="backToSuiteBar" class="hidden" style="margin-top:0.75rem;">
          <a class="pill-link" href="../app/">← Volver a mi BIVEC Suite</a>
        </div>
      </div>

      <!-- COMPARADOR LONGITUDINAL RCI T1 -> T2 -->
      <div class="card">
        <h2>Seguimiento clínico (Cambio Confiable RCI · T1 → T2)</h2>
        <p style="font-size:0.85rem;color:var(--muted);margin:0 0 0.75rem;">Ingresa una puntuación anterior (sesión basal T1) para comprobar si el cambio actual supera el error de medida al 95 % de confianza (RCI conservador: PHQ-9 ≥ 7 pts, GAD-7 ≥ 6 pts, PHQ-ADS ≥ 12 pts).</p>
        <div class="rci-grid">
          <div class="field" id="rciPhqWrap">
            <label for="rciPrevPhq">PHQ-9 / PHQ-8 anterior (T1)</label>
            <input id="rciPrevPhq" type="number" min="0" max="27" placeholder="Ej. 16" oninput="updateRciComparison()">
          </div>
          <div class="field" id="rciGadWrap">
            <label for="rciPrevGad">GAD-7 anterior (T1)</label>
            <input id="rciPrevGad" type="number" min="0" max="21" placeholder="Ej. 12" oninput="updateRciComparison()">
          </div>
        </div>
        <div id="rciOutput" style="margin-top:0.85rem;font-size:0.85rem;"></div>
      </div>

      <!-- DETALLE DE ÍTEMS -->
      <div class="card">
        <h2>Desglose por reactivo</h2>
        <table class="res-tbl">
          <thead><tr><th>Ítem</th><th>Síntoma</th><th>Respuesta</th><th>Pts</th></tr></thead>
          <tbody id="itemDetailBody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- VISTA 4: PANEL EVALUADOR DE ESTUDIO (?panel=CODE#key=...) -->
  <section id="viewPanel" class="hidden">
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.75rem;margin-bottom:0.85rem;">
        <div>
          <span class="eyebrow" id="panelInstBadge">Panel de evaluación</span>
          <h1 id="panelTitle" style="font-size:1.35rem;margin:0 0 0.2rem;">Cargando estudio...</h1>
          <div id="panelSub" style="font-size:0.82rem;color:var(--muted);"></div>
        </div>
        <div class="btn-row">
          <a class="btn btn-sec btn-sm" href="../app/">← Mi Suite</a>
          <button type="button" class="btn btn-sm" onclick="copyParticipantLink()">Copiar enlace</button>
          <button type="button" class="btn btn-teal btn-sm" onclick="exportStudyExcel()">Excel / SPSS</button>
        </div>
      </div>
      <div id="panelKpis" class="kpi-grid"></div>
      <div style="overflow-x:auto;">
        <table class="res-tbl">
          <thead><tr><th>Código</th><th>Fecha</th><th>Depresión</th><th>Ansiedad</th><th>PHQ-ADS</th><th>Seguridad / Estado</th><th>Acción</th></tr></thead>
          <tbody id="panelRowsBody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <footer class="legal-foot">
    <div><strong>Atribución oficial:</strong> {SPEC["legal"]["verbatim_pfizer_notice"]}</div>
    <div style="margin-top:0.35rem;">BIVEC Open Lab · Manual Técnico #2 v1.0 (<a href="../phq-gad/" style="text-decoration:underline;">somosbivec.com/phq-gad/</a>) · Instrumento de cribado, no diagnóstico. <a href="../privacidad/" style="text-decoration:underline;">Privacidad 0-PII</a>.</div>
  </footer>
</main>

<div id="toast" class="toast" role="status" aria-live="polite"></div>

<script>
const API = "https://api.somosbivec.com";
const PHQ_ITEMS = {phq_items_js};
const GAD_ITEMS = {gad_items_js};
const PHQ_CW = {phq_cw_js};
const GAD_CW = {gad_cw_js};
const HELPLINES = {helplines_js};
const RCI = {rci_js};
const PFIZER_NOTICE = {pfizer_notice};
const IMP_PROMPT = {imp_prompt};
const SCALE_OPTS = [
  {{ v: 0, l: "Ningún día" }},
  {{ v: 1, l: "Varios días" }},
  {{ v: 2, l: "Más de la mitad de los días" }},
  {{ v: 3, l: "Casi todos los días" }}
];
const IMP_OPTS = [
  {{ v: 0, l: "No ha sido difícil" }},
  {{ v: 1, l: "Un poco difícil" }},
  {{ v: 2, l: "Muy difícil" }},
  {{ v: 3, l: "Extremadamente difícil" }}
];

const STATE = {{
  mode: "combined",
  studyCode: null,
  studyMeta: null,
  panelCode: null,
  panelKey: null,
  panelData: null,
  applyHere: false,
  normStratum: "gen",
  countryIso: "EC",
  questions: [],
  answers: {{}},
  qIdx: 0,
  startedAt: 0,
  lastClickAt: 0,
  rts: [],
  lastResult: null,
  submissionId: (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2, 8))
}};

function toast(msg) {{
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  setTimeout(() => el.classList.remove("show"), 2600);
}}

function round2(x) {{ return Math.round((x + Number.EPSILON) * 100) / 100; }}
function fmtEs(v, d = 1) {{ return v === null || v === undefined ? "-" : Number(v).toFixed(d).replace(".", ","); }}

// Canonical verified scorer (19/19 Golden Vectors parity with Python, Excel, SPSS & R)
function scorePhqGad(phqVals, gadVals, mode) {{
  let phq9 = null, phq8 = null, phq2 = null, gad7 = null, gad2 = null, ads16 = null, ads15 = null;
  let item9 = null, item9Alert = false, phqProrated = false, gadProrated = false;
  const flags = [];
  const bandPHQ = (s, mx) => {{ if (s === null) return null; const r = Math.round(s); return r<=4?"Mínima o ausente":r<=9?"Leve":r<=14?"Moderada":r<=19?"Moderadamente severa":r<=mx?"Severa":null; }};
  const bandGAD = (s) => {{ if (s === null) return null; const r = Math.round(s); return r<=4?"Mínima":r<=9?"Leve":r<=14?"Moderada":r<=21?"Severa":null; }};
  const bandADS = (s, mx) => {{ if (s === null) return null; const r = Math.round(s); return r<=9?"Mínimo":r<=19?"Leve":r<=29?"Moderado":r<=mx?"Severo":null; }};

  if (Array.isArray(phqVals)) {{
    if (mode === "phq8" || mode === "phq8_gad7") {{
      const v8 = phqVals.slice(0, 8), ans = v8.filter(v => v !== null && v !== undefined);
      if (ans.length === 8) phq8 = ans.reduce((a,b)=>a+b,0);
      else if (ans.length === 7) {{ phq8 = round2((ans.reduce((a,b)=>a+b,0)/7)*8); phqProrated = true; flags.push("DATOS_FALTANTES_PRORRATEADOS"); }}
      if (v8[0] != null && v8[1] != null) phq2 = v8[0] + v8[1];
    }} else {{
      const v9 = phqVals.slice(0, 9), ans9 = v9.filter(v => v !== null && v !== undefined);
      item9 = v9[8] != null ? v9[8] : null;
      if (item9 !== null && item9 >= 1) {{ item9Alert = true; flags.push("ALERTA_ITEM_9_CLINICA"); }}
      if (ans9.length === 9) phq9 = ans9.reduce((a,b)=>a+b,0);
      else if (ans9.length >= 7 && item9 !== null) {{ phq9 = round2((ans9.reduce((a,b)=>a+b,0)/ans9.length)*9); phqProrated = true; flags.push("DATOS_FALTANTES_PRORRATEADOS"); }}
      else if (item9 === null) flags.push("ITEM_9_OMITIDO_PROHIBIDO_IMPUTAR");
      const ans8 = v9.slice(0,8).filter(v => v !== null && v !== undefined);
      if (ans8.length === 8) phq8 = ans8.reduce((a,b)=>a+b,0);
      else if (ans8.length === 7) phq8 = round2((ans8.reduce((a,b)=>a+b,0)/7)*8);
      if (v9[0] != null && v9[1] != null) phq2 = v9[0] + v9[1];
    }}
  }}
  if (Array.isArray(gadVals)) {{
    const v7 = gadVals.slice(0, 7), ans7 = v7.filter(v => v !== null && v !== undefined);
    if (ans7.length === 7) gad7 = ans7.reduce((a,b)=>a+b,0);
    else if (ans7.length === 6) {{ gad7 = round2((ans7.reduce((a,b)=>a+b,0)/6)*7); gadProrated = true; flags.push("DATOS_FALTANTES_PRORRATEADOS"); }}
    if (v7[0] != null && v7[1] != null) gad2 = v7[0] + v7[1];
  }}
  if (phq9 !== null && gad7 !== null) ads16 = round2(phq9 + gad7);
  if (phq8 !== null && gad7 !== null) ads15 = round2(phq8 + gad7);
  return {{
    mode, phq9, phq9_band: bandPHQ(phq9, 27), phq8, phq8_band: bandPHQ(phq8, 24), phq2,
    gad7, gad7_band: bandGAD(gad7), gad2,
    ads16, ads16_band: bandADS(ads16, 48), ads15, ads15_band: bandADS(ads15, 45),
    item9, item9Alert, phqProrated, gadProrated, flags
  }};
}}

function modeToInstVersion(m) {{
  if (m === "phq9") return "phq9-es-1.0";
  if (m === "gad7") return "gad7-es-1.0";
  if (m === "phq8") return "phq8-gad7-es-1.0";
  return "phq-gad-es-1.0";
}}

function instVersionToMode(iv) {{
  if (iv === "phq9-es-1.0") return "phq9";
  if (iv === "gad7-es-1.0") return "gad7";
  if (iv === "phq8-gad7-es-1.0") return "phq8";
  return "combined";
}}

function selectMode(m) {{
  STATE.mode = m;
  document.querySelectorAll(".mode-btn").forEach(b => b.classList.toggle("active", b.dataset.mode === m));
}}

function buildQuestionList(mode) {{
  const qs = [];
  if (mode === "combined" || mode === "phq9") {{
    PHQ_ITEMS.forEach(it => qs.push({{ key: it.code, sec: "PHQ-9 · Depresión", text: it.text, opts: SCALE_OPTS, isItem9: it.n === 9 }}));
  }} else if (mode === "phq8") {{
    PHQ_ITEMS.slice(0, 8).forEach(it => qs.push({{ key: it.code, sec: "PHQ-8 · Depresión (sin ítem 9)", text: it.text, opts: SCALE_OPTS }}));
  }}
  if (mode === "combined" || mode === "gad7" || mode === "phq8") {{
    GAD_ITEMS.forEach(it => qs.push({{ key: it.code, sec: "GAD-7 · Ansiedad", text: it.text, opts: SCALE_OPTS }}));
  }}
  qs.push({{ key: "IMP", sec: "Impacto funcional (no suma al total)", text: IMP_PROMPT, opts: IMP_OPTS, isImp: true }});
  return qs;
}}

function startAssessment() {{
  STATE.questions = buildQuestionList(STATE.mode);
  STATE.answers = {{}};
  STATE.qIdx = 0;
  STATE.rts = [];
  STATE.startedAt = Date.now();
  STATE.lastClickAt = Date.now();
  document.getElementById("viewStart").classList.add("hidden");
  document.getElementById("viewResult").classList.add("hidden");
  document.getElementById("viewQuiz").classList.remove("hidden");
  renderQuestion();
  window.scrollTo({{ top: 0, behavior: "smooth" }});
}}

function renderQuestion() {{
  const q = STATE.questions[STATE.qIdx];
  const total = STATE.questions.length;
  document.getElementById("qSectionLbl").textContent = q.sec;
  document.getElementById("qCountLbl").textContent = `${{STATE.qIdx + 1}} de ${{total}}`;
  document.getElementById("qProgFill").style.width = `${{Math.round(((STATE.qIdx + 1) / total) * 100)}}%`;
  document.getElementById("qRecallLbl").textContent = q.isImp
    ? "Pregunta complementaria de funcionamiento cotidiano:"
    : "Durante las últimas 2 semanas, ¿con qué frecuencia le han molestado los siguientes problemas?";
  document.getElementById("qText").textContent = q.text;
  const cur = STATE.answers[q.key];
  const box = document.getElementById("qOptions");
  box.innerHTML = q.opts.map(o => `
    <button type="button" class="opt-btn ${{cur === o.v ? "selected" : ""}}" onclick="pickOption(${{o.v}})">
      <span class="opt-num">${{o.v}}</span>
      <span class="opt-lbl">${{o.l}}</span>
    </button>
  `).join("");
  document.getElementById("btnPrev").style.visibility = STATE.qIdx === 0 ? "hidden" : "visible";
  const isLast = STATE.qIdx === total - 1;
  document.getElementById("btnFinish").classList.toggle("hidden", !isLast);
  document.getElementById("btnSkip").classList.toggle("hidden", isLast);
}}

function pickOption(val) {{
  const q = STATE.questions[STATE.qIdx];
  const now = Date.now();
  STATE.rts.push(now - STATE.lastClickAt);
  STATE.lastClickAt = now;
  STATE.answers[q.key] = val;
  if (STATE.qIdx < STATE.questions.length - 1) {{
    STATE.qIdx++;
    renderQuestion();
  }} else {{
    finishAssessment();
  }}
}}

function prevQuestion() {{
  if (STATE.qIdx > 0) {{ STATE.qIdx--; renderQuestion(); }}
}}

function skipQuestion() {{
  const q = STATE.questions[STATE.qIdx];
  STATE.answers[q.key] = null;
  if (STATE.qIdx < STATE.questions.length - 1) {{ STATE.qIdx++; renderQuestion(); }}
  else finishAssessment();
}}

function buildResp17() {{
  let s = "";
  for (let i = 1; i <= 9; i++) {{
    const v = STATE.answers["PHQ" + i];
    s += (v !== undefined && v !== null) ? String(v) : "-";
  }}
  for (let i = 1; i <= 7; i++) {{
    const v = STATE.answers["GAD" + i];
    s += (v !== undefined && v !== null) ? String(v) : "-";
  }}
  const imp = STATE.answers["IMP"];
  s += (imp !== undefined && imp !== null) ? String(imp) : "-";
  return s;
}}

async function finishAssessment() {{
  const usePhq = STATE.mode !== "gad7";
  const useGad = STATE.mode !== "phq9";
  const phqVals = usePhq ? Array.from({{ length: STATE.mode === "phq8" ? 8 : 9 }}, (_, i) => STATE.answers["PHQ" + (i + 1)] ?? null) : null;
  const gadVals = useGad ? Array.from({{ length: 7 }}, (_, i) => STATE.answers["GAD" + (i + 1)] ?? null) : null;
  const impVal = STATE.answers["IMP"] ?? null;
  const scMode = STATE.mode === "combined" ? "phq9_gad7" : (STATE.mode === "phq8" ? "phq8_gad7" : STATE.mode);
  const res = scorePhqGad(phqVals, gadVals, scMode);
  res.impVal = impVal;
  res.phqVals = phqVals;
  res.gadVals = gadVals;
  res.resp17 = buildResp17();
  STATE.lastResult = res;

  document.getElementById("viewQuiz").classList.add("hidden");
  document.getElementById("viewResult").classList.remove("hidden");

  // MANDATORY NON-OVERRIDABLE CRISIS HELPLINE BANNER whenever Item 9 >= 1
  const crisisEl = document.getElementById("crisisCard");
  if (res.item9Alert) {{
    crisisEl.classList.remove("hidden");
    populateCrisisSelector();
    renderCrisisCountry(STATE.countryIso);
  }} else {{
    crisisEl.classList.add("hidden");
  }}

  // Submit to Cloudflare Worker if linked to a study
  let receiptCode = null;
  if (STATE.studyCode) {{
    const durSec = Math.max(1, Math.round((Date.now() - STATE.startedAt) / 1000));
    const sortedRt = [...STATE.rts].sort((a,b)=>a-b);
    const medRt = sortedRt.length ? sortedRt[Math.floor(sortedRt.length / 2)] : 0;
    const fastPct = sortedRt.length ? Math.round(100 * sortedRt.filter(x => x < 600).length / sortedRt.length) : 0;
    try {{
      const r = await fetch(API + "/api/submit", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{
          instrument_version: modeToInstVersion(STATE.mode),
          responses_17: res.resp17,
          study_code: STATE.studyCode,
          submission_id: STATE.submissionId,
          participant_code: (document.getElementById("inpPCode")?.value || "").trim(),
          age_yr: parseInt(document.getElementById("inpAge")?.value || "", 10) || null,
          sex_code: document.getElementById("inpSex")?.value || "N",
          duration_sec: durSec,
          rt_median_ms: medRt,
          rt_fast_pct: fastPct,
          norm_consent: 0
        }})
      }});
      const d = await r.json().catch(() => ({{}}));
      if (d.receipt_code) receiptCode = d.receipt_code;
      if (d.country_iso) {{ STATE.countryIso = d.country_iso; if (res.item9Alert) renderCrisisCountry(d.country_iso); }}
      toast(d.ok ? "Evaluación guardada correctamente" : (d.error || "No se pudo sincronizar"));
    }} catch (e) {{
      toast("Sin conexión; resultado calculado localmente.");
    }}
  }}

  const hideResults = Boolean(STATE.studyCode && STATE.studyMeta && !STATE.studyMeta.show_results && !STATE.applyHere);
  document.getElementById("receiptOnlyCard").classList.toggle("hidden", !hideResults);
  document.getElementById("fullReportWrap").classList.toggle("hidden", hideResults);
  if (hideResults) {{
    document.getElementById("receiptCodeTxt").textContent = receiptCode || "REGISTRADO";
  }} else {{
    if (STATE.applyHere || localStorage.getItem("bivec:session")) {{
      document.getElementById("backToSuiteBar").classList.remove("hidden");
    }}
    renderResultCards();
    renderItemDetails();
    updateRciComparison();
  }}
  window.scrollTo({{ top: 0, behavior: "smooth" }});
}}

function bandClass(score, cut1, cut2) {{
  if (score === null) return "";
  if (score < cut1) return "ok";
  if (score < cut2) return "warn";
  return "err";
}}

function setNormStratum(st) {{
  STATE.normStratum = st;
  document.getElementById("tabNormGen").classList.toggle("active", st === "gen");
  document.getElementById("tabNormUni").classList.toggle("active", st === "uni");
  if (STATE.lastResult) renderResultCards();
}}

function renderResultCards() {{
  const r = STATE.lastResult;
  const idxPct = STATE.normStratum === "uni" ? 2 : 1;
  const strLbl = STATE.normStratum === "uni" ? "Universitarios" : "Adultos general";
  const cards = [];

  if (r.phq9 !== null || r.phq8 !== null) {{
    const is8 = r.mode === "phq8_gad7" || r.mode === "phq8" || (r.phq9 === null && r.phq8 !== null);
    const val = is8 ? r.phq8 : r.phq9;
    const mx = is8 ? 24 : 27;
    const band = is8 ? r.phq8_band : r.phq9_band;
    const cw = PHQ_CW[Math.min(27, Math.max(0, Math.round(val)))] || [0,0,0,50,0,null];
    const bdiTxt = cw[5] ? ` · BDI-II ≈ ${{cw[5]}}` : "";
    cards.push(`
      <div class="kpi">
        <div class="kpi-lbl">${{is8 ? "PHQ-8 · Depresión" : "PHQ-9 · Depresión"}}</div>
        <div class="kpi-val">${{fmtEs(val, val % 1 ? 1 : 0)}} <span style="font-size:0.9rem;font-weight:500;color:var(--muted-2);">/ ${{mx}}</span></div>
        <span class="kpi-band ${{bandClass(val, 10, 15)}}">${{band || "N/A"}}</span>
        <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, Math.round(val/mx*100))}}%"></div></div>
        <div class="kpi-sub">Percentil (${{strLbl}}): <strong>P${{fmtEs(cw[idxPct], 0)}}</strong><br>PROMIS T: <strong>${{fmtEs(cw[3], 1)}}</strong> (±${{fmtEs(cw[4], 1)}})${{bdiTxt}}</div>
      </div>
    `);
  }}
  if (r.gad7 !== null) {{
    const cw = GAD_CW[Math.min(21, Math.max(0, Math.round(r.gad7)))] || [0,0,0,50,0];
    cards.push(`
      <div class="kpi">
        <div class="kpi-lbl">GAD-7 · Ansiedad</div>
        <div class="kpi-val" style="color:var(--teal);">${{fmtEs(r.gad7, r.gad7 % 1 ? 1 : 0)}} <span style="font-size:0.9rem;font-weight:500;color:var(--muted-2);">/ 21</span></div>
        <span class="kpi-band ${{bandClass(r.gad7, 10, 15)}}">${{r.gad7_band || "N/A"}}</span>
        <div class="bar-track"><div class="bar-fill" style="background:var(--teal);width:${{Math.min(100, Math.round(r.gad7/21*100))}}%"></div></div>
        <div class="kpi-sub">Percentil (${{strLbl}}): <strong>P${{fmtEs(cw[idxPct], 0)}}</strong><br>PROMIS T: <strong>${{fmtEs(cw[3], 1)}}</strong> (±${{fmtEs(cw[4], 1)}})</div>
      </div>
    `);
  }}
  if (r.ads16 !== null || r.ads15 !== null) {{
    const is16 = r.ads16 !== null;
    const val = is16 ? r.ads16 : r.ads15;
    const mx = is16 ? 48 : 45;
    const band = is16 ? r.ads16_band : r.ads15_band;
    cards.push(`
      <div class="kpi">
        <div class="kpi-lbl">${{is16 ? "PHQ-ADS-16 · Global" : "PHQ-ADS-15 · Global"}}</div>
        <div class="kpi-val">${{fmtEs(val, val % 1 ? 1 : 0)}} <span style="font-size:0.9rem;font-weight:500;color:var(--muted-2);">/ ${{mx}}</span></div>
        <span class="kpi-band ${{bandClass(val, 20, 30)}}">${{band || "N/A"}}</span>
        <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, Math.round(val/mx*100))}}%"></div></div>
        <div class="kpi-sub">Carga combinada de distrés emocional.<br>Corte cribado combinado: ≥ 20 pts.</div>
      </div>
    `);
  }}
  document.getElementById("kpiGrid").innerHTML = cards.join("");

  // Somatic vs Cognitive note for PHQ-9 >= 10
  const somBox = document.getElementById("somaticNote");
  const depVal = r.phq9 ?? r.phq8;
  if (depVal !== null && depVal >= 10 && Array.isArray(r.phqVals)) {{
    const som = (r.phqVals[2] || 0) + (r.phqVals[3] || 0) + (r.phqVals[4] || 0) + (r.phqVals[7] || 0);
    const pct = Math.round((som / depVal) * 100);
    somBox.innerHTML = `<strong>Composición sintomática (PHQ):</strong> Los ítems somáticos (sueño, fatiga, apetito y psicomotricidad) representan el <strong>${{pct}} %</strong> (${{som}}/${{Math.round(depVal)}} pts) de la puntuación depresiva.${{pct >= 60 ? " Una carga somática ≥ 60 % sugiere valorar también higiene del sueño, estrés laboral o causas médicas en consulta." : ""}}`;
    somBox.classList.remove("hidden");
  }} else {{
    somBox.classList.add("hidden");
  }}

  document.getElementById("rciPhqWrap").classList.toggle("hidden", depVal === null);
  document.getElementById("rciGadWrap").classList.toggle("hidden", r.gad7 === null);
}}

function updateRciComparison() {{
  const r = STATE.lastResult;
  if (!r) return;
  const out = [];
  const pPrev = parseFloat(document.getElementById("rciPrevPhq").value);
  const depCur = r.phq9 ?? r.phq8;
  if (!isNaN(pPrev) && depCur !== null) {{
    const d = round2(depCur - pPrev);
    const sig = Math.abs(d) >= RCI.phq9;
    const rec = d <= -RCI.phq9 && pPrev >= 10 && depCur < 10;
    const tag = rec ? "Recuperación clínicamente confiable" : (sig ? (d < 0 ? "Mejoría confiable (RCI 95 %)" : "Deterioro confiable (RCI 95 %)") : "Sin cambio superior al error de medida");
    out.push(`<div><strong>Depresión (PHQ):</strong> T1 = ${{pPrev}} → T2 = ${{fmtEs(depCur, depCur%1?1:0)}} (Δ = ${{d>0?"+":""}}${{d}}) · <strong>${{tag}}</strong></div>`);
  }}
  const gPrev = parseFloat(document.getElementById("rciPrevGad").value);
  if (!isNaN(gPrev) && r.gad7 !== null) {{
    const d = round2(r.gad7 - gPrev);
    const sig = Math.abs(d) >= RCI.gad7;
    const rec = d <= -RCI.gad7 && gPrev >= 10 && r.gad7 < 10;
    const tag = rec ? "Recuperación clínicamente confiable" : (sig ? (d < 0 ? "Mejoría confiable (RCI 95 %)" : "Deterioro confiable (RCI 95 %)") : "Sin cambio superior al error de medida");
    out.push(`<div><strong>Ansiedad (GAD-7):</strong> T1 = ${{gPrev}} → T2 = ${{fmtEs(r.gad7, r.gad7%1?1:0)}} (Δ = ${{d>0?"+":""}}${{d}}) · <strong>${{tag}}</strong></div>`);
  }}
  document.getElementById("rciOutput").innerHTML = out.length ? `<div class="card-soft" style="margin:0;">${{out.join("")}}</div>` : "";
}}

function renderItemDetails() {{
  const rows = STATE.questions.map(q => {{
    const v = STATE.answers[q.key];
    const lbl = v === null || v === undefined ? "Omitido" : (q.opts.find(o => o.v === v)?.l || v);
    const alertStyle = (q.key === "PHQ9" && v >= 1) ? ' style="background:var(--err-soft);color:var(--err);font-weight:700;"' : "";
    return `<tr${{alertStyle}}><td><strong>${{q.key}}</strong></td><td>${{q.text}}</td><td>${{lbl}}</td><td><strong>${{v ?? "-"}}</strong></td></tr>`;
  }}).join("");
  document.getElementById("itemDetailBody").innerHTML = rows;
}}

function populateCrisisSelector() {{
  const sel = document.getElementById("crisisCountrySel");
  if (sel.options.length) return;
  HELPLINES.forEach(h => {{
    const opt = document.createElement("option");
    opt.value = h.iso;
    opt.textContent = h.country;
    sel.appendChild(opt);
  }});
}}

function renderCrisisCountry(iso) {{
  const h = HELPLINES.find(x => x.iso === iso) || HELPLINES[0];
  document.getElementById("crisisCountrySel").value = h.iso;
  const cleanTel = h.phone.split("/")[0].replace(/[^0-9+*]/g, "");
  const link = document.getElementById("crisisTelLink");
  link.href = "tel:" + (cleanTel || h.emergency);
  link.textContent = `${{h.country}}: ${{h.phone}}`;
  document.getElementById("crisisDetails").textContent = `${{h.name}} · ${{h.schedule}} · Emergencias: ${{h.emergency}}`;
}}

function resetAssessment() {{
  STATE.submissionId = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2, 8));
  document.getElementById("viewResult").classList.add("hidden");
  document.getElementById("viewStart").classList.remove("hidden");
  window.scrollTo({{ top: 0, behavior: "smooth" }});
}}

// Lazy-loaded jsPDF Clinical A4 Report
async function ensureScript(src, checkFn) {{
  if (checkFn()) return;
  await new Promise((res, rej) => {{
    const s = document.createElement("script");
    s.src = src; s.onload = res; s.onerror = rej;
    document.head.appendChild(s);
  }});
}}

async function downloadClinicalPdf(customProto = null) {{
  toast("Generando informe PDF A4...");
  await ensureScript("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js", () => Boolean(window.jspdf?.jsPDF));
  const {{ jsPDF }} = window.jspdf;
  const doc = new jsPDF({{ unit: "mm", format: "a4" }});
  const r = customProto || STATE.lastResult;
  const dt = new Date().toLocaleDateString("es-ES");

  doc.setFillColor(20, 43, 71);
  doc.rect(0, 0, 210, 26, "F");
  doc.setTextColor(255, 255, 255);
  doc.setFont("helvetica", "bold"); doc.setFontSize(14);
  doc.text("Informe de Cribado Psicométrico · PHQ-9 / GAD-7", 15, 12);
  doc.setFont("helvetica", "normal"); doc.setFontSize(8.5);
  doc.text("BIVEC Open Lab (somosbivec.com/phq-gad/) · Manual Técnico #2 v1.0 · Fecha: " + dt, 15, 19);

  let y = 35;
  doc.setTextColor(15, 23, 42);
  if (r.participant_code) {{
    doc.setFont("helvetica", "bold"); doc.setFontSize(10);
    doc.text("Código participante: " + r.participant_code, 15, y);
    y += 7;
  }}

  doc.setFont("helvetica", "bold"); doc.setFontSize(11);
  doc.text("1. Resumen de puntuaciones y referencia hispana", 15, y);
  y += 6;
  doc.setFont("helvetica", "normal"); doc.setFontSize(9.5);
  const dep = r.phq9 ?? r.phq8;
  if (dep !== null) {{
    const is8 = r.phq9 === null;
    const cw = PHQ_CW[Math.min(27, Math.max(0, Math.round(dep)))] || [0,0,0,50,0,null];
    doc.text(`• ${{is8?"PHQ-8":"PHQ-9"}} (Depresión): ${{dep}} / ${{is8?24:27}} (${{is8?r.phq8_band:r.phq9_band}}) · Pct Adultos P${{cw[1]}} · Pct Univ. P${{cw[2]}} · PROMIS T ${{cw[3]}}`, 17, y);
    y += 6;
  }}
  if (r.gad7 !== null) {{
    const cw = GAD_CW[Math.min(21, Math.max(0, Math.round(r.gad7)))] || [0,0,0,50,0];
    doc.text(`• GAD-7 (Ansiedad): ${{r.gad7}} / 21 (${{r.gad7_band}}) · Pct Adultos P${{cw[1]}} · Pct Univ. P${{cw[2]}} · PROMIS T ${{cw[3]}}`, 17, y);
    y += 6;
  }}
  if (r.ads16 !== null || r.ads15 !== null) {{
    const is16 = r.ads16 !== null;
    doc.text(`• ${{is16?"PHQ-ADS-16":"PHQ-ADS-15"}} (Malestar combinado): ${{is16?r.ads16:r.ads15}} / ${{is16?48:45}} (${{is16?r.ads16_band:r.ads15_band}})`, 17, y);
    y += 6;
  }}

  if (r.item9Alert) {{
    y += 2;
    doc.setFillColor(254, 242, 242); doc.setDrawColor(153, 27, 27);
    doc.rect(15, y, 180, 16, "FD");
    doc.setTextColor(153, 27, 27); doc.setFont("helvetica", "bold"); doc.setFontSize(9.5);
    doc.text("ALERTA CLÍNICA PRIORITARIA: Ítem 9 >= 1 (Pensamientos de muerte o autolesión)", 19, y + 6);
    doc.setFont("helvetica", "normal"); doc.setFontSize(8.5);
    doc.text("Activar entrevista estructurada de seguridad (Anexo 3B / C-SSRS) y líneas nacionales gratuitas de crisis.", 19, y + 12);
    doc.setTextColor(15, 23, 42);
    y += 22;
  }}

  y += 4;
  doc.setFont("helvetica", "bold"); doc.setFontSize(10.5);
  doc.text("2. Parámetros de seguimiento longitudinal (RCI 95 % conservador)", 15, y);
  y += 6;
  doc.setFont("helvetica", "normal"); doc.setFontSize(9);
  doc.text(`Cambio confiable al 95 %: PHQ-9 >= ${{RCI.phq9}} pts · GAD-7 >= ${{RCI.gad7}} pts · PHQ-ADS-16 >= ${{RCI.ads16}} pts.`, 17, y);
  y += 5;
  doc.text("Recuperación clínicamente significativa = descenso >= RCI 95 % y cruce por debajo del corte (< 10 pts).", 17, y);

  y += 10;
  doc.setFont("helvetica", "bold"); doc.setFontSize(9.5);
  doc.text("Alcance y atribución legal", 15, y);
  y += 5;
  doc.setFont("helvetica", "normal"); doc.setFontSize(8); doc.setTextColor(71, 85, 105);
  const disc = doc.splitTextToSize("Instrumento estandarizado de cribado y seguimiento sintomático. No constituye ni sustituye una entrevista diagnóstica ni una valoración clínica profesional. " + PFIZER_NOTICE, 180);
  doc.text(disc, 15, y);

  doc.save(`Informe_PHQ9_GAD7_BIVEC_${{new Date().toISOString().slice(0,10)}}.pdf`);
}}

async function exportSingleExcel() {{
  await ensureScript("https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js", () => Boolean(window.XLSX));
  const r = STATE.lastResult;
  const row = {{
    Fecha: new Date().toISOString().slice(0, 10),
    Modalidad: r.mode,
    PHQ9_Total: r.phq9, PHQ9_Banda: r.phq9_band,
    PHQ8_Total: r.phq8, GAD7_Total: r.gad7, GAD7_Banda: r.gad7_band,
    PHQ_ADS_16: r.ads16, PHQ_ADS_15: r.ads15,
    Alerta_Item9: r.item9Alert ? 1 : 0, Impacto_Funcional: r.impVal
  }};
  for (let i = 1; i <= 9; i++) row["PHQ" + i] = STATE.answers["PHQ" + i] ?? null;
  for (let i = 1; i <= 7; i++) row["GAD" + i] = STATE.answers["GAD" + i] ?? null;
  const ws = XLSX.utils.json_to_sheet([row]);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, "PHQ9_GAD7_SPSS");
  XLSX.writeFile(wb, `PHQ9_GAD7_BIVEC_${{new Date().toISOString().slice(0,10)}}.xlsx`);
}}

// PANEL EVALUADOR (?panel=CODE#key=...)
async function loadEvaluatorPanel() {{
  document.getElementById("viewStart").classList.add("hidden");
  document.getElementById("viewPanel").classList.remove("hidden");
  const sess = localStorage.getItem("bivec:session");
  const auth = STATE.panelKey ? ("Bearer " + STATE.panelKey) : (sess ? ("Bearer " + sess) : "");
  const r = await fetch(`${{API}}/api/studies/${{encodeURIComponent(STATE.panelCode)}}/summary`, {{
    headers: auth ? {{ Authorization: auth }} : {{}}
  }});
  const d = await r.json().catch(() => ({{}}));
  if (!r.ok || !d.ok) {{
    document.getElementById("panelTitle").textContent = "Acceso no autorizado o estudio no encontrado";
    document.getElementById("panelSub").textContent = d.error || "Abre este estudio desde tu BIVEC Suite.";
    return;
  }}
  STATE.panelData = d;
  const st = d.study;
  document.getElementById("panelInstBadge").textContent = (st.instrument_id || "phq-gad-es-1.0").toUpperCase();
  document.getElementById("panelTitle").textContent = st.title || st.code;
  document.getElementById("panelSub").textContent = `Código: ${{st.code}} · ${{st.is_open ? "Recolección activa" : "Cerrada"}} · ${{st.show_results ? "Participante ve informe" : "Solo comprobante"}}`;

  const rows = d.recent || [];
  const alertsN = rows.filter(x => (x.validity_flags & 16)).length;
  document.getElementById("panelKpis").innerHTML = `
    <div class="kpi"><div class="kpi-lbl">Respuestas</div><div class="kpi-val">${{d.kpi.total_n}}</div></div>
    <div class="kpi"><div class="kpi-lbl">Válidas</div><div class="kpi-val" style="color:var(--ok);">${{d.kpi.valid_n}}</div></div>
    <div class="kpi"><div class="kpi-lbl">Alertas Ítem 9 ≥ 1</div><div class="kpi-val" style="color:${{alertsN?"var(--err)":"var(--muted)"}};">${{alertsN}}</div></div>
  `;
  document.getElementById("panelRowsBody").innerHTML = rows.length ? rows.map(x => {{
    const p = x.t_n >= 0 ? (x.t_n / 10) : null;
    const g = x.t_e >= 0 ? (x.t_e / 10) : null;
    const a = x.t_o >= 0 ? (x.t_o / 10) : null;
    const hasI9 = Boolean(x.validity_flags & 16);
    const dt = new Date((x.created_at || 0) * 1000).toLocaleDateString("es-ES");
    return `<tr>
      <td><strong>${{x.participant_code || ("ID-" + x.id)}}</strong></td>
      <td>${{dt}}</td>
      <td>${{p !== null ? fmtEs(p, p%1?1:0) : "-"}}</td>
      <td>${{g !== null ? fmtEs(g, g%1?1:0) : "-"}}</td>
      <td>${{a !== null ? fmtEs(a, a%1?1:0) : "-"}}</td>
      <td>${{hasI9 ? '<span class="badge-i9">Alerta Ítem 9</span>' : (x.normative_tier === "quarantine" ? "Revisar" : "OK")}}</td>
      <td><button type="button" class="btn btn-sec btn-sm" onclick="openProtoPdf(${{x.id}})">PDF</button></td>
    </tr>`;
  }}).join("") : `<tr><td colspan="7" style="color:var(--muted);text-align:center;padding:1.5rem;">Aún no hay respuestas registradas. Copia el enlace para enviar la evaluación.</td></tr>`;
}}

function copyParticipantLink() {{
  const url = `${{location.origin}}/test-phq-gad-es/?estudio=${{encodeURIComponent(STATE.panelCode)}}`;
  navigator.clipboard?.writeText(url);
  toast("Enlace de participante copiado");
}}

async function openProtoPdf(protoId) {{
  const sess = localStorage.getItem("bivec:session");
  const auth = STATE.panelKey ? ("Bearer " + STATE.panelKey) : (sess ? ("Bearer " + sess) : "");
  const r = await fetch(`${{API}}/api/studies/${{encodeURIComponent(STATE.panelCode)}}/protocols/${{protoId}}`, {{ headers: {{ Authorization: auth }} }});
  const d = await r.json().catch(() => ({{}}));
  if (!d.ok || !d.protocol) return toast("No se pudo abrir el protocolo");
  const resp17 = String(d.protocol.responses_120 || "-----------------");
  const p = ch => (ch >= "0" && ch <= "3") ? Number(ch) : null;
  const iv = d.study.instrument_id || "phq-gad-es-1.0";
  const m = instVersionToMode(iv);
  const phqV = m === "gad7" ? null : resp17.slice(0, m === "phq8" ? 8 : 9).split("").map(p);
  const gadV = m === "phq9" ? null : resp17.slice(9, 16).split("").map(p);
  const sc = scorePhqGad(phqV, gadV, m === "combined" ? "phq9_gad7" : (m === "phq8" ? "phq8_gad7" : m));
  sc.participant_code = d.protocol.participant_code || ("ID-" + protoId);
  await downloadClinicalPdf(sc);
}}

async function exportStudyExcel() {{
  await ensureScript("https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js", () => Boolean(window.XLSX));
  const sess = localStorage.getItem("bivec:session");
  const auth = STATE.panelKey ? ("Bearer " + STATE.panelKey) : (sess ? ("Bearer " + sess) : "");
  const r = await fetch(`${{API}}/api/studies/${{encodeURIComponent(STATE.panelCode)}}/export`, {{ headers: {{ Authorization: auth }} }});
  const d = await r.json().catch(() => ({{}}));
  if (!d.ok) return toast("No se pudo exportar");
  const rows = (d.rows || []).map(x => {{
    const s = String(x.responses_120 || "-----------------");
    const out = {{
      ID: x.id, Codigo: x.participant_code, Fecha: new Date((x.created_at||0)*1000).toISOString().slice(0,10),
      Edad: x.age_yr, Sexo: x.sex_code, Pais: x.country_iso,
      PHQ_Total: x.t_n >= 0 ? x.t_n/10 : null, GAD7_Total: x.t_e >= 0 ? x.t_e/10 : null,
      PHQ_ADS: x.t_o >= 0 ? x.t_o/10 : null, Item9_Val: x.t_a >= 0 ? x.t_a : null,
      Alerta_Item9: (x.validity_flags & 16) ? 1 : 0, Impacto_Funcional: x.t_c >= 0 ? x.t_c : null,
      Validez_Nivel: x.normative_tier, Flags: (x.reasons || []).join("; ")
    }};
    for (let i=0; i<9; i++) out["PHQ"+(i+1)] = s[i] >= "0" && s[i] <= "3" ? Number(s[i]) : null;
    for (let i=0; i<7; i++) out["GAD"+(i+1)] = s[9+i] >= "0" && s[9+i] <= "3" ? Number(s[9+i]) : null;
    return out;
  }});
  const ws = XLSX.utils.json_to_sheet(rows);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, "Base_PHQ_GAD_SPSS");
  XLSX.writeFile(wb, `BIVEC_${{STATE.panelCode}}_SPSS.xlsx`);
}}

// Boot
(async function init() {{
  if (localStorage.getItem("bivec:session")) {{
    const b = document.getElementById("navSuiteBtn");
    if (b) b.textContent = "Mi Suite";
  }}
  // Zero-PII Cloudflare geo detection for automatic Crisis Helpline country
  fetch(API + "/api/geo").then(r => r.json()).then(d => {{
    if (d && d.country_iso) STATE.countryIso = d.country_iso;
  }}).catch(() => {{}});

  const qs = new URLSearchParams(location.search);
  const hash = new URLSearchParams(location.hash.replace(/^#/, ""));
  const modeParam = qs.get("mode");
  if (["combined","phq9","gad7","phq8"].includes(modeParam)) selectMode(modeParam);
  STATE.applyHere = qs.get("applyHere") === "1";

  if (qs.get("panel")) {{
    STATE.panelCode = qs.get("panel");
    STATE.panelKey = hash.get("key") || qs.get("key") || null;
    await loadEvaluatorPanel();
    return;
  }}

  if (qs.get("estudio")) {{
    STATE.studyCode = qs.get("estudio");
    document.getElementById("participantMetaWrap").classList.remove("hidden");
    try {{
      const r = await fetch(`${{API}}/api/studies/${{encodeURIComponent(STATE.studyCode)}}/meta`);
      const m = await r.json();
      if (m && m.found) {{
        STATE.studyMeta = m;
        selectMode(instVersionToMode(m.instrument_id || "phq-gad-es-1.0"));
        document.getElementById("modePickerWrap").classList.add("hidden");
        document.getElementById("studyBanner").classList.remove("hidden");
        document.getElementById("studyTitleLbl").textContent = m.title || m.code;
        document.getElementById("studyMetaLbl").textContent = (m.institution ? m.institution + " · " : "") + (m.is_open ? "Evaluación activa" : "Evaluación cerrada");
        if (!m.is_open) {{
          document.querySelector("#viewStart .btn").disabled = true;
          document.querySelector("#viewStart .btn").textContent = "Recolección cerrada";
        }} else if (STATE.applyHere) {{
          startAssessment();
        }}
      }}
    }} catch (e) {{}}
  }}
}})();
</script>
</body>
</html>
'''
    APP_DIR.mkdir(parents=True, exist_ok=True)
    (APP_DIR / "index.html").write_text(html, encoding="utf-8")
    print(f"[OK] Built {APP_DIR / 'index.html'} ({len(html):,} bytes)")


def main() -> None:
    copy_deliverables()
    build_webapp()


if __name__ == "__main__":
    main()
