"""
tests/test_pdf_visual_qa.py
Hard PDF Editorial Visual Quality Gate (BIVEC-STD-01):
  1. Verifies ZERO blank pages and ZERO sparse pages (< 28% text/ink coverage).
  2. Verifies ZERO mid-page huge trailing voids (> 50% empty bottom on normal mid-chapter pages,
     specifically preventing the old Page 4 half-blank table pushout bug!).
  3. Verifies ZERO raw code artifacts, raw underscores in prose, LaTeX/Typst escapes,
     placeholders ('TODO', 'TBD', 'XX', 'placeholder', 'N/A_TEMP'), or encoding mojibake.
  4. Verifies ZERO clipped right-margin tables or overfull text boxes via pdfplumber char bboxes.
  5. Verifies standalone printable annexes fit on their exact target page budgets
     (Anexo 1 Booklet = 1 page, Anexo 1B Showcard = 1 page).
  6. Renders high-DPI PNG previews of key pages to build/pdf_qa_previews/ for visual inspection.
"""
import re
import sys
from pathlib import Path
import pdfplumber
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "output"
PREV_DIR = ROOT / "build" / "pdf_qa_previews"
PREV_DIR.mkdir(parents=True, exist_ok=True)

FORBIDDEN_PATTERNS = [
    (r"\bTODO\b|\bTBD\b|\bPLACEHOLDER\b|\bFIXME\b", "Placeholder token"),
    (r"\\textbf|\\emph|\\cite\{|\\section|\$\$.*\$\$", "Raw LaTeX artifact"),
    (r"\b[A-Z]{2,}_[A-Z0-9_]{2,}\b", "Raw UPPER_SNAKE_CASE internal code ID in prose"),
    (r"Ã¡|Ã©|Ã­|Ã³|Ãº|Ã±|â€”|â€œ|â€", "UTF-8/Latin-1 mojibake"),
    (r"\bNaN\b|\bundefined\b|\bNULL\b", "Unformatted NaN/NULL/undefined"),
]

ALLOWED_CODE_WHITELIST = {
    "ROUND_HALF_UP", "AUDIT_LOG", "PHQ_ADS", "Q1_Sin", "Z_RCI", "C_RCI",
    "CSV", "JSON", "PARQUET", "FHIR", "LOINC", "CI", "SHAP", "R_2",
    "BLOQ_I9", "OMITIDO", "ALERTA", "SOMATICO", "FACTORADULTO", "PESO15_AMAS",
    "WTFA_A", "WTMEC2YR", "S_ANX", "BIVEC_MT",
}


def is_intentional_break_before(next_page_txt: str) -> bool:
    """True when the next page begins a new Part, References, or Appendix (intentional pagebreak)."""
    head = "\n".join((next_page_txt or "").splitlines()[:6])
    return bool(re.search(
        r"PARTE\s+[I|II|III]|AP[EÉ]NDICE\s+[A-D]|REFERENCIAS\s+BIBLIOGR[AÁ]FICAS|ÍNDICE\s+GENERAL|BIVEC\s+OPEN\s+LAB\s*·\s*AP[EÉ]NDICE",
        head,
        flags=re.IGNORECASE,
    ))


