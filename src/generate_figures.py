"""
Generador de Figuras Vectoriales (SVG + PNG 300 dpi) — Manual Técnico #2 BIVEC Open Lab
Todas las cifras provienen exclusivamente de build/psychometric_results.lock.json y build/golden_test_vectors.json.
Estética editorial suiza / Hogrefe / JAMA Psychiatry: paleta institucional neutra, cero decoración artificial.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LOCK = json.loads((ROOT / "build" / "psychometric_results.lock.json").read_text(encoding="utf-8"))
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
GOLDEN = json.loads((ROOT / "build" / "golden_test_vectors.json").read_text(encoding="utf-8"))
FIG_DIR = ROOT / "build" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1E3A5F"
TEAL = "#0F766E"
AMBER = "#B45309"
CRIMSON = "#991B1B"
SLATE = "#475569"
LIGHT = "#E2E8F0"
BG = "#F8FAFC"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "svg.fonttype": "none",
})


def save_fig(fig: plt.Figure, name: str) -> None:
    fig.savefig(FIG_DIR / f"{name}.svg", bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  [OK] Figure saved: {name}.svg & .png")


def make_fig1_distributions() -> None:
    """Distribución por bandas de gravedad clínica: Adultos Generales vs. Universitarios Hispanos."""
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0), sharey=True)

    # Panel A: PHQ-9
    ax = axes[0]
    bands_p = [("Mínima\n(0–4)", "minima"), ("Leve\n(5–9)", "leve"), ("Moderada\n(10–14)", "moderada"), ("Mod. sev.\n(15–19)", "moderadamente_severa"), ("Severa\n(20–27)", "severa")]
    g_p = LOCK["norms_summary"]["phq9"]["adults_general_es"]
    u_p = LOCK["norms_summary"]["phq9"]["university_es"]
    x = np.arange(len(bands_p))
    w = 0.36
    vg = [g_p["bands"][k]["pct"] for _, k in bands_p]
    vu = [u_p["bands"][k]["pct"] for _, k in bands_p]
    b1 = ax.bar(x - w / 2, vg, w, color=NAVY, label=f"Adultos pob. general (n = {g_p['n']:,})".replace(",", "."))
    b2 = ax.bar(x + w / 2, vu, w, color=TEAL, alpha=0.88, label=f"Universitarios (n = {u_p['n']:,})".replace(",", "."))
    ax.axvline(1.5, color=CRIMSON, linestyle="--", linewidth=1.1, alpha=0.85)
    ax.text(1.58, 52, "Corte cribado\n(≥ 10 pts)", color=CRIMSON, fontsize=7.6, fontweight="bold")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%".replace(".", ","), ha="center", va="bottom", fontsize=7.1, color="#1E293B")
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for lbl, _ in bands_p])
    ax.set_ylabel("Porcentaje de participantes (%)")
    ax.set_ylim(0, 86)
    ax.set_title("A. PHQ-9 (Depresión, 0–27)", loc="left", color=NAVY, pad=8)
    ax.grid(axis="y", linestyle=":", color=LIGHT)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=7.8, loc="upper right")

    # Panel B: GAD-7
    ax = axes[1]
    bands_g = [("Mínima\n(0–4)", "minima"), ("Leve\n(5–9)", "leve"), ("Moderada\n(10–14)", "moderada"), ("Severa\n(15–21)", "severa")]
    g_g = LOCK["norms_summary"]["gad7"]["adults_general_es"]
    u_g = LOCK["norms_summary"]["gad7"]["university_es"]
    xg = np.arange(len(bands_g))
    vg2 = [g_g["bands"][k]["pct"] for _, k in bands_g]
    vu2 = [u_g["bands"][k]["pct"] for _, k in bands_g]
    b3 = ax.bar(xg - w / 2, vg2, w, color=NAVY, label=f"Adultos pob. general (n = {g_g['n']:,})".replace(",", "."))
    b4 = ax.bar(xg + w / 2, vu2, w, color=TEAL, alpha=0.88, label=f"Universitarios (n = {u_g['n']:,})".replace(",", "."))
    ax.axvline(1.5, color=CRIMSON, linestyle="--", linewidth=1.1, alpha=0.85)
    ax.text(1.58, 52, "Corte cribado\n(≥ 10 pts)", color=CRIMSON, fontsize=7.6, fontweight="bold")
    for bars in (b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%".replace(".", ","), ha="center", va="bottom", fontsize=7.1, color="#1E293B")
    ax.set_xticks(xg)
    ax.set_xticklabels([lbl for lbl, _ in bands_g])
    ax.set_title("B. GAD-7 (Ansiedad, 0–21)", loc="left", color=NAVY, pad=8)
    ax.grid(axis="y", linestyle=":", color=LIGHT)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=7.8, loc="upper right")

    fig.tight_layout(w_pad=2.0)
    save_fig(fig, "fig1_distribuciones_y_cortes")


def make_fig2_network() -> None:
    """Mapa Pan-Hispánico de Redes Psicométricas (GGM) + Centralidad Puente (1-Step Bridge EI)."""
    net = LOCK["network_analysis"]["paired16_es"]
    nodes = net["nodes"]
    W = np.array(net["weight_matrix"])
    order = net["node_order"]
    top_bridge_names = {x["node"] for x in net["top_bridge_symptoms"][:3]}

    short_lbl = {
        "PHQ1": "P1 Anhedonia", "PHQ2": "P2 Ánimo dep.", "PHQ3": "P3 Sueño", "PHQ4": "P4 Fatiga",
        "PHQ5": "P5 Apetito", "PHQ6": "P6 Culpa/Frac.", "PHQ7": "P7 Concentrac.", "PHQ8": "P8 Psicomotor",
        "PHQ9": "P9 Autolesión", "GAD1": "G1 Nerviosismo", "GAD2": "G2 No parar pr.", "GAD3": "G3 Preoc. exc.",
        "GAD4": "G4 Relajarse", "GAD5": "G5 Inquietud", "GAD6": "G6 Irritabilidad", "GAD7": "G7 Miedo terr.",
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.8), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Left: Two-arc semicircular layout (PHQ on left arc, GAD on right arc) -> crystal clear bridge visualization!
    pos = {}
    phq_angles = np.linspace(math.pi * 0.56, math.pi * 1.44, 9)
    gad_angles = np.linspace(math.pi * 0.42, -math.pi * 0.42, 7)
    for i, ang in enumerate(phq_angles):
        pos[f"PHQ{i+1}"] = (math.cos(ang), math.sin(ang))
    for i, ang in enumerate(gad_angles):
        pos[f"GAD{i+1}"] = (math.cos(ang), math.sin(ang))

    # Draw edges (within-community subtle grey/blue, cross-community bridges bold amber/teal)
    for i in range(16):
        for j in range(i + 1, 16):
            w = W[i, j]
            if abs(w) < 0.045:
                continue
            ni, nj = order[i], order[j]
            x1, y1 = pos[ni]
            x2, y2 = pos[nj]
            is_bridge = (i < 9) != (j < 9)
            color = AMBER if is_bridge else ("#94A3B8" if w > 0 else CRIMSON)
            alpha = min(0.95, 0.30 + abs(w) * 2.8) if is_bridge else min(0.55, 0.15 + abs(w) * 1.6)
            lw = (1.2 + abs(w) * 10.0) if is_bridge else (0.5 + abs(w) * 5.0)
            ax1.plot([x1, x2], [y1, y2], color=color, alpha=alpha, linewidth=lw, zorder=1 if not is_bridge else 2)

    # Draw nodes
    for nd in nodes:
        nm = nd["node"]
        x0, y0 = pos[nm]
        is_phq = nm.startswith("PHQ")
        is_top_b = nm in top_bridge_names
        fc = AMBER if is_top_b else (NAVY if is_phq else TEAL)
        ax1.scatter([x0], [y0], s=320 if is_top_b else 240, color=fc, edgecolors="white", linewidth=1.6, zorder=4)
        code = nm.replace("PHQ", "P").replace("GAD", "G")
        ax1.text(x0, y0, code, ha="center", va="center", color="white", fontsize=7.5, fontweight="bold", zorder=5)
        # External readable label
        lx = x0 * 1.24 + (-0.06 if is_phq else 0.06)
        ly = y0 * 1.15
        ha = "right" if is_phq else "left"
        ax1.text(lx, ly, short_lbl[nm].split(" ", 1)[1], ha=ha, va="center", fontsize=7.4,
                 fontweight="bold" if is_top_b else "normal", color="#0F172A")

    ax1.set_xlim(-1.78, 1.78)
    ax1.set_ylim(-1.32, 1.32)
    ax1.axis("off")
    ax1.set_title(f"A. Red de Síntomas PHQ-9 × GAD-7 (n = {net['n']:,})".replace(",", "."), loc="left", color=NAVY, pad=6)
    leg_patches = [
        mpatches.Patch(color=NAVY, label="Depresión (PHQ-9)"),
        mpatches.Patch(color=TEAL, label="Ansiedad (GAD-7)"),
        mpatches.Patch(color=AMBER, label="Top 3 síntomas puente"),
    ]
    ax1.legend(handles=leg_patches, frameon=False, fontsize=7.6, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.05))

    # Right: Ranked 1-step Bridge Expected Influence
    ranked = sorted(nodes, key=lambda z: z["bridge_ei_1step"], reverse=False)
    labels_r = [short_lbl[z["node"]] for z in ranked]
    vals_r = [z["bridge_ei_1step"] for z in ranked]
    colors_r = [AMBER if z["node"] in top_bridge_names else (NAVY if z["community"] == "PHQ" else TEAL) for z in ranked]
    y_pos = np.arange(len(ranked))
    ax2.barh(y_pos, vals_r, color=colors_r, height=0.68, alpha=0.92)
    for idx_y, val in enumerate(vals_r):
        ax2.text(val + 0.008, idx_y, f"{val:.3f}".replace(".", ","), va="center", fontsize=7.1, color="#1E293B")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels_r, fontsize=7.5)
    ax2.set_xlabel("Influencia Esperada Puente (1-step Bridge EI)")
    ax2.set_xlim(0, max(vals_r) * 1.24)
    ax2.set_title("B. Centralidad Puente Depresión ↔ Ansiedad", loc="left", color=NAVY, pad=6)
    ax2.grid(axis="x", linestyle=":", color=LIGHT)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=1.6)
    save_fig(fig, "fig2_red_sintomas_puente")


def make_fig3_irt_precision() -> None:
    """Curvas IRT-GRM (Samejima): Fiabilidad Condicional y Error Estándar (CSEM) por puntaje directo."""
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0))

    for ax, key, title, xmax in [
        (axes[0], "phq9", "A. PHQ-9 (Depresión, 0–27)", 27),
        (axes[1], "gad7", "B. GAD-7 (Ansiedad, 0–21)", 21),
    ]:
        rows = LOCK["irt_grm"][key]["by_raw_score"]
        xs = [r["raw"] for r in rows]
        rel = [r["cond_reliability"] for r in rows]
        csem = [r["csem_raw"] for r in rows]

        ax.axvspan(0, 4, color="#FEF3C7", alpha=0.45, label="Zona efecto suelo (0–4)")
        l1 = ax.plot(xs, rel, color=NAVY, linewidth=2.1, label="Fiabilidad condicional IRT")
        ax.axhline(0.80, color=SLATE, linestyle=":", linewidth=1.0)
        ax.text(xmax * 0.50, 0.818, "Umbral r = 0,80", ha="center", fontsize=7.3, color=SLATE)
        ax.set_xlabel("Puntuación directa")
        ax.set_ylabel("Fiabilidad condicional IRT", color=NAVY)
        ax.set_ylim(0.0, 1.03)
        ax.set_xlim(0, xmax)
        ax.tick_params(axis="y", labelcolor=NAVY)
        ax.grid(axis="x", linestyle=":", color=LIGHT)
        ax.spines["top"].set_visible(False)

        ax_r = ax.twinx()
        l2 = ax_r.plot(xs, csem, color=CRIMSON, linestyle="--", linewidth=1.7, label="CSEM (puntos directos)")
        ax_r.set_ylabel("Error estándar condicional (CSEM)", color=CRIMSON)
        ax_r.set_ylim(0, max(csem) * 1.25)
        ax_r.tick_params(axis="y", labelcolor=CRIMSON)
        ax_r.spines["top"].set_visible(False)

        ax.set_title(title, loc="left", color=NAVY, pad=8)
        lines = l1 + l2 + [mpatches.Patch(color="#FEF3C7", alpha=0.65, label="Efecto suelo (0–4)")]
        labels = [l.get_label() for l in lines]
        ax.legend(lines, labels, frameon=False, fontsize=7.4, loc="lower center")

    fig.tight_layout(w_pad=2.4)
    save_fig(fig, "fig3_irt_precision_y_csem")


def make_fig4_item9_and_dpq100() -> None:
    """Auditoría empírica Ítem 9 por banda PHQ-8 + Curva de Discapacidad Funcional (NHANES DPQ100)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0))

    # Left: Item 9 prevalence by PHQ-8 severity band
    i9_bands = LOCK["item9_audit"]["by_phq8_band_hisp"]
    lbls = [f"{b['band'].replace('Mínima o ausente','Mínima').replace('Moderadamente severa','Mod. sev.')}\n({b['range']})" for b in i9_bands]
    p_ge1 = [b["pct_item9_ge1"] for b in i9_bands]
    p_ge2 = [b["pct_item9_ge2"] for b in i9_bands]
    x = np.arange(len(lbls))
    w = 0.36
    b1 = ax1.bar(x - w / 2, p_ge1, w, color=CRIMSON, alpha=0.90, label="Ítem 9 ≥ 1 (algún día)")
    b2 = ax1.bar(x + w / 2, p_ge2, w, color="#7F1D1D", alpha=0.72, label="Ítem 9 ≥ 2 (más de la mitad)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%".replace(".", ","), ha="center", va="bottom", fontsize=7.1)
    ax1.set_xticks(x)
    ax1.set_xticklabels(lbls, fontsize=7.5)
    ax1.set_ylim(0, max(p_ge1) * 1.22)
    ax1.set_ylabel("Prevalencia de endoso en Ítem 9 (%)")
    n_hisp_fmt = f"{LOCK['item9_audit']['n_hisp']:,}".replace(",", ".")
    ax1.set_title(f"A. Endoso del Ítem 9 según PHQ-8 (n = {n_hisp_fmt})", loc="left", color=NAVY, pad=8)
    ax1.grid(axis="y", linestyle=":", color=LIGHT)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=7.6, loc="upper left")

    # Right: DPQ100 functional disability curve (0..27)
    curve = LOCK["functional_impairment_dpq100"]["curve_0_27"]
    xs = [c["phq9"] for c in curve]
    p_any = [c["prob_any_diff_pct"] for c in curve]
    p_sev = [c["prob_severe_diff_pct"] for c in curve]
    ax2.plot(xs, p_any, color=NAVY, linewidth=2.1, label="Alguna dificultad funcional (DPQ100 ≥ 1)")
    ax2.plot(xs, p_sev, color=CRIMSON, linewidth=2.1, label="Dificultad muy/extremadamente severa (≥ 2)")
    ax2.axvline(10, color=SLATE, linestyle="--", linewidth=1.0, zorder=1)
    th50 = LOCK["functional_impairment_dpq100"]["logit_severe_diff"]["threshold_50pct"]
    ax2.axhline(50, color=LIGHT, linestyle="--", linewidth=1.0, zorder=1)
    ax2.scatter([th50], [50], color=CRIMSON, zorder=5, s=36)
    ax2.annotate(f"50 % deterioro severo\n(PHQ-9 ≈ {th50:.1f})".replace(".", ","), xy=(th50, 50), xytext=(0.8, 72),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.0, connectionstyle="arc3,rad=-0.12"), fontsize=7.5, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor="#FECACA", alpha=0.95))
    ax2.text(10.35, 92, "Corte ≥ 10", fontsize=7.5, color=SLATE, fontweight="bold")
    ax2.set_xlim(0, 27)
    ax2.set_ylim(0, 106)
    ax2.set_xlabel("Puntuación directa PHQ-9 (0–27)")
    ax2.set_ylabel("Probabilidad estimada (%)")
    n_dpq_fmt = f"{LOCK['functional_impairment_dpq100']['n_hisp_total_with_skip0']:,}".replace(",", ".")
    ax2.set_title(f"B. Deterioro Funcional Real (NHANES DPQ100, n = {n_dpq_fmt})", loc="left", color=NAVY, pad=8)
    ax2.grid(axis="y", linestyle=":", color=LIGHT)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", edgecolor=LIGHT, framealpha=0.95, fontsize=7.2, loc="lower right")

    fig.tight_layout(w_pad=2.0)
    save_fig(fig, "fig4_item9_y_discapacidad_dpq100")


