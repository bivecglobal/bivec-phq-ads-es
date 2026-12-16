import os
"""
Generador de las 3 Páginas Pilar SEO / GEO / Google Scholar del Manual #2 (BIVEC Open Lab)
1. scratch/bivec_portal/phq-gad/index.html  (Hub unificado Manual #2 + Descargas + 5 figuras + APA 7)
2. scratch/bivec_portal/phq-9/index.html    (Página pilar PHQ-9 Depresión + PHQ-8 + Ítem 9 + Excel/SPSS)
3. scratch/bivec_portal/gad-7/index.html    (Página pilar GAD-7 Ansiedad + RCI + PROMIS + Excel/SPSS)

Cohesión visual 1:1 con somosbivec.com/big-five/ y somosbivec.com/evaluacion/.
100 % cifras desde psychometric_results.lock.json. Cero guiones largos, cero emojis.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTAL = Path(os.environ.get("BIVEC_PORTAL_DIR", "./build/portal_out"))
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
LOCK = json.loads((ROOT / "build" / "psychometric_results.lock.json").read_text(encoding="utf-8"))


def fnum(v: float | int, dec: int = 1) -> str:
    if dec == 0:
        return f"{int(round(float(v))):,}".replace(",", ".")
    return f"{float(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


SHARED_CSS = """
  <style>
    @font-face { font-family:"InterFallback"; src:local("Arial"); size-adjust:107%; ascent-override:90%; descent-override:22%; line-gap-override:0%; }
    :root {
      --bg:#FFFFFF; --subtle:#F8FAFC; --ink:#0F172A; --muted:#475569; --muted-2:#64748B;
      --line:#E2E8F0; --line-strong:#CBD5E1; --brand:#142B47; --brand-h:#0D1E33; --brand-soft:#F1F5F9;
      --teal:#0F766E; --teal-soft:#F0FDFA; --err:#991B1B; --err-soft:#FEF2F2;
      --font:"Inter","InterFallback",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
      --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
    }
    *, *::before, *::after { box-sizing:border-box; -webkit-tap-highlight-color:transparent !important; }
    *:focus:not(:focus-visible) { outline:none !important; }
    *:focus-visible { outline:2px solid var(--brand); outline-offset:2px; }
    html { scroll-behavior:smooth; }
    body { margin:0; font-family:var(--font); background:var(--bg); color:var(--ink); line-height:1.62; -webkit-font-smoothing:antialiased; }
    a { color:inherit; text-decoration:none; }
    button { font-family:inherit; cursor:pointer; touch-action:manipulation; }

    header { position:sticky; top:0; z-index:40; height:60px; padding:0 1.25rem; background:rgba(255,255,255,0.94); backdrop-filter:saturate(180%) blur(12px); border-bottom:1px solid var(--line); }
    .head-in { max-width:1080px; height:100%; margin:0 auto; display:flex; align-items:center; justify-content:space-between; gap:1rem; }
    .brand { display:inline-flex; align-items:center; gap:0.42rem; white-space:nowrap; flex-shrink:0; }
    .brand-parent { font-weight:700; font-size:0.98rem; letter-spacing:-0.025em; color:var(--ink); }
    .brand-arm { font-weight:400; font-size:0.94rem; color:var(--muted-2); letter-spacing:-0.015em; }
    .desk-nav { display:flex; align-items:center; gap:1.45rem; font-size:0.875rem; color:var(--muted); margin-left:auto; margin-right:0.5rem; }
    .desk-nav a { font-weight:500; transition:color 0.14s; white-space:nowrap; }
    .desk-nav a:hover, .desk-nav a.active { color:var(--ink); font-weight:600; }
    .nav-pill { display:inline-flex; align-items:center; justify-content:center; gap:0.35rem; height:36px; padding:0 0.95rem; border-radius:9px; background:#fff; color:var(--brand) !important; border:1px solid var(--line-strong); font-size:0.83rem; font-weight:600; white-space:nowrap; }
    .nav-pill:hover { background:var(--subtle); border-color:var(--brand); }
    .menu-btn { display:none; width:36px; height:36px; padding:0; border-radius:9px; border:1px solid var(--line); background:#fff; color:var(--ink); align-items:center; justify-content:center; }

    main { max-width:980px; margin:0 auto; padding:2.5rem 1.25rem 4.5rem; }
    .crumb { font-size:0.8rem; color:var(--muted-2); margin-bottom:1rem; display:flex; flex-wrap:wrap; gap:0.4rem; }
    .crumb a:hover { color:var(--ink); text-decoration:underline; }
    .eyebrow { display:inline-flex; align-items:center; gap:0.42rem; font-size:0.76rem; font-weight:600; color:var(--teal); background:var(--teal-soft); padding:0.25rem 0.7rem; border-radius:999px; margin-bottom:0.85rem; }
    h1 { font-size:clamp(1.75rem, 3.6vw, 2.45rem); font-weight:700; letter-spacing:-0.03em; line-height:1.15; margin:0 0 0.85rem; max-width:26ch; }
    .lead { font-size:1.02rem; color:var(--muted); max-width:66ch; margin:0 0 1.45rem; }

    .cta-row { display:flex; flex-wrap:wrap; gap:0.65rem; margin-bottom:1.75rem; }
    .btn-primary { display:inline-flex; align-items:center; justify-content:center; gap:0.45rem; height:44px; padding:0 1.25rem; border-radius:10px; background:var(--brand); color:#fff; font-size:0.89rem; font-weight:600; transition:background 0.14s; border:none; }
    .btn-primary:hover { background:var(--brand-h); }
    .btn-secondary { display:inline-flex; align-items:center; justify-content:center; gap:0.45rem; height:44px; padding:0 1.15rem; border-radius:10px; background:#fff; color:var(--ink); border:1px solid var(--line-strong); font-size:0.89rem; font-weight:600; transition:background 0.14s, border-color 0.14s; }
    .btn-secondary:hover { background:var(--subtle); border-color:#94A3B8; }
    .btn-teal { background:var(--teal); color:#fff; border:none; }
    .btn-teal:hover { background:#0D5F59; }

    .stat-strip { display:grid; grid-template-columns:repeat(4, 1fr); gap:0.85rem; margin:1.75rem 0 2.25rem; }
    .stat-card { border:1px solid var(--line); border-radius:14px; padding:1rem 1.1rem; background:var(--subtle); }
    .stat-val { font-size:1.35rem; font-weight:700; color:var(--brand); letter-spacing:-0.02em; }
    .stat-lbl { font-size:0.78rem; color:var(--muted); margin-top:0.2rem; line-height:1.35; }

    section.blk { margin-top:2.75rem; padding-top:2.2rem; border-top:1px solid var(--line); }
    section.blk h2 { font-size:clamp(1.25rem, 2.4vw, 1.58rem); font-weight:700; letter-spacing:-0.025em; margin:0 0 0.65rem; color:var(--ink); }
    section.blk p { font-size:0.95rem; color:var(--muted); max-width:72ch; margin:0 0 1rem; }

    .dl-grid { display:grid; grid-template-columns:repeat(2, 1fr); gap:0.85rem; margin-top:1rem; }
    .dl-card { display:flex; align-items:flex-start; justify-content:space-between; gap:0.9rem; border:1px solid var(--line); border-radius:14px; padding:1rem 1.15rem; background:#fff; transition:border-color 0.14s; }
    .dl-card:hover { border-color:var(--brand); }
    .dl-card strong { display:block; font-size:0.92rem; color:var(--ink); margin-bottom:0.2rem; }
    .dl-card span { display:block; font-size:0.8rem; color:var(--muted); line-height:1.45; }
    .dl-tag { flex-shrink:0; font-family:var(--mono); font-size:0.72rem; font-weight:700; padding:0.25rem 0.55rem; border-radius:7px; background:var(--brand-soft); color:var(--brand); }

    .tbl-wrap { overflow-x:auto; border:1px solid var(--line); border-radius:14px; margin:1rem 0; }
    table.data-tbl { width:100%; border-collapse:collapse; font-size:0.85rem; }
    table.data-tbl th, table.data-tbl td { padding:0.65rem 0.85rem; border-bottom:1px solid var(--line); text-align:left; }
    table.data-tbl th { background:var(--subtle); font-size:0.75rem; text-transform:uppercase; letter-spacing:0.03em; color:var(--muted-2); font-weight:600; }
    table.data-tbl tr:last-child td { border-bottom:none; }

    .fig-grid { display:grid; grid-template-columns:repeat(2, 1fr); gap:1rem; margin-top:1rem; }
    .fig-card { border:1px solid var(--line); border-radius:14px; overflow:hidden; background:#fff; cursor:zoom-in; transition:border-color 0.14s; }
    .fig-card:hover { border-color:var(--brand); }
    .fig-card img { display:block; width:100%; height:auto; background:#fff; padding:0.65rem; }
    .fig-cap { padding:0.75rem 1rem; border-top:1px solid var(--line); background:var(--subtle); font-size:0.81rem; color:var(--muted); }
    .fig-cap strong { color:var(--ink); display:block; margin-bottom:0.15rem; }

    .cite-box { background:var(--subtle); border:1px solid var(--line); border-radius:14px; padding:1.15rem 1.25rem; font-size:0.87rem; color:var(--ink); line-height:1.6; }
    .ymyl-box { background:var(--err-soft); border:1px solid #FECACA; border-left:4px solid var(--err); border-radius:12px; padding:1rem 1.15rem; font-size:0.85rem; color:#7F1D1D; margin-top:1.5rem; }
    .author-box { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:1rem; border:1px solid var(--line); border-radius:14px; padding:1.1rem 1.25rem; background:var(--subtle); margin-top:2rem; font-size:0.85rem; color:var(--muted); }
    .author-box strong { color:var(--ink); }

    .faq-list { border-top:1px solid var(--line); margin-top:1rem; }
    .faq-item { border-bottom:1px solid var(--line); }
    .faq-item summary { cursor:pointer; list-style:none; padding:1.05rem 0; display:flex; align-items:center; justify-content:space-between; gap:1rem; font-weight:600; font-size:0.95rem; color:var(--ink); }
    .faq-item summary::after { content:"+"; font-size:1.15rem; color:var(--muted-2); }
    .faq-item[open] summary::after { content:"−"; color:var(--ink); }
    .faq-body { padding:0 0 1.05rem; font-size:0.9rem; color:var(--muted); max-width:70ch; }

    .lightbox { position:fixed; inset:0; background:rgba(15,23,42,0.88); z-index:90; display:none; align-items:center; justify-content:center; padding:1.25rem; }
    .lightbox.open { display:flex; }
    .lightbox-in { max-width:1050px; width:100%; background:#fff; border-radius:14px; overflow:hidden; }
    .lightbox-bar { display:flex; justify-content:space-between; align-items:center; padding:0.75rem 1rem; border-bottom:1px solid var(--line); font-size:0.85rem; font-weight:600; }
    .lightbox-img { display:block; width:100%; max-height:78vh; object-fit:contain; padding:0.75rem; background:#fff; }

    .site-footer { border-top:1px solid var(--line); background:#fff; padding:2.5rem 1.25rem 2rem; font-size:0.83rem; color:var(--muted); }
    .foot-in { max-width:1080px; margin:0 auto; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.75rem; }
    .toast { position:fixed; bottom:1.25rem; left:50%; transform:translateX(-50%); background:#0F172A; color:#fff; padding:0.6rem 1.05rem; border-radius:999px; font-size:0.82rem; z-index:99; display:none; }
    .toast.show { display:block; }

    @media (max-width:780px) {
      .desk-nav { display:none; }
      .stat-strip { grid-template-columns:repeat(2, 1fr); }
      .dl-grid, .fig-grid { grid-template-columns:1fr; }
      main { padding:1.75rem 1rem 3.5rem; }
    }
  </style>
"""

SHARED_HEADER = """
<header>
  <div class="head-in">
    <a class="brand" href="../" aria-label="BIVEC Open Lab, inicio">
      <span class="brand-parent">BIVEC</span>
      <span class="brand-arm">Open Lab</span>
    </a>
    <nav class="desk-nav" aria-label="Navegación principal">
      <a class="active" href="../evaluacion/">Tests</a>
      <a href="../colaborar/">Colaborar</a>
      <a href="../impacto/">Impacto</a>
      <a href="../nosotros/">Nosotros</a>
      <a href="../privacidad/">Privacidad</a>
    </nav>
    <a id="navAccountBtn" class="nav-pill" href="../app/">Mi cuenta</a>
  </div>
</header>
"""

SHARED_SCRIPTS = """
<div id="toast" class="toast" role="status" aria-live="polite"></div>
<script>
const API = "https://api.somosbivec.com";
if (localStorage.getItem("bivec:session")) {
  const b = document.getElementById("navAccountBtn");
  if (b) b.textContent = "Mi Suite";
}
function trackDl(slug) {
  try {
    navigator.sendBeacon ? navigator.sendBeacon(API + "/api/downloads/hit", JSON.stringify({ slug }))
      : fetch(API + "/api/downloads/hit", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ slug }), keepalive: true }).catch(() => {});
  } catch (e) {}
}
function copyText(id, msg) {
  const el = document.getElementById(id);
  if (!el) return;
  navigator.clipboard?.writeText(el.innerText.trim());
  const t = document.getElementById("toast");
  t.textContent = msg || "Copiado al portapapeles";
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 2400);
}
</script>
"""


def build_hub_phq_gad() -> None:
    pt = LOCK["pool_totals"]
    rel = LOCK["reliability"]
    bf16 = LOCK["cfa_models"]["phq_ads16_bifactor_rodriguez"]
    rci = LOCK["rci_and_precision"]
    i9 = LOCK["item9_audit"]

    files = [
        ("Manual Técnico Completo PDF (24 págs.)", "Estandarización en español (N = 8.370), AFC bifactorial, red de síntomas puente, TRI-MRG, baremos, PROMIS/BDI-II, RCI y plantilla APA 7.", "PDF", "../test-phq-gad-es/archivos/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf", "phq-gad-manual-pdf"),
        ("Plantilla Excel Automatizada sin Macros (v1.0)", "5 hojas protegidas: informe individual con seguimiento T1 a T2 (RCI automático), alerta Ítem 9 y hoja grupal de 300 filas lista para SPSS.", "XLSX", "../test-phq-gad-es/archivos/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx", "phq-gad-excel-auto"),
        ("Libro Maestro de Baremos, PROMIS y RCI", "Percentiles hispanos (adultos y universitarios), equivalencia PROMIS T y BDI-II, CSEM TRI y curva de discapacidad DPQ100.", "XLSX", "../test-phq-gad-es/archivos/BIVEC_PHQ9_GAD7_Baremos_y_RCI_v1.0.xlsx", "phq-gad-baremos-xlsx"),
        ("Sintaxis Oficial para IBM SPSS (.sps)", "Valida rangos, prorratea omisiones sin imputar Ítem 9, clasifica gravedad PHQ-9, PHQ-8, GAD-7 y PHQ-ADS y calcula RCI longitudinal.", "SPS", "../test-phq-gad-es/archivos/sintaxis_PHQ9_GAD7_PHQADS_SPSS.sps", "phq-gad-spss-sps"),
        ("Script Reproducible en R (.R)", "Calificador en R base sin dependencias frágiles, idéntico punto a punto al manual y al motor web.", "R", "../test-phq-gad-es/archivos/script_PHQ9_GAD7_PHQADS_R.R", "phq-gad-r-script"),
        ("Script y CLI en Python (.py)", "Módulo y herramienta por lotes en Python 3 con autoverificación determinista.", "PY", "../test-phq-gad-es/archivos/script_PHQ9_GAD7_PHQADS_Python.py", "phq-gad-python-script"),
        ("Anexo 1: Cuadernillo Imprimible PHQ-9 y GAD-7", "Dos páginas A4 listas para imprimir con redacción oficial íntegra, pregunta de impacto funcional y nota legal Pfizer.", "PDF", "../test-phq-gad-es/archivos/Anexo1_Cuadernillo_PHQ9_GAD7_Imprimible.pdf", "phq-gad-anexo1-cuadernillo"),
        ("Anexo 2: Hoja Rápida de Baremos y Seguimiento RCI", "Una página A4 de escritorio clínico con tabla de conversión, umbrales RCI 95 % y registro longitudinal T1 a T6.", "PDF", "../test-phq-gad-es/archivos/Anexo2_Hoja_Perfil_Baremos_y_RCI.pdf", "phq-gad-anexo2-baremos"),
        ("Anexo 3: Consentimiento CEI/CEISH y Protocolo Crisis", "Modelo ético editable para tesis y directorio verificado de líneas gratuitas de prevención del suicidio en 10 países (2026).", "PDF", "../test-phq-gad-es/archivos/Anexo3_Consentimiento_CEISH_y_Protocolo_Crisis.pdf", "phq-gad-anexo3-consentimiento"),
        ("BIVEC Open Norms Spec (JSON legible por máquina)", "Tablas normativas completas, parámetros TRI-MRG, curva DPQ100 y clave de corrección abiertas bajo CC BY-SA 4.0.", "JSON", "../test-phq-gad-es/archivos/open_norms/bivec_phq9_gad7_open_norms_es.json", "phq-gad-open-norms-json"),
    ]
    dl_cards = "\n".join(
        f'<a class="dl-card" href="{href}" download onclick="trackDl(\'{slug}\')"><div><strong>{title}</strong><span>{desc}</span></div><span class="dl-tag">{tag}</span></a>'
        for title, desc, tag, href, slug in files
    )

    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Manual PHQ-9 y GAD-7 en Español: Baremos, Excel y SPSS | BIVEC</title>
  <meta name="description" content="Descarga gratis el Manual Técnico Unificado de PHQ-9, PHQ-8, GAD-7 y PHQ-ADS en español (N = 8.370): baremos hispanos, Excel automatizado, sintaxis SPSS, R, Python y seguimiento RCI.">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="https://somosbivec.com/phq-gad/">
  <link rel="alternate" hreflang="es" href="https://somosbivec.com/phq-gad/">
  <link rel="alternate" hreflang="x-default" href="https://somosbivec.com/phq-gad/">
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" media="print" onload="this.media='all'">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"></noscript>
  <meta property="og:type" content="article">
  <meta property="og:locale" content="es_ES">
  <meta property="og:site_name" content="BIVEC Open Lab">
  <meta property="og:title" content="PHQ-9 y GAD-7 en Español: Manual Técnico, Baremos, Excel y SPSS">
  <meta property="og:description" content="Paquete técnico abierto para clínica, tesis e investigación (N = 8.370 en español): manual PDF, anexos imprimibles, Excel sin macros, sintaxis SPSS, R, Python y test web.">
  <meta property="og:url" content="https://somosbivec.com/phq-gad/">
  <meta property="og:image" content="https://somosbivec.com/phq-gad/img/fig2_red_sintomas_puente.png">
  <meta name="twitter:card" content="summary_large_image">
  <!-- Highwire Press Metadata for Google Scholar Indexing -->
  <meta name="citation_title" content="{SPEC['title_public_es']}">
  <meta name="citation_author" content="Imbaquingo Castro, Jaime Alexander">
  <meta name="citation_publication_date" content="2026/12/14">
  <meta name="citation_technical_report_institution" content="BIVEC Open Lab">
  <meta name="citation_language" content="es">
  <meta name="citation_pdf_url" content="https://somosbivec.com/test-phq-gad-es/archivos/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": "MedicalWebPage",
        "@id": "https://somosbivec.com/phq-gad/#webpage",
        "name": "{SPEC['title_public_es']}",
        "url": "https://somosbivec.com/phq-gad/",
        "inLanguage": "es",
        "datePublished": "2026-12-14",
        "dateModified": "2026-12-14",
        "author": {{ "@type": "Person", "name": "Jaime Alexander Imbaquingo Castro", "sameAs": "https://orcid.org/0009-0001-3526-946X" }},
        "publisher": {{ "@type": "ResearchOrganization", "name": "BIVEC Open Lab", "url": "https://somosbivec.com/" }}
      }},
      {{
        "@type": "ScholarlyArticle",
        "headline": "{SPEC['title_public_es']}",
        "author": {{ "@type": "Person", "name": "Jaime Alexander Imbaquingo Castro", "sameAs": "https://orcid.org/0009-0001-3526-946X" }},
        "publisher": {{ "@type": "Organization", "name": "BIVEC Open Lab" }},
        "datePublished": "2026-12-14",
        "inLanguage": "es",
        "isAccessibleForFree": true,
        "license": "https://creativecommons.org/licenses/by-sa/4.0/"
      }},
      {{
        "@type": "Dataset",
        "name": "Baremos Hispanos y Paquete Reproducible PHQ-9, GAD-7 y PHQ-ADS (BIVEC v1.0)",
        "description": "Baremos estratificados en español (N = 8.370), tablas PROMIS/BDI-II, parámetros TRI-MRG, Excel automatizado, sintaxis SPSS y scripts R/Python.",
        "url": "https://somosbivec.com/phq-gad/",
        "license": "https://creativecommons.org/licenses/by-sa/4.0/",
        "creator": {{ "@type": "Person", "name": "Jaime Alexander Imbaquingo Castro", "sameAs": "https://orcid.org/0009-0001-3526-946X" }}
      }},
      {{
        "@type": "FAQPage",
        "mainEntity": [
          {{ "@type": "Question", "name": "¿Cuándo usar PHQ-9 y cuándo conviene aplicar PHQ-8?", "acceptedAnswer": {{ "@type": "Answer", "text": "Use PHQ-9 en consulta clínica o programas con respuesta inmediata ante alertas del ítem 9. Use PHQ-8 (sin el ítem 9) en tesis o encuestas masivas en línea sin supervisión clínica directa; ambas versiones tienen una equivalencia diagnóstica de r = 0,996." }} }},
          {{ "@type": "Question", "name": "¿Cuántos puntos debe cambiar el PHQ-9 o el GAD-7 para confirmar mejoría real?", "acceptedAnswer": {{ "@type": "Answer", "text": "Bajo el Índice de Cambio Confiable (RCI al 95 % conservador con estabilidad temporal), se requiere una variación de al menos 7 puntos en PHQ-9 (6 usando omega interno), 6 puntos en GAD-7 (5 con omega interno) y 12 puntos en PHQ-ADS-16." }} }},
          {{ "@type": "Question", "name": "¿Es legal anexar el cuadernillo y los baremos en una tesis universitaria?", "acceptedAnswer": {{ "@type": "Answer", "text": "Sí. Pfizer Inc. liberó PHQ-9, PHQ-8 y GAD-7 sin permiso ni regalías el 21 de julio de 2010. El manual, anexos y baremos de BIVEC Open Lab se publican bajo licencia CC BY-SA 4.0 con autorización expresa para tesis y repositorios DSpace citando la fuente." }} }}
        ]
      }}
    ]
  }}
  </script>
  {SHARED_CSS}
</head>
<body>
{SHARED_HEADER}
<main>
  <nav class="crumb" aria-label="Ruta"><a href="../">Inicio</a><span>/</span><a href="../evaluacion/">Tests</a><span>/</span><span>Manual PHQ-9 y GAD-7</span></nav>
  <span class="eyebrow">Manual Técnico #2 · BIVEC-MT-02 · v1.0 (2026)</span>
  <h1>PHQ-9 y GAD-7 en Español: Manual Técnico, Baremos, Excel y SPSS</h1>
  <p class="lead">Documentación unificada y paquete reproducible abierto para cribado de depresión (PHQ-9 y PHQ-8), ansiedad (GAD-7) y carga combinada (PHQ-ADS) en clínica, tesis universitarias, atención primaria y salud laboral.</p>

  <div class="cta-row">
    <a class="btn-primary" href="../test-phq-gad-es/">Aplicar PHQ-9 + GAD-7 gratis</a>
    <a class="btn-secondary" href="../test-phq-gad-es/archivos/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf" download onclick="trackDl('phq-gad-manual-pdf')">Descargar Manual PDF (24 págs.)</a>
    <a class="btn-secondary" href="../phq-9/">Guía PHQ-9</a>
    <a class="btn-secondary" href="../gad-7/">Guía GAD-7</a>
  </div>

  <div class="stat-strip">
    <div class="stat-card"><div class="stat-val">{fnum(pt["total_native_spanish_strict"], 0)}</div><div class="stat-lbl">Protocolos en español estricto ({fnum(pt["total_hispanic_extended"], 0)} hispanos ext.)</div></div>
    <div class="stat-card"><div class="stat-val">{fnum(rel["phq9_es"]["omega_ordinal"], 3)} / {fnum(rel["gad7_es"]["omega_ordinal"], 3)}</div><div class="stat-lbl">Fiabilidad ordinal (ω) en PHQ-9 y GAD-7</div></div>
    <div class="stat-card"><div class="stat-val">ωH {fnum(bf16["omega_H"], 3)}</div><div class="stat-lbl">Modelo bifactorial PHQ-ADS-16 (ECV {fnum(bf16["ECV"], 3)})</div></div>
    <div class="stat-card"><div class="stat-val" style="color:var(--err);">{fnum(i9["pct_of_item9_cases_under_phq8_lt10_es"], 1)} %</div><div class="stat-lbl">Alertas Ítem 9 ≥ 1 en personas con PHQ-8 menor que 10</div></div>
  </div>

  <section class="blk" id="descargas">
    <h2>Descarga directa del paquete oficial v1.0</h2>
    <p>Todos los archivos son gratuitos, sin registro ni macros de VBA, y comparten paridad matemática verificada con cero discrepancia (19/19 vectores de prueba y 1.000 simulaciones con omisiones).</p>
    <div class="dl-grid">
      {dl_cards}
    </div>
  </section>

  <section class="blk" id="hallazgos">
    <h2>Evidencia empírica y figuras del manual</h2>
    <p>Haz clic en cualquier figura para ampliarla en pantalla completa. Todos los análisis proceden de cinco cohortes abiertas en español estricto (Colombia, México y CDC NHIS/NHANES en español).</p>
    <div class="fig-grid">
      <div class="fig-card" onclick="openLightbox('img/fig1_distribuciones_y_cortes.png', 'Distribuciones clínicas: Adultos generales vs. Universitarios')">
        <img src="img/fig1_distribuciones_y_cortes.png" alt="Distribución por bandas de gravedad clínica de PHQ-9 y GAD-7 en adultos generales y universitarios hispanohablantes" loading="lazy">
        <div class="fig-cap"><strong>1. Baremos estratificados</strong>Por qué adultos comunitarios y universitarios exigen percentiles separados.</div>
      </div>
      <div class="fig-card" onclick="openLightbox('img/fig2_red_sintomas_puente.png', 'Red de síntomas puente PHQ-9 x GAD-7 (EBICglasso, n = 5.027)')">
        <img src="img/fig2_red_sintomas_puente.png" alt="Red psicométrica regularizada EBICglasso mostrando síntomas puente entre depresión PHQ-9 y ansiedad GAD-7" loading="lazy">
        <div class="fig-cap"><strong>2. Red de síntomas puente</strong>PHQ8 (psicomotor), PHQ2 (ánimo), GAD7 (miedo) y GAD5 (inquietud) enlazan ambas escalas.</div>
      </div>
      <div class="fig-card" onclick="openLightbox('img/fig3_irt_precision_y_csem.png', 'Curvas de precisión TRI-MRG (Samejima) y error condicional CSEM')">
        <img src="img/fig3_irt_precision_y_csem.png" alt="Curvas de fiabilidad condicional en Teoría de Respuesta al Ítem TRI-MRG y CSEM para PHQ-9 y GAD-7" loading="lazy">
        <div class="fig-cap"><strong>3. Precisión TRI-MRG y efecto suelo</strong>Alta precisión entre 10 y 18 puntos; baja discriminación en el suelo asintomático (0 a 4).</div>
      </div>
      <div class="fig-card" onclick="openLightbox('img/fig4_item9_y_discapacidad_dpq100.png', 'Auditoría Ítem 9 por banda PHQ-8 y curva de discapacidad DPQ100')">
        <img src="img/fig4_item9_y_discapacidad_dpq100.png" alt="Prevalencia del ítem 9 según PHQ-8 y curva logística de deterioro funcional real NHANES DPQ100" loading="lazy">
        <div class="fig-cap"><strong>4. Seguridad Ítem 9 y deterioro real</strong>El 29,5 % de alertas Ítem 9 ocurre bajo PHQ-8 &lt; 10; el deterioro severo alcanza 50 % cerca de PHQ-9 = 18,7.</div>
      </div>
    </div>
  </section>

  <section class="blk" id="citar">
    <h2>Citación oficial (APA 7) y párrafo listo para tesis</h2>
    <div class="cite-box" id="apaCiteTxt">
      Imbaquingo Castro, J. A. (2026). <em>PHQ-9 y GAD-7 en Español: Manual Técnico Unificado, Baremos Hispanos, Equivalencia Internacional y Seguimiento Clínico (con Escala Combinada PHQ-ADS)</em> (Versión 1.0). BIVEC Open Lab. https://somosbivec.com/phq-gad/
    </div>
    <div style="margin-top:0.65rem;display:flex;gap:0.55rem;flex-wrap:wrap;">
      <button type="button" class="btn-secondary" style="height:38px;font-size:0.82rem;" onclick="copyText('apaCiteTxt', 'Cita APA 7 copiada')">Copiar cita APA 7</button>
    </div>
    <p style="margin-top:1.1rem;font-size:0.86rem;">Recuerda citar conjuntamente los artículos originales: Kroenke et al. (2001) para PHQ-9, Kroenke et al. (2009) para PHQ-8, Spitzer et al. (2006) para GAD-7 y Kroenke et al. (2016) para PHQ-ADS.</p>
  </section>

  <section class="blk" id="faq">
    <h2>Preguntas frecuentes</h2>
    <div class="faq-list">
      <details class="faq-item"><summary>¿Cuándo debo aplicar PHQ-9 y cuándo conviene elegir PHQ-8?</summary><div class="faq-body">Aplica PHQ-9 en consulta clínica o servicios con capacidad de respuesta inmediata ante el ítem 9 (ideación de muerte o autolesión). En tesis y encuestas masivas en línea sin guardia clínica en vivo, utiliza PHQ-8 (omite el ítem 9) junto con el directorio de líneas de ayuda: su equivalencia diagnóstica es r = 0,996.</div></details>
      <details class="faq-item"><summary>¿Cuántos puntos de cambio confirman mejoría real entre sesiones?</summary><div class="faq-body">Usando el Índice de Cambio Confiable (RCI al 95 % conservador con estabilidad temporal), se requieren al menos {rci["phq9_adults_gen"]["rci95_rtt_int"]} puntos en PHQ-9 ({rci["phq9_adults_gen"]["rci95_omega_int"]} con omega interno), {rci["gad7_adults_gen"]["rci95_rtt_int"]} puntos en GAD-7 ({rci["gad7_adults_gen"]["rci95_omega_int"]} con omega interno) y {rci["phq_ads16_paired"]["rci95_rtt_int"]} puntos en PHQ-ADS-16.</div></details>
      <details class="faq-item"><summary>¿Puedo usar PHQ-9 o GAD-7 por separado en BIVEC Suite para combinarlos con otro test?</summary><div class="faq-body">Sí. Aunque el manual unifica ambos instrumentos bajo una sola referencia citable, en la aplicación web y en BIVEC Suite funcionan de manera atómica (solo PHQ-9, solo GAD-7, PHQ-9 + GAD-7 o PHQ-8 + GAD-7).</div></details>
    </div>
  </section>

  <div class="ymyl-box">
    <strong>Alcance clínico y legal:</strong> PHQ-9, PHQ-8 y GAD-7 son escalas de cribado y seguimiento sintomático, no diagnósticas. {SPEC["legal"]["verbatim_pfizer_notice"]}
  </div>

  <div class="author-box">
    <div><strong>Autoría técnica y verificación:</strong> Jaime Alexander Imbaquingo Castro (ORCID: <a href="https://orcid.org/0009-0001-3526-946X" target="_blank" rel="noopener" style="text-decoration:underline;">0009-0001-3526-946X</a>) · BIVEC Open Lab · Versión 1.0 (diciembre 2026).</div>
    <a class="btn-secondary" style="height:36px;font-size:0.81rem;" href="../nosotros/">Sobre el laboratorio</a>
  </div>
</main>

<div id="lightbox" class="lightbox" onclick="if(event.target===this)closeLightbox()">
  <div class="lightbox-in">
    <div class="lightbox-bar"><span id="lbTitle"></span><button type="button" class="btn-secondary" style="height:32px;padding:0 0.7rem;font-size:0.78rem;" onclick="closeLightbox()">Cerrar</button></div>
    <img id="lbImg" class="lightbox-img" src="" alt="">
  </div>
</div>

<footer class="site-footer">
  <div class="foot-in">
    <span>BIVEC Open Lab · Manual Técnico #2 (CC BY-SA 4.0) · Código MIT</span>
    <span><a href="../evaluacion/">Catálogo</a> · <a href="../phq-9/">PHQ-9</a> · <a href="../gad-7/">GAD-7</a> · <a href="../privacidad/">Privacidad</a></span>
  </div>
</footer>
{SHARED_SCRIPTS}
<script>
function openLightbox(src, title) {{
  document.getElementById("lbImg").src = src;
  document.getElementById("lbImg").alt = title;
  document.getElementById("lbTitle").textContent = title;
  document.getElementById("lightbox").classList.add("open");
}}
function closeLightbox() {{ document.getElementById("lightbox").classList.remove("open"); }}
document.addEventListener("keydown", e => {{ if (e.key === "Escape") closeLightbox(); }});
</script>
</body>
</html>
'''
    dest = PORTAL / "phq-gad"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text(html, encoding="utf-8")
    print(f"[OK] Built {dest / 'index.html'}")


def build_pillar_phq9() -> None:
    ns = LOCK["norms_summary"]["phq9"]
    rel = LOCK["reliability"]["phq9_es"]
    rci = LOCK["rci_and_precision"]["phq9_adults_gen"]
    i9 = LOCK["item9_audit"]

    items_html = "\n".join(
        f'<tr><td><strong>{it["num"]}</strong></td><td>{it["text_es"]}</td><td>{it["dsm5"]}</td></tr>'
        for it in SPEC["phq9"]["items"]
    )

    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Test PHQ-9 en Español: PDF, Puntos de Corte, Excel y SPSS | BIVEC</title>
  <meta name="description" content="Guía completa del Cuestionario PHQ-9 de depresión en español: puntos de corte (0 a 27), baremos adultos y universitarios (N = 6.785), protocolo del ítem 9, PHQ-8, plantilla Excel, sintaxis SPSS y aplicación gratis.">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="https://somosbivec.com/phq-9/">
  <link rel="alternate" hreflang="es" href="https://somosbivec.com/phq-9/">
  <link rel="alternate" hreflang="x-default" href="https://somosbivec.com/phq-9/">
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" media="print" onload="this.media='all'">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"></noscript>
  <meta property="og:type" content="article">
  <meta property="og:locale" content="es_ES">
  <meta property="og:site_name" content="BIVEC Open Lab">
  <meta property="og:title" content="Test PHQ-9 en Español: Puntos de Corte, Baremos, Excel y Sintaxis SPSS">
  <meta property="og:description" content="Aplica el PHQ-9 o PHQ-8 gratis en español y descarga el cuadernillo PDF, plantilla Excel sin macros, sintaxis SPSS y baremos hispanos auditados.">
  <meta property="og:url" content="https://somosbivec.com/phq-9/">
  <meta property="og:image" content="https://somosbivec.com/phq-gad/img/fig4_item9_y_discapacidad_dpq100.png">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": "MedicalWebPage",
        "name": "Test PHQ-9 en Español: Puntos de Corte, Baremos, Excel y SPSS",
        "url": "https://somosbivec.com/phq-9/",
        "inLanguage": "es",
        "datePublished": "2026-12-14",
        "author": {{ "@type": "Person", "name": "Jaime Alexander Imbaquingo Castro", "sameAs": "https://orcid.org/0009-0001-3526-946X" }},
        "publisher": {{ "@type": "Organization", "name": "BIVEC Open Lab", "url": "https://somosbivec.com/" }}
      }},
      {{
        "@type": "FAQPage",
        "mainEntity": [
          {{ "@type": "Question", "name": "¿Cómo se interpreta la puntuación del PHQ-9?", "acceptedAnswer": {{ "@type": "Answer", "text": "La suma de los 9 ítems (0 a 3) va de 0 a 27 puntos: 0 a 4 mínima, 5 a 9 leve, 10 a 14 moderada (punto de corte clínico de cribado), 15 a 19 moderadamente severa y 20 a 27 severa." }} }},
          {{ "@type": "Question", "name": "¿Qué hacer si el ítem 9 es mayor o igual a 1 con un puntaje total bajo?", "acceptedAnswer": {{ "@type": "Answer", "text": "Activar siempre valoración estructurada de riesgo suicida y entregar líneas de crisis. En nuestra auditoría en español (n = 6.785), el 29,5 % de quienes marcaron ítem 9 >= 1 puntuó por debajo de 10 en el resto de la escala." }} }},
          {{ "@type": "Question", "name": "¿Cuál es la diferencia entre PHQ-9 y PHQ-8?", "acceptedAnswer": {{ "@type": "Answer", "text": "El PHQ-8 omite únicamente la pregunta 9 sobre autolesión y mantiene el mismo corte >= 10 (r = 0,996). Se recomienda en tesis y encuestas masivas online sin personal clínico en tiempo real." }} }}
        ]
      }}
    ]
  }}
  </script>
  {SHARED_CSS}
</head>
<body>
{SHARED_HEADER}
<main>
  <nav class="crumb" aria-label="Ruta"><a href="../">Inicio</a><span>/</span><a href="../phq-gad/">Manual PHQ-9 y GAD-7</a><span>/</span><span>PHQ-9</span></nav>
  <span class="eyebrow">Cribado de depresión · Dominio público (Pfizer, 2010)</span>
  <h1>Test PHQ-9 en Español: Puntos de Corte, Baremos, Excel y SPSS</h1>
  <p class="lead">El Cuestionario sobre la Salud del Paciente-9 (PHQ-9; Kroenke et al., 2001) evalúa la frecuencia de los nueve criterios depresivos del DSM durante las últimas dos semanas. Aplícalo gratis online o descarga el cuadernillo PDF, Excel y sintaxis SPSS con baremos hispanos auditados.</p>

  <div class="cta-row">
    <a class="btn-primary" href="../test-phq-gad-es/?mode=phq9">Aplicar solo PHQ-9 (9 ítems)</a>
    <a class="btn-secondary" href="../test-phq-gad-es/?mode=combined">Aplicar PHQ-9 + GAD-7</a>
    <a class="btn-secondary" href="../test-phq-gad-es/?mode=phq8">Modo PHQ-8 (encuestas sin guardia)</a>
    <a class="btn-secondary" href="../phq-gad/#descargas">Descargar PDF, Excel y SPSS</a>
  </div>

  <div class="stat-strip">
    <div class="stat-card"><div class="stat-val">{fnum(rel["omega_ordinal"], 3)}</div><div class="stat-lbl">Fiabilidad ordinal ω (n = {fnum(rel["n"], 0)} español)</div></div>
    <div class="stat-card"><div class="stat-val">≥ 10 pts</div><div class="stat-lbl">Corte clínico de cribado (PROMIS T = 59,9; BDI-II ≈ 21)</div></div>
    <div class="stat-card"><div class="stat-val">{rci["rci95_rtt_int"]} pts</div><div class="stat-lbl">Cambio Confiable RCI 95 % conservador ({rci["rci95_omega_int"]} con ω)</div></div>
    <div class="stat-card"><div class="stat-val" style="color:var(--err);">{fnum(i9["pct_of_item9_cases_under_phq8_lt10_es"], 1)} %</div><div class="stat-lbl">Casos con Ítem 9 ≥ 1 bajo el corte de 10 puntos</div></div>
  </div>

  <section class="blk">
    <h2>Puntos de corte del PHQ-9 y equivalencia internacional</h2>
    <p>Cada reactivo se puntúa de 0 (Ningún día) a 3 (Casi todos los días), sin ítems invertidos. La tabla integra la clasificación clásica, la equivalencia PROMIS y BDI-II (Choi et al., 2014) y los percentiles de nuestra estandarización en español.</p>
    <div class="tbl-wrap">
      <table class="data-tbl">
        <thead><tr><th>Puntuación</th><th>Gravedad</th><th>PROMIS T (ancla BDI-II)</th><th>Conducta técnica recomendada</th></tr></thead>
        <tbody>
          <tr><td><strong>0 a 4</strong></td><td>Mínima o ausente</td><td>37,4 a 50,5</td><td>Sin indicación clínica aislada (salvo Ítem 9 ≥ 1).</td></tr>
          <tr><td><strong>5 a 9</strong></td><td>Leve</td><td>52,5 a 58,6 (5 → BDI-II 10)</td><td>Seguimiento psicoeducativo y reevaluación en 2 a 4 semanas.</td></tr>
          <tr><td><strong>10 a 14</strong></td><td>Moderada (corte ≥ 10)</td><td>59,9 a 64,6 (10 → BDI-II 21)</td><td>Entrevista diagnóstica formal y valoración de intervención clínica.</td></tr>
          <tr><td><strong>15 a 19</strong></td><td>Moderadamente severa</td><td>65,8 a 70,3 (15 → BDI-II 32)</td><td>Atención clínica activa prioritaria y monitoreo quincenal con RCI.</td></tr>
          <tr><td><strong>20 a 27</strong></td><td>Severa</td><td>71,5 a 82,3 (20 → BDI-II 43)</td><td>Valoración especializada inmediata y verificación de seguridad.</td></tr>
        </tbody>
      </table>
    </div>
    <p>En población general adulta en español (n = {fnum(ns["adults_general_es"]["n"], 0)}), la media es {fnum(ns["adults_general_es"]["mean"], 2)} (DE = {fnum(ns["adults_general_es"]["sd"], 2)}) y el {fnum(ns["adults_general_es"]["pct_ge_cutoff"], 1)} % puntúa ≥ 10. En universitarios hispanohablantes (n = {fnum(ns["university_es"]["n"], 0)}), la media asciende a {fnum(ns["university_es"]["mean"], 2)} (DE = {fnum(ns["university_es"]["sd"], 2)}) con {fnum(ns["university_es"]["pct_ge_cutoff"], 1)} % ≥ 10.</p>
  </section>

  <section class="blk">
    <h2>Los 9 ítems oficiales del PHQ-9 (versión panhispánica íntegra)</h2>
    <p>Consigna: <em>{SPEC["response_scale"]["recall_window_es"]}</em></p>
    <div class="tbl-wrap">
      <table class="data-tbl">
        <thead><tr><th>N.º</th><th>Reactivo oficial (Pfizer Inc.)</th><th>Criterio DSM</th></tr></thead>
        <tbody>{items_html}</tbody>
      </table>
    </div>
  </section>

  <section class="blk">
    <h2>Descarga directa: Cuadernillo PDF, Excel y Sintaxis SPSS del PHQ-9</h2>
    <div class="dl-grid">
      <a class="dl-card" href="../test-phq-gad-es/archivos/Anexo1_Cuadernillo_PHQ9_GAD7_Imprimible.pdf" download onclick="trackDl('phq-gad-anexo1-cuadernillo')"><div><strong>Cuadernillo PHQ-9 Imprimible (PDF A4)</strong><span>Listo para consulta o tesis, con pregunta 10 de impacto funcional y nota legal Pfizer.</span></div><span class="dl-tag">PDF</span></a>
      <a class="dl-card" href="../test-phq-gad-es/archivos/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx" download onclick="trackDl('phq-gad-excel-auto')"><div><strong>Plantilla Excel Automatizada PHQ-9 (sin macros)</strong><span>Calcula PHQ-9, PHQ-8, alertas Ítem 9, RCI T1 a T2 y base grupal de 300 filas.</span></div><span class="dl-tag">XLSX</span></a>
      <a class="dl-card" href="../test-phq-gad-es/archivos/sintaxis_PHQ9_GAD7_PHQADS_SPSS.sps" download onclick="trackDl('phq-gad-spss-sps')"><div><strong>Sintaxis SPSS Oficial (.sps)</strong><span>Prorrateo sin imputar Ítem 9, clasificación automática y RCI longitudinal.</span></div><span class="dl-tag">SPSS</span></a>
      <a class="dl-card" href="../test-phq-gad-es/archivos/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf" download onclick="trackDl('phq-gad-manual-pdf')"><div><strong>Manual Técnico Unificado (24 págs.)</strong><span>Baremos completos 0 a 27, TRI-MRG, curva DPQ100 y plantilla APA 7.</span></div><span class="dl-tag">PDF</span></a>
    </div>
  </section>

  <div class="ymyl-box">
    <strong>Protocolo de seguridad (Ítem 9):</strong> Cualquier respuesta ≥ 1 en el noveno ítem requiere valoración clínica directa y líneas gratuitas de crisis (024 en España, 800 911 2000 en México, 171 opción 6 en Ecuador, 106 en Colombia, *4141 en Chile, 135 en Argentina, 113 opción 5 en Perú, 988 en EE. UU.). Este instrumento es de cribado y no sustituye el diagnóstico profesional.
  </div>
</main>
<footer class="site-footer">
  <div class="foot-in">
    <span>BIVEC Open Lab · Manual Técnico #2 v1.0 · Jaime Alexander Imbaquingo Castro</span>
    <span><a href="../phq-gad/">Hub Manual #2</a> · <a href="../gad-7/">Guía GAD-7</a> · <a href="../test-phq-gad-es/">Aplicar Test</a></span>
  </div>
</footer>
{SHARED_SCRIPTS}
</body>
</html>
'''
    dest = PORTAL / "phq-9"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text(html, encoding="utf-8")
    print(f"[OK] Built {dest / 'index.html'}")


def build_pillar_gad7() -> None:
    ns = LOCK["norms_summary"]["gad7"]
    rel = LOCK["reliability"]["gad7_es"]
    rci = LOCK["rci_and_precision"]["gad7_adults_gen"]

    items_html = "\n".join(
        f'<tr><td><strong>{it["num"]}</strong></td><td>{it["text_es"]}</td><td>{it["dsm5"]}</td></tr>'
        for it in SPEC["gad7"]["items"]
    )

    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Test GAD-7 en Español: PDF, Puntos de Corte, Excel y SPSS | BIVEC</title>
  <meta name="description" content="Guía técnica de la escala GAD-7 de ansiedad en español: puntos de corte (0 a 21), baremos adultos y universitarios (n = 6.612), cambio confiable RCI, PROMIS T, plantilla Excel, sintaxis SPSS y aplicación gratis.">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
  <link rel="canonical" href="https://somosbivec.com/gad-7/">
  <link rel="alternate" hreflang="es" href="https://somosbivec.com/gad-7/">
  <link rel="alternate" hreflang="x-default" href="https://somosbivec.com/gad-7/">
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" media="print" onload="this.media='all'">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"></noscript>
  <meta property="og:type" content="article">
  <meta property="og:locale" content="es_ES">
  <meta property="og:site_name" content="BIVEC Open Lab">
  <meta property="og:title" content="Escala GAD-7 de Ansiedad en Español: Baremos, Excel y Sintaxis SPSS">
  <meta property="og:description" content="Aplica gratis la escala GAD-7 en español (7 ítems) y descarga el cuadernillo PDF, plantilla Excel sin macros, sintaxis SPSS y baremos hispanos.">
  <meta property="og:url" content="https://somosbivec.com/gad-7/">
  <meta property="og:image" content="https://somosbivec.com/phq-gad/img/fig1_distribuciones_y_cortes.png">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": "MedicalWebPage",
        "name": "Test GAD-7 en Español: Puntos de Corte, Baremos, Excel y SPSS",
        "url": "https://somosbivec.com/gad-7/",
        "inLanguage": "es",
        "datePublished": "2026-12-14",
        "author": {{ "@type": "Person", "name": "Jaime Alexander Imbaquingo Castro", "sameAs": "https://orcid.org/0009-0001-3526-946X" }},
        "publisher": {{ "@type": "Organization", "name": "BIVEC Open Lab", "url": "https://somosbivec.com/" }}
      }},
      {{
        "@type": "FAQPage",
        "mainEntity": [
          {{ "@type": "Question", "name": "¿Cuáles son los puntos de corte del GAD-7?", "acceptedAnswer": {{ "@type": "Answer", "text": "La escala GAD-7 suma de 0 a 21 puntos: 0 a 4 ansiedad mínima, 5 a 9 leve, 10 a 14 moderada (punto de corte clínico recomendado) y 15 a 21 severa." }} }},
          {{ "@type": "Question", "name": "¿Cuántos puntos de cambio en GAD-7 indican mejoría confiable?", "acceptedAnswer": {{ "@type": "Answer", "text": "En nuestra estandarización en español, el Índice de Cambio Confiable (RCI al 95 % conservador con estabilidad temporal ICC = 0,83) es de 6 puntos directos (5 puntos usando omega interno)." }} }}
        ]
      }}
    ]
  }}
  </script>
  {SHARED_CSS}
</head>
<body>
{SHARED_HEADER}
<main>
  <nav class="crumb" aria-label="Ruta"><a href="../">Inicio</a><span>/</span><a href="../phq-gad/">Manual PHQ-9 y GAD-7</a><span>/</span><span>GAD-7</span></nav>
  <span class="eyebrow">Cribado de ansiedad · Dominio público (Pfizer, 2010)</span>
  <h1>Test GAD-7 en Español: Puntos de Corte, Baremos, Excel y SPSS</h1>
  <p class="lead">La Escala del Trastorno de Ansiedad Generalizada-7 (GAD-7; Spitzer et al., 2006) mide en menos de dos minutos la frecuencia de siete síntomas ansiosos nucleares en las últimas dos semanas. Aplícala gratis o descarga el paquete completo con Excel, SPSS y baremos hispanos.</p>

  <div class="cta-row">
    <a class="btn-primary btn-teal" href="../test-phq-gad-es/?mode=gad7">Aplicar solo GAD-7 (7 ítems)</a>
    <a class="btn-secondary" href="../test-phq-gad-es/?mode=combined">Aplicar GAD-7 + PHQ-9</a>
    <a class="btn-secondary" href="../phq-gad/#descargas">Descargar PDF, Excel y SPSS</a>
  </div>

  <div class="stat-strip">
    <div class="stat-card"><div class="stat-val" style="color:var(--teal);">{fnum(rel["omega_ordinal"], 3)}</div><div class="stat-lbl">Fiabilidad ordinal ω (n = {fnum(rel["n"], 0)} español)</div></div>
    <div class="stat-card"><div class="stat-val">≥ 10 pts</div><div class="stat-lbl">Corte clínico de cribado (PROMIS T = 62,3)</div></div>
    <div class="stat-card"><div class="stat-val">{rci["rci95_rtt_int"]} pts</div><div class="stat-lbl">Cambio Confiable RCI 95 % conservador ({rci["rci95_omega_int"]} con ω)</div></div>
    <div class="stat-card"><div class="stat-val">17,93</div><div class="stat-lbl">Pico de información TRI-MRG alrededor de 13,4 pts</div></div>
  </div>

  <section class="blk">
    <h2>Puntos de corte del GAD-7 y percentiles hispanos</h2>
    <p>El GAD-7 suma de 0 a 21 puntos sin ítems invertidos. Además del trastorno de ansiedad generalizada, los metaanálisis confirman utilidad orientativa en pánico, ansiedad social y estrés postraumático (Plummer et al., 2016).</p>
    <div class="tbl-wrap">
      <table class="data-tbl">
        <thead><tr><th>Puntuación</th><th>Gravedad</th><th>PROMIS Anxiety T (Schalet, 2014)</th><th>Orientación clínica</th></tr></thead>
        <tbody>
          <tr><td><strong>0 a 4</strong></td><td>Mínima</td><td>38,5 a 52,6</td><td>Rango no clínico habitual en población comunitaria.</td></tr>
          <tr><td><strong>5 a 9</strong></td><td>Leve</td><td>54,6 a 60,9</td><td>Seguimiento breve, psicoeducación y monitoreo preventivo.</td></tr>
          <tr><td><strong>10 a 14</strong></td><td>Moderada (corte ≥ 10)</td><td>62,3 a 67,7</td><td>Cribado positivo: amerita entrevista clínica formal.</td></tr>
          <tr><td><strong>15 a 21</strong></td><td>Severa</td><td>69,0 a 80,1</td><td>Alta carga ansiosa; valorar intervención clínica prioritaria y cribado comórbido de depresión.</td></tr>
        </tbody>
      </table>
    </div>
    <p>En adultos de población general en español (n = {fnum(ns["adults_general_es"]["n"], 0)}), la media es {fnum(ns["adults_general_es"]["mean"], 2)} (DE = {fnum(ns["adults_general_es"]["sd"], 2)}) y el {fnum(ns["adults_general_es"]["pct_ge_cutoff"], 1)} % alcanza ≥ 10. En estudiantes universitarios (n = {fnum(ns["university_es"]["n"], 0)}), la media sube a {fnum(ns["university_es"]["mean"], 2)} (DE = {fnum(ns["university_es"]["sd"], 2)}) con {fnum(ns["university_es"]["pct_ge_cutoff"], 1)} % ≥ 10.</p>
  </section>

  <section class="blk">
    <h2>Los 7 ítems oficiales del GAD-7 (versión panhispánica íntegra)</h2>
    <p>Consigna: <em>{SPEC["response_scale"]["recall_window_es"]}</em></p>
    <div class="tbl-wrap">
      <table class="data-tbl">
        <thead><tr><th>N.º</th><th>Reactivo oficial (Pfizer Inc.)</th><th>Indicador clínico</th></tr></thead>
        <tbody>{items_html}</tbody>
      </table>
    </div>
  </section>

  <section class="blk">
    <h2>Descarga directa: Cuadernillo PDF, Excel y Sintaxis SPSS del GAD-7</h2>
    <div class="dl-grid">
      <a class="dl-card" href="../test-phq-gad-es/archivos/Anexo1_Cuadernillo_PHQ9_GAD7_Imprimible.pdf" download onclick="trackDl('phq-gad-anexo1-cuadernillo')"><div><strong>Cuadernillo GAD-7 Imprimible (PDF A4)</strong><span>Página independiente lista para imprimir con pregunta de impacto funcional.</span></div><span class="dl-tag">PDF</span></a>
      <a class="dl-card" href="../test-phq-gad-es/archivos/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx" download onclick="trackDl('phq-gad-excel-auto')"><div><strong>Plantilla Excel Automatizada GAD-7 (sin macros)</strong><span>Calificación individual, RCI T1 a T2 y matriz grupal de 300 participantes.</span></div><span class="dl-tag">XLSX</span></a>
      <a class="dl-card" href="../test-phq-gad-es/archivos/sintaxis_PHQ9_GAD7_PHQADS_SPSS.sps" download onclick="trackDl('phq-gad-spss-sps')"><div><strong>Sintaxis SPSS Oficial (.sps)</strong><span>Prorrateo hasta 1 faltante, clasificación por bandas y RCI longitudinal.</span></div><span class="dl-tag">SPSS</span></a>
      <a class="dl-card" href="../test-phq-gad-es/archivos/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf" download onclick="trackDl('phq-gad-manual-pdf')"><div><strong>Manual Técnico Unificado (24 págs.)</strong><span>Baremos completos 0 a 21, red de síntomas puente, TRI-MRG y plantilla APA 7.</span></div><span class="dl-tag">PDF</span></a>
    </div>
  </section>

  <div class="ymyl-box">
    <strong>Alcance clínico y legal:</strong> El GAD-7 es un instrumento estandarizado de cribado y seguimiento sintomático; no sustituye una entrevista diagnóstica profesional. {SPEC["legal"]["verbatim_pfizer_notice"]}
  </div>
</main>
<footer class="site-footer">
  <div class="foot-in">
    <span>BIVEC Open Lab · Manual Técnico #2 v1.0 · Jaime Alexander Imbaquingo Castro</span>
    <span><a href="../phq-gad/">Hub Manual #2</a> · <a href="../phq-9/">Guía PHQ-9</a> · <a href="../test-phq-gad-es/">Aplicar Test</a></span>
  </div>
</footer>
{SHARED_SCRIPTS}
</body>
</html>
'''
    dest = PORTAL / "gad-7"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text(html, encoding="utf-8")
    print(f"[OK] Built {dest / 'index.html'}")


def main() -> None:
    build_hub_phq_gad()
    build_pillar_phq9()
    build_pillar_gad7()


if __name__ == "__main__":
    main()