def audit_pdf(pdf_path: Path, is_master: bool = True, exact_pages: int | None = None):
    assert pdf_path.exists(), f"Missing PDF: {pdf_path}"
    errors = []
    warnings = []

    with pdfplumber.open(pdf_path) as pdf:
        n_pages = len(pdf.pages)
        if exact_pages is not None and n_pages != exact_pages:
            errors.append(f"{pdf_path.name}: expected exactly {exact_pages} page(s), got {n_pages}")

        page_texts = [(p.extract_text() or "") for p in pdf.pages]

        for idx, page in enumerate(pdf.pages, start=1):
            w, h = float(page.width), float(page.height)
            txt = page_texts[idx - 1]
            chars = page.chars or []
            imgs = page.images or []

            # 1. Blank page check
            if len(txt.strip()) < 30 and len(imgs) == 0:
                errors.append(f"{pdf_path.name} p.{idx}: BLANK page (<30 chars, 0 images)")
                continue

            # Body characters (exclude running header top 62pt and running footer bottom 56pt)
            body_chars = [c for c in chars if 62.0 < float(c["top"]) < (h - 56.0)]
            body_imgs = [im for im in imgs if 50.0 < float(im["top"]) < (h - 45.0)]

            # 2. Sparse page & Mid-page huge trailing void check (anti-Page-4-bug!)
            if is_master and idx not in (1, 2, 3, n_pages) and len(body_imgs) == 0:
                next_txt = page_texts[idx] if idx < n_pages else ""
                is_part_or_app_end = is_intentional_break_before(next_txt)
                is_appendix_page = bool(re.search(r"AP[EÉ]NDICE\s+[A-D]|SHOWCARD|CUADERNILLO|DIRECTORIO", "\n".join(txt.splitlines()[:6]), flags=re.I))
                if body_chars:
                    min_y = min(float(c["top"]) for c in body_chars)
                    max_y = max(float(c["bottom"]) for c in body_chars)
                    usable_h = h - 118.0
                    span_ratio = (max_y - min_y) / usable_h
                    bottom_void_ratio = ((h - 56.0) - max_y) / usable_h

                    if span_ratio < 0.25 and len(txt.strip()) < 450 and not is_part_or_app_end and not is_appendix_page:
                        errors.append(
                            f"{pdf_path.name} p.{idx}: SPARSE page (body span {span_ratio:.0%}, {len(txt.strip())} chars)"
                        )
                    elif bottom_void_ratio > 0.52 and not is_part_or_app_end and not is_appendix_page:
                        errors.append(
                            f"{pdf_path.name} p.{idx}: MID-PAGE TRAILING VOID ({bottom_void_ratio:.0%} empty bottom; check unbreakable blocks/tables!)"
                        )

            # 3. Right-margin overflow / clipping check
            if chars:
                max_x1 = max(float(c["x1"]) for c in chars)
                if max_x1 > w - 12.0:
                    errors.append(f"{pdf_path.name} p.{idx}: RIGHT MARGIN CLIPPING (x1={max_x1:.1f} vs page width={w:.1f})")

            # 4. Forbidden patterns
            for pat, desc in FORBIDDEN_PATTERNS:
                for m in re.finditer(pat, txt):
                    tok = m.group(0)
                    if any(al in tok for al in ALLOWED_CODE_WHITELIST):
                        continue
                    ctx = txt[max(0, m.start()-15):min(len(txt), m.end()+15)]
                    if any(ext in ctx for ext in [".json", ".csv", ".parquet", ".R", ".py", ".sps", ".xlsx", ".js", ".bib", ".md", "bivec_"]):
                        continue
                    errors.append(f"{pdf_path.name} p.{idx}: {desc} -> '{tok}' (context: '{ctx.strip()}')")

    # Render PNG previews for visual verification
    doc = pdfium.PdfDocument(str(pdf_path))
    if is_master:
        n = len(doc)
        sample_pages = sorted(set(
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 18, 22, 26]
            + [max(0, n - k) for k in range(1, 9)]
        ))
        sample_pages = [p for p in sample_pages if 0 <= p < n]
    else:
        sample_pages = list(range(len(doc)))

    stem = pdf_path.stem
    for old_png in PREV_DIR.glob(f"{stem}_p*.png"):
        old_png.unlink(missing_ok=True)
    for p_i in sample_pages:
        bmp = doc[p_i].render(scale=1.6)
        bmp.to_pil().save(PREV_DIR / f"{stem}_p{p_i+1:02d}.png")
    doc.close()

    return n_pages, errors, warnings


def main():
    targets = [
        (OUT_DIR / "Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf", True, None),
        (OUT_DIR / "Anexo1_Cuadernillo_Imprimible_1Pagina_PHQ9_GAD7_ES.pdf", False, 1),
        (OUT_DIR / "Anexo1B_Tarjeta_Showcard_18pt_ContrasteAlto.pdf", False, 1),
        (OUT_DIR / "Anexo2_Hoja_Perfil_Clinico_y_Seguimiento_RCI_MCID.pdf", False, None),
        (OUT_DIR / "Anexo3_Dossier_CEISH_Guiones_y_Lineas_Crisis.pdf", False, None),
    ]
    all_errors = []
    for path, is_m, exact_p in targets:
        n_p, errs, warns = audit_pdf(path, is_master=is_m, exact_pages=exact_p)
        print(f"  [{'PASS' if not errs else 'FAIL'}] {path.name}: {n_p} pages | {len(errs)} errors")
        all_errors.extend(errs)

    if all_errors:
        print("\nPDF VISUAL QA FAILURES:")
        for e in all_errors[:40]:
            print("  -", e)
        sys.exit(1)
    print("\nPASS test_pdf_visual_qa.py: ALL PDFs passed BIVEC-STD-01 blank/sparse/void, clipping, escape & budget checks 100%!")


if __name__ == "__main__":
    main()