def make_fig5_worked_cases() -> None:
    """Casos prácticos resueltos (Capítulo 7): Seguimiento Longitudinal RCI (Caso 1) + Comparativa de Casos."""
    gmap = {v["id"]: v["expected"] for v in GOLDEN}
    c1_t1 = gmap["V16_Caso1_Clinico_Basal_T1"]
    c1_t2 = gmap["V17_Caso1_Clinico_Seguimiento_T2"]
    c2 = gmap["V18_Caso2_Universitario_Tesis"]
    c3 = gmap["V19_Caso3_Salud_Laboral_Somatizado"]

    sem_p = LOCK["rci_and_precision"]["phq9_adults_gen"]["sem_rtt"]
    sem_g = LOCK["rci_and_precision"]["gad7_adults_gen"]["sem_rtt"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.9))

    # Left: Case 1 Longitudinal T1 -> T2 with 95% SEM error bars & clinical cutoff 10
    ts = [0, 1]
    p_vals = [c1_t1["phq9_score"], c1_t2["phq9_score"]]
    g_vals = [c1_t1["gad7_score"], c1_t2["gad7_score"]]
    ax1.axhspan(0, 9.5, color="#F0FDF4", alpha=0.65, label="Zona no clínica (< 10)")
    ax1.axhline(10, color=CRIMSON, linestyle="--", linewidth=1.1, label="Corte clínico (10 pts)")
    ax1.errorbar(ts, p_vals, yerr=[1.96 * sem_p] * 2, fmt="-o", color=NAVY, linewidth=2.2, capsize=5, label=f"PHQ-9: {int(p_vals[0])} → {int(p_vals[1])} (Δ = {int(p_vals[1]-p_vals[0])})")
    ax1.errorbar([0.05, 1.05], g_vals, yerr=[1.96 * sem_g] * 2, fmt="-s", color=TEAL, linewidth=2.2, capsize=5, label=f"GAD-7: {int(g_vals[0])} → {int(g_vals[1])} (Δ = {int(g_vals[1]-g_vals[0])})")
    ax1.text(0.52, 2.2, "Recuperación confiable\n(cruce < 10 y Δ ≥ RCI)", ha="center", fontsize=7.8, fontweight="bold", color="#166534",
             bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#86EFAC"))
    ax1.set_xticks([0, 1])
    ax1.set_xticklabels(["Sesión 1 (Basal T1)", "Sesión 4 (6 semanas, T2)"])
    ax1.set_xlim(-0.35, 1.4)
    ax1.set_ylim(0, 24)
    ax1.set_ylabel("Puntuación directa (± 1,96 × ETM)")
    ax1.set_title("A. Caso 1: Seguimiento Clínico Longitudinal", loc="left", color=NAVY, pad=8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=7.4, loc="upper right")

    # Right: Cross-case comparison (PHQ, GAD, PHQ-ADS)
    labels = ["Caso 1 (T1)\nClínico", "Caso 1 (T2)\nPost-tx", "Caso 2\nUniversitario*", "Caso 3\nLaboral"]
    dep_v = [c1_t1["phq9_score"], c1_t2["phq9_score"], c2["phq8_score"], c3["phq9_score"]]
    anx_v = [c1_t1["gad7_score"], c1_t2["gad7_score"], c2["gad7_score"], c3["gad7_score"]]
    xc = np.arange(len(labels))
    w = 0.34
    b1 = ax2.bar(xc - w / 2, dep_v, w, color=NAVY, label="Depresión (PHQ-9 / *PHQ-8)")
    b2 = ax2.bar(xc + w / 2, anx_v, w, color=TEAL, label="Ansiedad (GAD-7)")
    ax2.axhline(10, color=CRIMSON, linestyle="--", linewidth=1.0, zorder=1)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.45, f"{int(h)}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", zorder=4,
                     bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.88))
    ax2.set_xticks(xc)
    ax2.set_xticklabels(labels, fontsize=7.8)
    ax2.set_ylim(0, 22)
    ax2.set_ylabel("Puntuación directa")
    ax2.set_title("B. Perfiles Comparados de los 3 Casos Ilustrativos", loc="left", color=NAVY, pad=8)
    ax2.grid(axis="y", linestyle=":", color=LIGHT)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, fontsize=7.5, loc="upper right")

    fig.tight_layout(w_pad=2.0)
    save_fig(fig, "fig5_casos_y_seguimiento_rci")


def main() -> None:
    print("Generating 5 publication-grade vector figures from psychometric_results.lock.json...")
    make_fig1_distributions()
    make_fig2_network()
    make_fig3_irt_precision()
    make_fig4_item9_and_dpq100()
    make_fig5_worked_cases()


if __name__ == "__main__":
    main()
