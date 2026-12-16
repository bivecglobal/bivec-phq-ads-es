"""
Linter Anti-IA Determinista (Agente 5C — BIVEC Open Lab)
Audita cualquier archivo Typst (.typ) o Markdown (.md) del Manual Técnico #2 buscando:
1. Guiones largos (em-dash '—') prohibidos en prosa editorial BIVEC.
2. Emojis decorativos.
3. Muletillas y clichés de redacción generada por IA en español académico.
4. Mezcla léxica (usar 'fiabilidad' y 'confiabilidad' en el mismo documento; estándar BIVEC: 'fiabilidad').
5. Términos psicométricos anglicizados incorrectos ('validez de cara', 'puntuaciones crudas', 'ítems reversos').
6. Listas simétricas robóticas (>=3 viñetas seguidas con el patrón '- *Etiqueta:* ...').
7. Ritmo de prosa humano: desviación estándar de longitud de oración >= 6.5 palabras.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

BANNED_PHRASES = [
    r"en un mundo cada vez m[aá]s",
    r"es importante destacar",
    r"cabe se[ñn]alar",
    r"en conclusi[oó]n,",
    r"en resumen,",
    r"s[oó]lida validez",
    r"robusta validez",
    r"excelente consistencia interna",
    r"validez de cara",
    r"puntuaciones crudas",
    r"puntajes crudos",
    r"en el panorama actual",
    r"herramienta invaluable",
    r"piedra angular",
    r"un paso crucial",
    r"no solo .{3,40} sino tambi[eé]n",
    r"sumergirse en",
    r"desentra[ñn]ar",
    r"CI verde",
    r"sin inflaci[oó]n",
    r"datos sint[eé]ticos",
    r"Modo de Auditor[ií]a Instant[aá]nea",
    r"agregaciones quim[eé]ricas",
    r"baremos quim[eé]ricos",
]

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\u2600-\u27BF"
    "]+",
    flags=re.UNICODE,
)


def extract_prose(text: str) -> str:
    """Strip Typst/code blocks, tables, and comments to measure genuine prose cadence."""
    cleaned = re.sub(r"(?m)^\s*//.*$", "", text)
    cleaned = re.sub(r"```.*?```", "", cleaned, flags=re.S)
    # Remove #table(...), #callout(...), #figure(...) headers/syntax markers gently
    lines = []
    in_table = 0
    for line in cleaned.splitlines():
        s = line.strip()
        if in_table == 0 and (s.startswith("#table(") or s.startswith("#grid(") or s.startswith("#figure(")):
            in_table = max(0, s.count("(") - s.count(")"))
            continue
        if in_table > 0:
            in_table += s.count("(") - s.count(")")
            if in_table <= 0:
                in_table = 0
            continue
        if not s or s.startswith("#") or s.startswith("=") or s.startswith("[*") or s.startswith("|") or s.startswith(")") or s.startswith("]"):
            continue
        # Remove Typst inline markup
        plain = re.sub(r"[*_`]", "", s)
        plain = re.sub(r"#\w+\([^)]*\)", "", plain)
        plain = re.sub(r"\\<|\\>|\\\\", "", plain).strip()
        if len(plain.split()) >= 6 and not plain.startswith("http"):
            lines.append(plain)
    return " ".join(lines)


def audit_file(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    # Remove code comments when counting em-dashes (allow em-dash only inside verbatim Pfizer/DOI citations? No: zero em-dashes in prose!)
    body_lines = [l for l in raw.splitlines() if not l.strip().startswith("//")]
    body = "\n".join(body_lines)

    issues = []

    # 1. Em-dashes
    em_hits = [(i + 1, l.strip()[:90]) for i, l in enumerate(raw.splitlines()) if "—" in l and not l.strip().startswith("//")]
    if em_hits:
        issues.append({"rule": "NO_EM_DASH", "count": len(em_hits), "samples": em_hits[:8]})

    # 2. Emojis
    emoji_hits = [(i + 1, l.strip()[:90]) for i, l in enumerate(raw.splitlines()) if EMOJI_RE.search(l)]
    if emoji_hits:
        issues.append({"rule": "NO_EMOJIS", "count": len(emoji_hits), "samples": emoji_hits[:8]})

    # 3. Banned AI phrases
    for pat in BANNED_PHRASES:
        m = list(re.finditer(pat, body, flags=re.IGNORECASE))
        if m:
            issues.append({"rule": "BANNED_AI_PHRASE", "pattern": pat, "count": len(m), "sample": m[0].group(0)})

    # 4. Lexical consistency: 'confiabilidad' banned in favor of 'fiabilidad'
    conf_hits = re.findall(r"\bconfiabilidad\b", body, flags=re.IGNORECASE)
    if conf_hits:
        issues.append({"rule": "LEXICAL_STANDARD_FIABILIDAD", "count": len(conf_hits), "note": "Usar 'fiabilidad' de forma uniforme (APA/CET-R España-LatAm)"})

    # 5. Symmetric robotic bullet triplets: 3+ consecutive lines starting with '- *...*:' or '- **...**:'
    sym_runs = 0
    cur_run = 0
    for l in body_lines:
        if re.match(r"^\s*[-+]\s+\*{1,2}[^*]{2,45}:\*{1,2}", l):
            cur_run += 1
            if cur_run == 3:
                sym_runs += 1
        else:
            cur_run = 0
    if sym_runs > 0:
        issues.append({"rule": "ROBOTIC_SYMMETRIC_BULLETS", "count": sym_runs})

    # 6. Sentence-length variance (human academic cadence SD >= 6.5 words)
    prose = extract_prose(raw)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", prose) if len(s.split()) >= 4]
    lengths = [len(s.split()) for s in sentences]
    sd_len = float(np.std(lengths, ddof=1)) if len(lengths) > 2 else 0.0
    mean_len = float(np.mean(lengths)) if lengths else 0.0
    if sd_len < 6.5:
        issues.append({"rule": "LOW_SENTENCE_VARIANCE", "sd": round(sd_len, 2), "target": ">= 6.5"})

    passed = len(issues) == 0
    return {
        "file": str(path),
        "passed": passed,
        "prose_sentences": len(sentences),
        "mean_sentence_words": round(mean_len, 2),
        "sd_sentence_words": round(sd_len, 2),
        "issue_count": len(issues),
        "issues": issues,
    }


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python lint_anti_ai.py <path_to_typ_or_md>")
        sys.exit(2)
    res = audit_file(Path(sys.argv[1]))
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()
