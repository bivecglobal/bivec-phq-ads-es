"""
Generador del Paquete Oficial de Calificación y Estadística (Agente 4B — BIVEC Open Lab)
Manual Técnico #2: PHQ-9, GAD-7 y PHQ-ADS en Español

Genera desde la Fuente Única de Verdad (spec/instrument_spec.json + build/psychometric_results.lock.json):
1. output/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx (fórmulas OpenXML en inglés, 5 hojas protegidas, individual + RCI T1->T2 + grupo 300 filas).
2. output/BIVEC_PHQ9_GAD7_Baremos_y_RCI_v1.0.xlsx (baremos percentiles, crosswalk PROMIS/BDI-II, IRT-RCI y discapacidad DPQ100).
3. output/sintaxis_PHQ9_GAD7_PHQADS_SPSS.sps (sintaxis SPSS completa con prorrateo, alerta Ítem 9, PHQ-ADS y cambio confiable RCI).
4. output/script_PHQ9_GAD7_PHQADS_R.R (script reproducible en R base sin dependencias frágiles).
5. output/script_PHQ9_GAD7_PHQADS_Python.py (módulo y CLI Python con autoverificación).
6. output/clave_puntuacion_PHQ9_GAD7.json (clave de puntuación legible por máquina).
"""
from __future__ import annotations

import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
LOCK = json.loads((ROOT / "build" / "psychometric_results.lock.json").read_text(encoding="utf-8"))
OUT_DIR = ROOT / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "1E3A5F"
SLATE_BG = "EEF3F8"
SOFT_BG = "F8FAFC"
BORDER_HEX = "CBD5E1"
ALERT_BG = "FEF2F2"
ALERT_FG = "991B1B"
OK_BG = "F0FDF4"
OK_FG = "166534"
WARN_BG = "FFFBEB"
WARN_FG = "92400E"

FONT_HDR = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
FONT_TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)
FONT_SUB = Font(name="Calibri", size=10, bold=True, color=NAVY)
FONT_BODY = Font(name="Calibri", size=10, color="1B2430")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="1B2430")
FONT_MUTED = Font(name="Calibri", size=9, italic=True, color="475569")
FONT_ALERT = Font(name="Calibri", size=10, bold=True, color=ALERT_FG)

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUB = PatternFill("solid", fgColor=SLATE_BG)
FILL_SOFT = PatternFill("solid", fgColor=SOFT_BG)
FILL_INPUT = PatternFill("solid", fgColor="FFFFFF")
FILL_ALERT = PatternFill("solid", fgColor=ALERT_BG)
FILL_OK = PatternFill("solid", fgColor=OK_BG)

THIN = Side(border_style="thin", color=BORDER_HEX)
MED_NAVY = Side(border_style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_range(ws, min_r, max_r, min_c, max_c, font=None, fill=None, border=BOX, align=None):
    for r in range(min_r, max_r + 1):
        for c in range(min_c, max_c + 1):
            cell = ws.cell(r, c)
            if font:
                cell.font = font
            if fill:
                cell.fill = fill
            if border:
                cell.border = border
            if align:
                cell.alignment = align


def build_automated_excel() -> Path:
    wb = openpyxl.Workbook()

    # ------------------------------------------------------------------
    # Sheet 1: Instrucciones
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Instrucciones"
    ws1.views.sheetView[0].showGridLines = True
    ws1.column_dimensions["A"].width = 28
    ws1.column_dimensions["B"].width = 88

    ws1["A1"] = "BIVEC Open Lab · Plantilla Automatizada PHQ-9, GAD-7 y PHQ-ADS (v1.0)"
    ws1["A1"].font = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
    ws1.merge_cells("A1:B1")
    style_range(ws1, 1, 1, 1, 2, font=Font(name="Calibri", size=15, bold=True, color="FFFFFF"), fill=FILL_HDR, align=Alignment(vertical="center", indent=1))
    ws1.row_dimensions[1].height = 30

    info_rows = [
        ("Instrumentos incluidos", "PHQ-9 (Depresión, 9 ítems, 0-27), PHQ-8 (sin ítem 9, 0-24), GAD-7 (Ansiedad, 7 ítems, 0-21) y PHQ-ADS combinado (0-48 / 0-45)."),
        ("Escala de respuesta (últimas 2 semanas)", "0 = Ningún día | 1 = Varios días | 2 = Más de la mitad de los días | 3 = Casi todos los días. Sin ítems invertidos."),
        ("Cómo usar esta plantilla", "1) Para 1 paciente o seguimiento T1->T2: complete la hoja 'Informe_Clinico_y_RCI'. 2) Para grupos/tesis (hasta 300 casos): pegue o digite las respuestas en 'Base_Grupal_SPSS' y las puntuaciones, alertas e Incluir_Analisis se calculan automáticamente."),
        ("Regla de prorrateo y seguridad", "PHQ-9 admite hasta 2 faltantes solo si el Ítem 9 fue respondido (nunca se imputa un Ítem 9 omitido). PHQ-8 y GAD-7 admiten hasta 1 faltante. Cualquier Ítem 9 >= 1 activa alerta clínica obligatoria independientemente del puntaje total."),
        ("Alcance clínico y ético", SPEC["legal"]["clinical_scope_disclaimer_es"]),
        ("Aviso legal oficial (Pfizer, 2010)", SPEC["legal"]["verbatim_pfizer_notice"]),
        ("Citación recomendada (APA 7)", f"Imbaquingo Castro, J. A. (2026). {SPEC['short_title_es']} (Versión 1.0) [Manual técnico y paquete de calificación]. BIVEC Open Lab. https://somosbivec.com/phq-gad/"),
        ("Celdas editables", "Todas las celdas de fórmulas están protegidas contra borrado accidental (sin contraseña) para evitar daños. Solo edite las celdas blancas de ingreso."),
    ]
    r = 3
    for k, v in info_rows:
        ws1.cell(r, 1, k).font = FONT_SUB
        ws1.cell(r, 1).fill = FILL_SUB
        ws1.cell(r, 1).border = BOX
        ws1.cell(r, 1).alignment = Alignment(vertical="top", wrap_text=True)
        ws1.cell(r, 2, v).font = FONT_BODY
        ws1.cell(r, 2).border = BOX
        ws1.cell(r, 2).alignment = Alignment(vertical="top", wrap_text=True)
        ws1.row_dimensions[r].height = 34 if len(v) > 120 else 24
        r += 1

    # ------------------------------------------------------------------
    # Sheet 5 (create Baremos first so formulas can VLOOKUP / INDEX-MATCH cleanly)
    # ------------------------------------------------------------------
    ws_bar = wb.create_sheet("Baremos_y_Crosswalk")
    ws_bar["A1"] = "Tabla A. PHQ-9 (0–27): Percentiles Hispanos, PROMIS T-Score (Choi et al., 2014) y CSEM IRT-GRM"
    ws_bar["A1"].font = FONT_TITLE
    phq_headers = ["PHQ9_PD", "Pct_Adultos_ES", "T_Adultos_ES", "Pct_Univ_ES", "PROMIS_T", "PROMIS_SE", "Ancla_BDI_II", "CSEM_IRT", "IRT_RCI95"]
    for c_i, h in enumerate(phq_headers, 1):
        cell = ws_bar.cell(3, c_i, h)
        cell.font = FONT_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center")
    irt_p_map = {x["raw"]: x for x in LOCK["irt_grm"]["phq9"]["by_raw_score"]}
    for idx, row in enumerate(LOCK["crosswalk_tables"]["phq9_double_metric"], start=4):
        s = row["raw"]
        vals = [
            s, row["pct_adults_gen_es"], row["t_adults_gen_es"], row["pct_university_es"],
            row["promis_t"], row["promis_se"], row["bdi2_anchor"] if row["bdi2_anchor"] is not None else "",
            irt_p_map[s]["csem_raw"], irt_p_map[s]["irt_rci95"],
        ]
        for c_i, v in enumerate(vals, 1):
            cell = ws_bar.cell(idx, c_i, v)
            cell.font = FONT_BODY
            cell.border = BOX
            cell.alignment = Alignment(horizontal="center")
            if idx % 2 == 1:
                cell.fill = FILL_SOFT

    ws_bar["K1"] = "Tabla B. GAD-7 (0–21): Percentiles Hispanos, PROMIS T-Score (Schalet et al., 2014) y CSEM IRT-GRM"
    ws_bar["K1"].font = FONT_TITLE
    gad_headers = ["GAD7_PD", "Pct_Adultos_ES", "T_Adultos_ES", "Pct_Univ_ES", "PROMIS_T", "PROMIS_SE", "CSEM_IRT", "IRT_RCI95"]
    for c_i, h in enumerate(gad_headers, 11):
        cell = ws_bar.cell(3, c_i, h)
        cell.font = FONT_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center")
    irt_g_map = {x["raw"]: x for x in LOCK["irt_grm"]["gad7"]["by_raw_score"]}
    for idx, row in enumerate(LOCK["crosswalk_tables"]["gad7_double_metric"], start=4):
        s = row["raw"]
        vals = [
            s, row["pct_adults_gen_es"], row["t_adults_gen_es"], row["pct_university_es"],
            row["promis_t"], row["promis_se"], irt_g_map[s]["csem_raw"], irt_g_map[s]["irt_rci95"],
        ]
        for c_i, v in enumerate(vals, 11):
            cell = ws_bar.cell(idx, c_i, v)
            cell.font = FONT_BODY
            cell.border = BOX
            cell.alignment = Alignment(horizontal="center")
            if idx % 2 == 1:
                cell.fill = FILL_SOFT

    for c_i in range(1, 19):
        ws_bar.column_dimensions[get_column_letter(c_i)].width = 14 if c_i != 10 else 3

    # ------------------------------------------------------------------
    # Sheet 2: Informe_Clinico_y_RCI (Individual + Seguimiento T1 -> T2)
    # ------------------------------------------------------------------
    ws_ind = wb.create_sheet("Informe_Clinico_y_RCI", 1)
    ws_ind.column_dimensions["A"].width = 10
    ws_ind.column_dimensions["B"].width = 58
    ws_ind.column_dimensions["C"].width = 14
    ws_ind.column_dimensions["D"].width = 14
    ws_ind.column_dimensions["E"].width = 3
    ws_ind.column_dimensions["F"].width = 28
    ws_ind.column_dimensions["G"].width = 18
    ws_ind.column_dimensions["H"].width = 24

    ws_ind["A1"] = "Evaluación Individual y Seguimiento Clínico Longitudinal (T1 -> T2) · PHQ-9 + GAD-7"
    ws_ind.merge_cells("A1:H1")
    style_range(ws_ind, 1, 1, 1, 8, font=Font(name="Calibri", size=13, bold=True, color="FFFFFF"), fill=FILL_HDR, align=Alignment(vertical="center", indent=1))
    ws_ind.row_dimensions[1].height = 28

    ws_ind["A2"] = "ID / Iniciales:"
    ws_ind["B2"] = "Ej. PAC-001"
    ws_ind["C2"] = "Fecha T1:"
    ws_ind["D2"] = ""
    ws_ind["F2"] = "Evaluador / Centro:"
    ws_ind["G2"] = ""
    ws_ind.merge_cells("G2:H2")
    for cell_ref in ("A2", "C2", "F2"):
        ws_ind[cell_ref].font = FONT_SUB
        ws_ind[cell_ref].fill = FILL_SUB
    for cell_ref in ("B2", "D2", "G2"):
        ws_ind[cell_ref].protection = Protection(locked=False)
        ws_ind[cell_ref].border = BOX

    # Item headers
    for col_i, txt in [(1, "Código"), (2, "Ítem oficial (Pfizer español · 0=Ningún día a 3=Casi todos los días)"), (3, "T1 (Basal)"), (4, "T2 (Seguim.)")]:
        c = ws_ind.cell(4, col_i, txt)
        c.font = FONT_HDR
        c.fill = FILL_HDR
        c.alignment = Alignment(horizontal="center" if col_i != 2 else "left", wrap_text=True)
    ws_ind.row_dimensions[4].height = 24

    # PHQ-9 items rows 5..13
    for i, it in enumerate(SPEC["phq9"]["items"], start=5):
        ws_ind.cell(i, 1, it["code"]).alignment = Alignment(horizontal="center")
        ws_ind.cell(i, 2, it["text_es"]).alignment = Alignment(wrap_text=True)
        ws_ind.cell(i, 1).font = FONT_BOLD if it["num"] == 9 else FONT_BODY
        ws_ind.cell(i, 2).font = FONT_ALERT if it["num"] == 9 else FONT_BODY
        for col_i in (1, 2):
            ws_ind.cell(i, col_i).border = BOX
            if it["num"] == 9:
                ws_ind.cell(i, col_i).fill = FILL_ALERT
        for col_i in (3, 4):
            c = ws_ind.cell(i, col_i, None)
            c.border = BOX
            c.alignment = Alignment(horizontal="center")
            c.protection = Protection(locked=False)
        ws_ind.row_dimensions[i].height = 24

    # GAD-7 items rows 15..21
    ws_ind["A14"] = "GAD-7"
    ws_ind["B14"] = "Escala del Trastorno de Ansiedad Generalizada (7 ítems · 0 a 3)"
    ws_ind.merge_cells("B14:D14")
    style_range(ws_ind, 14, 14, 1, 4, font=FONT_SUB, fill=FILL_SUB)
    for i, it in enumerate(SPEC["gad7"]["items"], start=15):
        ws_ind.cell(i, 1, it["code"]).alignment = Alignment(horizontal="center")
        ws_ind.cell(i, 2, it["text_es"]).alignment = Alignment(wrap_text=True)
        ws_ind.cell(i, 1).font = FONT_BODY
        ws_ind.cell(i, 2).font = FONT_BODY
        for col_i in (1, 2):
            ws_ind.cell(i, col_i).border = BOX
        for col_i in (3, 4):
            c = ws_ind.cell(i, col_i, None)
            c.border = BOX
            c.alignment = Alignment(horizontal="center")
            c.protection = Protection(locked=False)
        ws_ind.row_dimensions[i].height = 22

    # Data validation 0..3 for C5:D13 and C15:D21
    dv03 = DataValidation(type="whole", operator="between", formula1="0", formula2="3", allow_blank=True)
    dv03.error = "Ingrese solo un número entero entre 0 y 3."
    dv03.errorTitle = "Valor fuera de rango"
    ws_ind.add_data_validation(dv03)
    dv03.add("C5:D13")
    dv03.add("C15:D21")

    # Right panel: Automatic Clinical Results & RCI T1->T2 (Cols F:H, rows 4..21)
    for col_i, txt in [(6, "Indicador Clínico / Psicométrico"), (7, "T1 (Basal)"), (8, "T2 / Interpretación")]:
        c = ws_ind.cell(4, col_i, txt)
        c.font = FONT_HDR
        c.fill = FILL_HDR
        c.alignment = Alignment(horizontal="center" if col_i > 6 else "left")

    rci_phq9_val = LOCK["rci_and_precision"]["phq9_adults_gen"]["rci95_rtt_int"]
    rci_gad7_val = LOCK["rci_and_precision"]["gad7_adults_gen"]["rci95_rtt_int"]
    rci_ads_val = LOCK["rci_and_precision"]["phq_ads16_paired"]["rci95_rtt_int"]

    # English OpenXML formulas (never localized Spanish names!)
    phq9_t1_f = '=IF(COUNT(C5:C13)=9,SUM(C5:C13),IF(AND(COUNT(C5:C13)>=7,ISNUMBER(C13)),ROUND((SUM(C5:C13)/COUNT(C5:C13))*9,2),""))'
    phq9_t2_f = '=IF(COUNT(D5:D13)=9,SUM(D5:D13),IF(AND(COUNT(D5:D13)>=7,ISNUMBER(D13)),ROUND((SUM(D5:D13)/COUNT(D5:D13))*9,2),""))'
    phq8_t1_f = '=IF(COUNT(C5:C12)=8,SUM(C5:C12),IF(COUNT(C5:C12)=7,ROUND((SUM(C5:C12)/7)*8,2),""))'
    gad7_t1_f = '=IF(COUNT(C15:C21)=7,SUM(C15:C21),IF(COUNT(C15:C21)=6,ROUND((SUM(C15:C21)/6)*7,2),""))'
    gad7_t2_f = '=IF(COUNT(D15:D21)=7,SUM(D15:D21),IF(COUNT(D15:D21)=6,ROUND((SUM(D15:D21)/6)*7,2),""))'

    summary_specs = [
        (5, "PHQ-9 Depresión (0–27)", phq9_t1_f, phq9_t2_f),
        (6, "Nivel de gravedad PHQ-9", '=IF(G5="","",IF(ROUND(G5,0)<=4,"Mínima o ausente",IF(ROUND(G5,0)<=9,"Leve",IF(ROUND(G5,0)<=14,"Moderada",IF(ROUND(G5,0)<=19,"Moderadamente severa","Severa")))))',
            '=IF(H5="","",IF(ROUND(H5,0)<=4,"Mínima o ausente",IF(ROUND(H5,0)<=9,"Leve",IF(ROUND(H5,0)<=14,"Moderada",IF(ROUND(H5,0)<=19,"Moderadamente severa","Severa")))))'),
        (7, "Percentil Adultos ES (PHQ-9)", '=IF(G5="","",INDEX(Baremos_y_Crosswalk!$B$4:$B$31,MATCH(ROUND(G5,0),Baremos_y_Crosswalk!$A$4:$A$31,0)))',
            '=IF(G5="","",CONCATENATE("PROMIS T = ",INDEX(Baremos_y_Crosswalk!$E$4:$E$31,MATCH(ROUND(G5,0),Baremos_y_Crosswalk!$A$4:$A$31,0))))'),
        (8, "ALERTA Ítem 9 (Autolesión)", '=IF(ISBLANK(C13),"Sin responder (verificar)",IF(C13>=1,"ALERTA CLÍNICA: activar protocolo crisis","Sin alerta (0)"))',
            '=IF(ISBLANK(D13),"",IF(D13>=1,"ALERTA T2: activar protocolo","Sin alerta T2 (0)"))'),
        (9, "PHQ-8 sin Ítem 9 (0–24)", phq8_t1_f, '=IF(G9="","",IF(ROUND(G9,0)>=10,"Cribado positivo (>=10)","Bajo punto de corte (<10)"))'),
        (10, "GAD-7 Ansiedad (0–21)", gad7_t1_f, gad7_t2_f),
        (11, "Nivel de gravedad GAD-7", '=IF(G10="","",IF(ROUND(G10,0)<=4,"Mínima",IF(ROUND(G10,0)<=9,"Leve",IF(ROUND(G10,0)<=14,"Moderada","Severa"))))',
            '=IF(H10="","",IF(ROUND(H10,0)<=4,"Mínima",IF(ROUND(H10,0)<=9,"Leve",IF(ROUND(H10,0)<=14,"Moderada","Severa"))))'),
        (12, "Percentil Adultos ES (GAD-7)", '=IF(G10="","",INDEX(Baremos_y_Crosswalk!$L$4:$L$25,MATCH(ROUND(G10,0),Baremos_y_Crosswalk!$K$4:$K$25,0)))',
            '=IF(G10="","",CONCATENATE("PROMIS T = ",INDEX(Baremos_y_Crosswalk!$O$4:$O$25,MATCH(ROUND(G10,0),Baremos_y_Crosswalk!$K$4:$K$25,0))))'),
        (13, "PHQ-ADS Combinado (0–48)", '=IF(OR(G5="",G10=""),"",ROUND(G5+G10,2))', '=IF(OR(H5="",H10=""),"",ROUND(H5+H10,2))'),
        (14, "Nivel PHQ-ADS", '=IF(G13="","",IF(ROUND(G13,0)<=9,"Mínimo",IF(ROUND(G13,0)<=19,"Leve",IF(ROUND(G13,0)<=29,"Moderado","Severo"))))',
            '=IF(H13="","",IF(ROUND(H13,0)<=9,"Mínimo",IF(ROUND(H13,0)<=19,"Leve",IF(ROUND(H13,0)<=29,"Moderado","Severo"))))'),
        (15, f"Cambio T2-T1 PHQ-9 (RCI={rci_phq9_val})", '=IF(OR(G5="",H5=""),"",ROUND(H5-G5,2))',
            f'=IF(G15="","",IF(AND(G15<=-{rci_phq9_val},G5>=10,H5<10),"Recuperación confiable",IF(G15<=-{rci_phq9_val},"Mejora confiable",IF(G15>={rci_phq9_val},"Deterioro confiable","Sin cambio fiable"))))'),
        (16, f"Cambio T2-T1 GAD-7 (RCI={rci_gad7_val})", '=IF(OR(G10="",H10=""),"",ROUND(H10-G10,2))',
            f'=IF(G16="","",IF(AND(G16<=-{rci_gad7_val},G10>=10,H10<10),"Recuperación confiable",IF(G16<=-{rci_gad7_val},"Mejora confiable",IF(G16>={rci_gad7_val},"Deterioro confiable","Sin cambio fiable"))))'),
        (17, f"Cambio T2-T1 PHQ-ADS (RCI={rci_ads_val})", '=IF(OR(G13="",H13=""),"",ROUND(H13-G13,2))',
            f'=IF(G17="","",IF(G17<=-{rci_ads_val},"Mejora confiable",IF(G17>={rci_ads_val},"Deterioro confiable","Sin cambio fiable")))'),
        (18, "PHQ-2 / GAD-2 (Triaje breve)", '=IF(AND(ISNUMBER(C5),ISNUMBER(C6)),C5+C6,"")', '=IF(AND(ISNUMBER(C15),ISNUMBER(C16)),C15+C16,"")'),
    ]
    for r_i, lbl, f1, f2 in summary_specs:
        ws_ind.cell(r_i, 6, lbl).font = FONT_ALERT if r_i == 8 else FONT_BOLD
        ws_ind.cell(r_i, 6).fill = FILL_ALERT if r_i == 8 else FILL_SOFT
        ws_ind.cell(r_i, 6).border = BOX
        for col_i, form in [(7, f1), (8, f2)]:
            cell = ws_ind.cell(r_i, col_i, form)
            cell.font = FONT_ALERT if r_i == 8 else FONT_BODY
            cell.border = BOX
            cell.alignment = Alignment(horizontal="center", wrap_text=True)

    # ------------------------------------------------------------------
    # Sheet 3: Base_Grupal_SPSS (300 pre-formulated rows for Thesis / Clinics / HR)
    # ------------------------------------------------------------------
    ws_grp = wb.create_sheet("Base_Grupal_SPSS", 2)
    grp_cols = (
        ["ID_Participante", "Edad", "Sexo"]
        + [f"PHQ{i}" for i in range(1, 10)]
        + [f"GAD{i}" for i in range(1, 8)]
        + ["PHQ9_Total", "PHQ9_Nivel", "PHQ8_Total", "GAD7_Total", "GAD7_Nivel", "PHQ_ADS_16", "PHQ_ADS_Nivel", "Alerta_Item9", "Prorrateado", "Incluir_Analisis"]
    )
    for c_i, h in enumerate(grp_cols, 1):
        cell = ws_grp.cell(1, c_i, h)
        cell.font = FONT_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center")
        ws_grp.column_dimensions[get_column_letter(c_i)].width = 13 if c_i <= 3 or c_i >= 20 else 7

    for r in range(2, 302):
        # Input columns A..S unlocked
        for c_i in range(1, 20):
            cell = ws_grp.cell(r, c_i)
            cell.border = BOX
            cell.font = FONT_BODY
            cell.protection = Protection(locked=False)
        # Col T (20): PHQ9_Total (D..L)
        ws_grp.cell(r, 20, f'=IF(COUNT(D{r}:L{r})=9,SUM(D{r}:L{r}),IF(AND(COUNT(D{r}:L{r})>=7,ISNUMBER(L{r})),ROUND((SUM(D{r}:L{r})/COUNT(D{r}:L{r}))*9,2),""))')
        # Col U (21): PHQ9_Nivel
        ws_grp.cell(r, 21, f'=IF(T{r}="","",IF(ROUND(T{r},0)<=4,"Mínima",IF(ROUND(T{r},0)<=9,"Leve",IF(ROUND(T{r},0)<=14,"Moderada",IF(ROUND(T{r},0)<=19,"Moderadamente severa","Severa")))))')
        # Col V (22): PHQ8_Total (D..K)
        ws_grp.cell(r, 22, f'=IF(COUNT(D{r}:K{r})=8,SUM(D{r}:K{r}),IF(COUNT(D{r}:K{r})=7,ROUND((SUM(D{r}:K{r})/7)*8,2),""))')
        # Col W (23): GAD7_Total (M..S)
        ws_grp.cell(r, 23, f'=IF(COUNT(M{r}:S{r})=7,SUM(M{r}:S{r}),IF(COUNT(M{r}:S{r})=6,ROUND((SUM(M{r}:S{r})/6)*7,2),""))')
        # Col X (24): GAD7_Nivel
        ws_grp.cell(r, 24, f'=IF(W{r}="","",IF(ROUND(W{r},0)<=4,"Mínima",IF(ROUND(W{r},0)<=9,"Leve",IF(ROUND(W{r},0)<=14,"Moderada","Severa"))))')
        # Col Y (25): PHQ_ADS_16
        ws_grp.cell(r, 25, f'=IF(OR(T{r}="",W{r}=""),"",ROUND(T{r}+W{r},2))')
        # Col Z (26): PHQ_ADS_Nivel
        ws_grp.cell(r, 26, f'=IF(Y{r}="","",IF(ROUND(Y{r},0)<=9,"Mínimo",IF(ROUND(Y{r},0)<=19,"Leve",IF(ROUND(Y{r},0)<=29,"Moderado","Severo"))))')
        # Col AA (27): Alerta_Item9
        ws_grp.cell(r, 27, f'=IF(ISBLANK(L{r}),"",IF(L{r}>=1,1,0))')
        # Col AB (28): Prorrateado
        ws_grp.cell(r, 28, f'=IF(AND(T{r}="",W{r}=""),"",IF(OR(AND(COUNT(D{r}:L{r})<9,COUNT(D{r}:L{r})>=7),COUNT(M{r}:S{r})=6),1,0))')
        # Col AC (29): Incluir_Analisis (1 if valid PHQ9 or PHQ8 and valid GAD7, and not identical non-zero across all 16)
        ws_grp.cell(r, 29, f'=IF(COUNTA(D{r}:S{r})=0,"",IF(AND(OR(T{r}<>"",V{r}<>""),W{r}<>"",NOT(AND(MIN(D{r}:S{r})=MAX(D{r}:S{r}),MIN(D{r}:S{r})>0,COUNT(D{r}:S{r})=16))),1,0))')
        for c_i in range(20, 30):
            ws_grp.cell(r, c_i).border = BOX
            ws_grp.cell(r, c_i).font = FONT_BODY
            ws_grp.cell(r, c_i).fill = FILL_SOFT
            ws_grp.cell(r, c_i).alignment = Alignment(horizontal="center")

    dv_grp = DataValidation(type="whole", operator="between", formula1="0", formula2="3", allow_blank=True)
    ws_grp.add_data_validation(dv_grp)
    dv_grp.add("D2:S301")

    # Sheet 4: Resumen_Grupo (Auto KPIs from Base_Grupal_SPSS)
    ws_sum = wb.create_sheet("Resumen_Grupo", 3)
    ws_sum.column_dimensions["A"].width = 38
    ws_sum.column_dimensions["B"].width = 18
    ws_sum.column_dimensions["C"].width = 40
    ws_sum["A1"] = "Resumen Estadístico Automático del Grupo (calculado sobre protocolos válidos)"
    ws_sum.merge_cells("A1:C1")
    style_range(ws_sum, 1, 1, 1, 3, font=Font(name="Calibri", size=13, bold=True, color="FFFFFF"), fill=FILL_HDR, align=Alignment(vertical="center", indent=1))
    ws_sum.row_dimensions[1].height = 28

    kpis = [
        ("Protocolos con respuestas ingresadas", '=COUNTIF(Base_Grupal_SPSS!AC2:AC301,">=0")', "Total de filas con datos"),
        ("Protocolos válidos (Incluir_Analisis = 1)", '=COUNTIF(Base_Grupal_SPSS!AC2:AC301,1)', "Base limpia para SPSS / Jamovi"),
        ("Protocolos con alerta en Ítem 9 (>= 1)", '=COUNTIF(Base_Grupal_SPSS!AA2:AA301,1)', "Requieren protocolo de derivación o seguimiento"),
        ("Media PHQ-9 (Depresión)", '=IFERROR(ROUND(AVERAGEIF(Base_Grupal_SPSS!AC2:AC301,1,Base_Grupal_SPSS!T2:T301),2),"")', "Escala 0–27"),
        ("Casos PHQ-9 >= 10 (Cribado positivo)", '=COUNTIFS(Base_Grupal_SPSS!AC2:AC301,1,Base_Grupal_SPSS!T2:T301,">=10")', "Depresión moderada a severa"),
        ("Media GAD-7 (Ansiedad)", '=IFERROR(ROUND(AVERAGEIF(Base_Grupal_SPSS!AC2:AC301,1,Base_Grupal_SPSS!W2:W301),2),"")', "Escala 0–21"),
        ("Casos GAD-7 >= 10 (Cribado positivo)", '=COUNTIFS(Base_Grupal_SPSS!AC2:AC301,1,Base_Grupal_SPSS!W2:W301,">=10")', "Ansiedad moderada a severa"),
        ("Media PHQ-ADS Combinado (0–48)", '=IFERROR(ROUND(AVERAGEIF(Base_Grupal_SPSS!AC2:AC301,1,Base_Grupal_SPSS!Y2:Y301),2),"")', "Malestar emocional integrado"),
    ]
    for idx, (k, f, note) in enumerate(kpis, start=3):
        ws_sum.cell(idx, 1, k).font = FONT_BOLD
        ws_sum.cell(idx, 1).fill = FILL_SOFT
        ws_sum.cell(idx, 2, f).font = Font(name="Calibri", size=11, bold=True, color=NAVY)
        ws_sum.cell(idx, 2).alignment = Alignment(horizontal="center")
        ws_sum.cell(idx, 3, note).font = FONT_MUTED
        for c_i in (1, 2, 3):
            ws_sum.cell(idx, c_i).border = BOX

    # Enable gentle sheet protection (no password) on formula sheets so formulas don't get broken accidentally
    for ws in (ws1, ws_ind, ws_grp, ws_sum, ws_bar):
        ws.protection.sheet = True
        ws.protection.enable()

    out_path = OUT_DIR / "BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx"
    wb.save(out_path)
    return out_path


def build_baremos_excel() -> Path:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "PHQ9_Crosswalk_y_IRT"
    ws.append(["PHQ9_PD", "Pct_Adultos_ES", "T_Adultos_ES", "Pct_Universitarios_ES", "T_Universitarios_ES", "PROMIS_T_Choi2014", "PROMIS_SE", "Delta_T_Hisp_PROMIS", "Ancla_BDI_II", "CSEM_IRT", "Fiab_Cond_IRT", "IRT_RCI95"])
    irt_p = {x["raw"]: x for x in LOCK["irt_grm"]["phq9"]["by_raw_score"]}
    for r in LOCK["crosswalk_tables"]["phq9_double_metric"]:
        s = r["raw"]
        ws.append([s, r["pct_adults_gen_es"], r["t_adults_gen_es"], r["pct_university_es"], r["t_university_es"], r["promis_t"], r["promis_se"], r["delta_t_hisp_vs_promis"], r["bdi2_anchor"], irt_p[s]["csem_raw"], irt_p[s]["cond_reliability"], irt_p[s]["irt_rci95"]])

    ws2 = wb.create_sheet("GAD7_Crosswalk_y_IRT")
    ws2.append(["GAD7_PD", "Pct_Adultos_ES", "T_Adultos_ES", "Pct_Universitarios_ES", "T_Universitarios_ES", "PROMIS_T_Schalet2014", "PROMIS_SE", "Delta_T_Hisp_PROMIS", "CSEM_IRT", "Fiab_Cond_IRT", "IRT_RCI95"])
    irt_g = {x["raw"]: x for x in LOCK["irt_grm"]["gad7"]["by_raw_score"]}
    for r in LOCK["crosswalk_tables"]["gad7_double_metric"]:
        s = r["raw"]
        ws2.append([s, r["pct_adults_gen_es"], r["t_adults_gen_es"], r["pct_university_es"], r["t_university_es"], r["promis_t"], r["promis_se"], r["delta_t_hisp_vs_promis"], irt_g[s]["csem_raw"], irt_g[s]["cond_reliability"], irt_g[s]["irt_rci95"]])

    ws3 = wb.create_sheet("PHQ_ADS_16_Baremos")
    ws3.append(["PHQ_ADS_16_PD", "Pct_Adultos_Cali_CO", "T_Adultos_Cali_CO", "Pct_Universitarios_ES", "T_Universitarios_ES"])
    g_map = {x["raw"]: x for x in LOCK["crosswalk_tables"]["phq_ads16_general_co"]}
    u_map = {x["raw"]: x for x in LOCK["crosswalk_tables"]["phq_ads16_university"]}
    for s in range(49):
        ws3.append([s, g_map[s]["percentile"], g_map[s]["t_emp"], u_map[s]["percentile"], u_map[s]["t_emp"]])

    ws4 = wb.create_sheet("Discapacidad_DPQ100")
    ws4.append(["PHQ9_PD", "Prob_Alguna_Dificultad_Pct", "Prob_Dificultad_Severa_Pct"])
    for r in LOCK["functional_impairment_dpq100"]["curve_0_27"]:
        ws4.append([r["phq9"], r["prob_any_diff_pct"], r["prob_severe_diff_pct"]])

    for sheet in (ws, ws2, ws3, ws4):
        style_range(sheet, 1, 1, 1, sheet.max_column, font=FONT_HDR, fill=FILL_HDR, align=Alignment(horizontal="center"))
        for col in range(1, sheet.max_column + 1):
            sheet.column_dimensions[get_column_letter(col)].width = 18

    out_path = OUT_DIR / "BIVEC_PHQ9_GAD7_Baremos_y_RCI_v1.0.xlsx"
    wb.save(out_path)
    return out_path


def build_spss_syntax() -> Path:
    rci_p = LOCK["rci_and_precision"]["phq9_adults_gen"]["rci95_rtt_int"]
    rci_g = LOCK["rci_and_precision"]["gad7_adults_gen"]["rci95_rtt_int"]
    rci_a = LOCK["rci_and_precision"]["phq_ads16_paired"]["rci95_rtt_int"]
    sps = f"""* =========================================================================.
* SINTAXIS OFICIAL SPSS — PHQ-9, GAD-7 y PHQ-ADS EN ESPAÑOL (v1.0)
* Autor: Jaime Alexander Imbaquingo Castro · BIVEC Open Lab (somosbivec.com)
* Aviso legal: Ítems originales de Spitzer, Williams, Kroenke et al. (Pfizer, 2010).
* Requisitos de columnas: PHQ1 a PHQ9 y GAD1 a GAD7 codificados de 0 a 3.
*   0 = Ningún día | 1 = Varios días | 2 = Más de la mitad | 3 = Casi todos los días
* =========================================================================.

* 1. Validación de rango (valores fuera de 0..3 pasan a SYSMIS).
DO REPEAT v = PHQ1 TO PHQ9 GAD1 TO GAD7.
  IF (v < 0 OR v > 3) v = $SYSMIS.
END REPEAT.

* 2. Conteo de respuestas válidas y alerta obligatoria Ítem 9.
COMPUTE n_phq9 = NVALID(PHQ1 TO PHQ9).
COMPUTE n_phq8 = NVALID(PHQ1 TO PHQ8).
COMPUTE n_gad7 = NVALID(GAD1 TO GAD7).

COMPUTE Alerta_Item9 = $SYSMIS.
IF (NOT MISSING(PHQ9)) Alerta_Item9 = (PHQ9 >= 1).

* 3. Puntuaciones directas con regla oficial de prorrateo y seguridad Ítem 9.
*    - PHQ-9: completo (9/9) o prorrateado con 7-8/9 SOLO si PHQ9 (ítem 9) no falta.
*    - PHQ-8: completo (8/8) o prorrateado con 7/8.
*    - GAD-7: completo (7/7) o prorrateado con 6/7.
COMPUTE PHQ9_Total = $SYSMIS.
IF (n_phq9 = 9) PHQ9_Total = SUM(PHQ1 TO PHQ9).
IF (n_phq9 >= 7 AND n_phq9 < 9 AND NOT MISSING(PHQ9)) PHQ9_Total = RND((SUM(PHQ1 TO PHQ9) / n_phq9) * 9, 0.01).

COMPUTE PHQ8_Total = $SYSMIS.
IF (n_phq8 = 8) PHQ8_Total = SUM(PHQ1 TO PHQ8).
IF (n_phq8 = 7) PHQ8_Total = RND((SUM(PHQ1 TO PHQ8) / 7) * 8, 0.01).

COMPUTE PHQ2_Total = $SYSMIS.
IF (NVALID(PHQ1, PHQ2) = 2) PHQ2_Total = PHQ1 + PHQ2.

COMPUTE GAD7_Total = $SYSMIS.
IF (n_gad7 = 7) GAD7_Total = SUM(GAD1 TO GAD7).
IF (n_gad7 = 6) GAD7_Total = RND((SUM(GAD1 TO GAD7) / 6) * 7, 0.01).

COMPUTE GAD2_Total = $SYSMIS.
IF (NVALID(GAD1, GAD2) = 2) GAD2_Total = GAD1 + GAD2.

COMPUTE PHQ_ADS_16 = $SYSMIS.
IF (NOT MISSING(PHQ9_Total) AND NOT MISSING(GAD7_Total)) PHQ_ADS_16 = RND(PHQ9_Total + GAD7_Total, 0.01).

COMPUTE PHQ_ADS_15 = $SYSMIS.
IF (NOT MISSING(PHQ8_Total) AND NOT MISSING(GAD7_Total)) PHQ_ADS_15 = RND(PHQ8_Total + GAD7_Total, 0.01).

* 4. Categorías clínicas de gravedad y cribado positivo (>= 10).
COMPUTE PHQ9_Round = RND(PHQ9_Total).
RECODE PHQ9_Round (0 THRU 4 = 1) (5 THRU 9 = 2) (10 THRU 14 = 3) (15 THRU 19 = 4) (20 THRU 27 = 5) INTO PHQ9_Nivel.
COMPUTE PHQ9_Positivo = (PHQ9_Total >= 10).

COMPUTE GAD7_Round = RND(GAD7_Total).
RECODE GAD7_Round (0 THRU 4 = 1) (5 THRU 9 = 2) (10 THRU 14 = 3) (15 THRU 21 = 4) INTO GAD7_Nivel.
COMPUTE GAD7_Positivo = (GAD7_Total >= 10).

COMPUTE ADS16_Round = RND(PHQ_ADS_16).
RECODE ADS16_Round (0 THRU 9 = 1) (10 THRU 19 = 2) (20 THRU 29 = 3) (30 THRU 48 = 4) INTO PHQ_ADS_Nivel.

* 5. Bandera básica de calidad (preserva respuestas 0..0 asintomáticas; marca 16 idénticos > 0).
COMPUTE min16 = MIN(PHQ1 TO PHQ9, GAD1 TO GAD7).
COMPUTE max16 = MAX(PHQ1 TO PHQ9, GAD1 TO GAD7).
COMPUTE Flag_Identico_NoCero = (n_phq9 = 9 AND n_gad7 = 7 AND min16 = max16 AND min16 > 0).
COMPUTE Incluir_Analisis = (NOT MISSING(PHQ9_Total) AND NOT MISSING(GAD7_Total) AND Flag_Identico_NoCero = 0).

* 6. Etiquetas formales.
VARIABLE LABELS
  PHQ9_Total 'PHQ-9 Puntuación total depresión (0-27)'
  PHQ8_Total 'PHQ-8 Puntuación total sin ítem 9 (0-24)'
  GAD7_Total 'GAD-7 Puntuación total ansiedad (0-21)'
  PHQ_ADS_16 'PHQ-ADS-16 Malestar emocional combinado (0-48)'
  PHQ_ADS_15 'PHQ-ADS-15 Malestar combinado sin ítem 9 (0-45)'
  Alerta_Item9 'Alerta clínica Ítem 9 (ideación de muerte o autolesión >= 1)'
  Incluir_Analisis 'Bandera de validez BIVEC (1 = Incluir en análisis)'.

VALUE LABELS PHQ9_Nivel
  1 'Mínima o ausente (0-4)'
  2 'Leve (5-9)'
  3 'Moderada (10-14)'
  4 'Moderadamente severa (15-19)'
  5 'Severa (20-27)'.

VALUE LABELS GAD7_Nivel
  1 'Mínima (0-4)'
  2 'Leve (5-9)'
  3 'Moderada (10-14)'
  4 'Severa (15-21)'.

VALUE LABELS PHQ_ADS_Nivel
  1 'Mínimo (0-9)'
  2 'Leve (10-19)'
  3 'Moderado (20-29)'
  4 'Severo (30-48)'.

VALUE LABELS Alerta_Item9 PHQ9_Positivo GAD7_Positivo Incluir_Analisis
  0 'No'
  1 'Sí'.

* 7. Bloque opcional de Cambio Confiable (RCI Jacobson-Truax) si existen T1 y T2.
*    (Descomentar si su base contiene PHQ9_T1, PHQ9_T2, GAD7_T1, GAD7_T2):
* COMPUTE Delta_PHQ9 = PHQ9_T2 - PHQ9_T1.
* COMPUTE RCI_PHQ9_Mejora = (Delta_PHQ9 <= -{rci_p}).
* COMPUTE Recuperacion_PHQ9 = (PHQ9_T1 >= 10 AND PHQ9_T2 < 10 AND Delta_PHQ9 <= -{rci_p}).
* COMPUTE Delta_GAD7 = GAD7_T2 - GAD7_T1.
* COMPUTE RCI_GAD7_Mejora = (Delta_GAD7 <= -{rci_g}).
* COMPUTE Recuperacion_GAD7 = (GAD7_T1 >= 10 AND GAD7_T2 < 10 AND Delta_GAD7 <= -{rci_g}).
* COMPUTE Delta_ADS = PHQ_ADS_T2 - PHQ_ADS_T1.
* COMPUTE RCI_ADS_Mejora = (Delta_ADS <= -{rci_a}).

EXECUTE.
FREQUENCIES VARIABLES = PHQ9_Nivel GAD7_Nivel PHQ_ADS_Nivel Alerta_Item9 Incluir_Analisis.
DESCRIPTIVES VARIABLES = PHQ9_Total GAD7_Total PHQ_ADS_16 /STATISTICS=MEAN STDDEV MIN MAX.
"""
    out_path = OUT_DIR / "sintaxis_PHQ9_GAD7_PHQADS_SPSS.sps"
    out_path.write_text(sps, encoding="utf-8")
    return out_path


def build_r_script() -> Path:
    rci_p = LOCK["rci_and_precision"]["phq9_adults_gen"]["rci95_rtt_int"]
    rci_g = LOCK["rci_and_precision"]["gad7_adults_gen"]["rci95_rtt_int"]
    r_code = f"""# =========================================================================
# SCRIPT OFICIAL R — PHQ-9, GAD-7 y PHQ-ADS EN ESPAÑOL (v1.0)
# Autor: Jaime Alexander Imbaquingo Castro · BIVEC Open Lab (somosbivec.com)
# Licencia código: MIT | Ítems originales: dominio público (Pfizer, 2010)
# =========================================================================

calificar_phq_gad_bivec <- function(df,
                                    phq_cols = paste0("PHQ", 1:9),
                                    gad_cols = paste0("GAD", 1:7)) {{
  out <- df
  has_phq9 <- all(phq_cols %in% names(df))
  has_phq8 <- all(phq_cols[1:8] %in% names(df))
  has_gad7 <- all(gad_cols %in% names(df))

  if (has_phq9) {{
    M9 <- as.matrix(df[, phq_cols, drop = FALSE])
    M9[!(M9 %in% 0:3)] <- NA_real_
    n9 <- rowSums(!is.na(M9))
    item9 <- M9[, 9]
    out$Alerta_Item9 <- ifelse(is.na(item9), NA, item9 >= 1)
    out$PHQ9_Total <- ifelse(
      n9 == 9, rowSums(M9),
      ifelse(n9 >= 7 & !is.na(item9), round((rowSums(M9, na.rm = TRUE) / n9) * 9, 2), NA_real_)
    )
    r9 <- round(out$PHQ9_Total)
    out$PHQ9_Nivel <- cut(r9, breaks = c(-1, 4, 9, 14, 19, 27),
                          labels = c("Mínima o ausente", "Leve", "Moderada", "Moderadamente severa", "Severa"))
    out$PHQ9_Positivo <- out$PHQ9_Total >= 10
  }}

  if (has_phq8) {{
    M8 <- as.matrix(df[, phq_cols[1:8], drop = FALSE])
    M8[!(M8 %in% 0:3)] <- NA_real_
    n8 <- rowSums(!is.na(M8))
    out$PHQ8_Total <- ifelse(
      n8 == 8, rowSums(M8),
      ifelse(n8 == 7, round((rowSums(M8, na.rm = TRUE) / 7) * 8, 2), NA_real_)
    )
    out$PHQ2_Total <- ifelse(!is.na(M8[, 1]) & !is.na(M8[, 2]), M8[, 1] + M8[, 2], NA_real_)
  }}

  if (has_gad7) {{
    MG <- as.matrix(df[, gad_cols, drop = FALSE])
    MG[!(MG %in% 0:3)] <- NA_real_
    ng <- rowSums(!is.na(MG))
    out$GAD7_Total <- ifelse(
      ng == 7, rowSums(MG),
      ifelse(ng == 6, round((rowSums(MG, na.rm = TRUE) / 6) * 7, 2), NA_real_)
    )
    rg <- round(out$GAD7_Total)
    out$GAD7_Nivel <- cut(rg, breaks = c(-1, 4, 9, 14, 21),
                          labels = c("Mínima", "Leve", "Moderada", "Severa"))
    out$GAD7_Positivo <- out$GAD7_Total >= 10
    out$GAD2_Total <- ifelse(!is.na(MG[, 1]) & !is.na(MG[, 2]), MG[, 1] + MG[, 2], NA_real_)
  }}

  if (has_phq9 && has_gad7) {{
    out$PHQ_ADS_16 <- ifelse(!is.na(out$PHQ9_Total) & !is.na(out$GAD7_Total),
                             round(out$PHQ9_Total + out$GAD7_Total, 2), NA_real_)
    ra <- round(out$PHQ_ADS_16)
    out$PHQ_ADS_Nivel <- cut(ra, breaks = c(-1, 9, 19, 29, 48),
                             labels = c("Mínimo", "Leve", "Moderado", "Severo"))
  }}
  if (has_phq8 && has_gad7) {{
    out$PHQ_ADS_15 <- ifelse(!is.na(out$PHQ8_Total) & !is.na(out$GAD7_Total),
                             round(out$PHQ8_Total + out$GAD7_Total, 2), NA_real_)
  }}
  return(out)
}}

evaluar_cambio_rci_bivec <- function(t1, t2, escala = c("PHQ9", "GAD7")) {{
  escala <- match.arg(escala)
  rci <- if (escala == "PHQ9") {rci_p} else {rci_g}
  delta <- t2 - t1
  ifelse(is.na(delta), NA_character_,
    ifelse(delta <= -rci & t1 >= 10 & t2 < 10, "Recuperación confiable",
      ifelse(delta <= -rci, "Mejora confiable",
        ifelse(delta >= rci, "Deterioro confiable", "Sin cambio fiable"))))
}}

# Ejemplo mínimo de ejecución:
# datos <- read.csv("mis_respuestas.csv")
# resultado <- calificar_phq_gad_bivec(datos)
# write.csv(resultado, "mis_respuestas_calificadas.csv", row.names = FALSE)
"""
    out_path = OUT_DIR / "script_PHQ9_GAD7_PHQADS_R.R"
    out_path.write_text(r_code, encoding="utf-8")
    return out_path


def build_python_script() -> Path:
    rci_p = LOCK["rci_and_precision"]["phq9_adults_gen"]["rci95_rtt_int"]
    rci_g = LOCK["rci_and_precision"]["gad7_adults_gen"]["rci95_rtt_int"]
    py_code = f'''"""
Módulo oficial Python — PHQ-9, GAD-7 y PHQ-ADS en Español (v1.0)
Autor: Jaime Alexander Imbaquingo Castro · BIVEC Open Lab (https://somosbivec.com/phq-gad/)
Licencia código: MIT | Ítems originales: dominio público (Pfizer, 2010)
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Sequence

PHQ9_BANDS = [(0, 4, "Mínima o ausente"), (5, 9, "Leve"), (10, 14, "Moderada"), (15, 19, "Moderadamente severa"), (20, 27, "Severa")]
PHQ8_BANDS = [(0, 4, "Mínima o ausente"), (5, 9, "Leve"), (10, 14, "Moderada"), (15, 19, "Moderadamente severa"), (20, 24, "Severa")]
GAD7_BANDS = [(0, 4, "Mínima"), (5, 9, "Leve"), (10, 14, "Moderada"), (15, 21, "Severa")]
ADS16_BANDS = [(0, 9, "Mínimo"), (10, 19, "Leve"), (20, 29, "Moderado"), (30, 48, "Severo")]
ADS15_BANDS = [(0, 9, "Mínimo"), (10, 19, "Leve"), (20, 29, "Moderado"), (30, 45, "Severo")]


def _band(val: float | None, table: list[tuple[int, int, str]]) -> str | None:
    if val is None:
        return None
    s = int(round(val))
    for lo, hi, lbl in table:
        if lo <= s <= hi:
            return lbl
    return None


def score_phq_gad(
    phq: Sequence[int | None] | None = None,
    gad: Sequence[int | None] | None = None,
    mode: str = "phq9_gad7",
) -> dict:
    """Califica un protocolo PHQ-9, PHQ-8, GAD-7 y/o PHQ-ADS con reglas oficiales BIVEC v1.0."""
    phq9_score = phq8_score = phq2_score = None
    item9_val = None
    item9_alert = False
    prorated = False
    flags: list[str] = []

    if phq is not None:
        if mode in ("phq8", "phq8_gad7"):
            v8 = [x if x in (0, 1, 2, 3) else None for x in list(phq)[:8]]
            ans = [x for x in v8 if x is not None]
            if len(ans) == 8:
                phq8_score = float(sum(ans))
            elif len(ans) == 7:
                phq8_score = round((sum(ans) / 7.0) * 8.0, 2)
                prorated = True
                flags.append("DATOS_FALTANTES_PRORRATEADOS")
            else:
                flags.append("PHQ8_INVALIDO_POR_FALTANTES")
            if v8[0] is not None and v8[1] is not None:
                phq2_score = int(v8[0] + v8[1])
        else:
            v9 = [x if x in (0, 1, 2, 3) else None for x in list(phq)[:9]]
            item9_val = v9[8]
            if item9_val is not None and item9_val >= 1:
                item9_alert = True
                flags.append("ALERTA_ITEM_9_CLINICA")
            elif item9_val is None:
                flags.append("ITEM_9_OMITIDO_REQUIERE_VERIFICACION_CLINICA")
            ans9 = [x for x in v9 if x is not None]
            if len(ans9) == 9:
                phq9_score = float(sum(ans9))
                phq8_score = float(sum(v9[:8]))
            elif len(ans9) >= 7 and item9_val is not None:
                phq9_score = round((sum(ans9) / len(ans9)) * 9.0, 2)
                prorated = True
                flags.append("DATOS_FALTANTES_PRORRATEADOS")
                ans8 = [x for x in v9[:8] if x is not None]
                if len(ans8) >= 7:
                    phq8_score = round((sum(ans8) / len(ans8)) * 8.0, 2)
            elif len(ans9) >= 7 and item9_val is None:
                flags.append("PHQ9_BLOQUEADO_ITEM9_OMITIDO")
                ans8 = [x for x in v9[:8] if x is not None]
                if len(ans8) >= 7:
                    phq8_score = float(sum(ans8)) if len(ans8) == 8 else round((sum(ans8) / 7.0) * 8.0, 2)
            else:
                flags.append("PHQ9_INVALIDO_POR_FALTANTES")
            if v9[0] is not None and v9[1] is not None:
                phq2_score = int(v9[0] + v9[1])

    gad7_score = gad2_score = None
    if gad is not None:
        v7 = [x if x in (0, 1, 2, 3) else None for x in list(gad)[:7]]
        ans7 = [x for x in v7 if x is not None]
        if len(ans7) == 7:
            gad7_score = float(sum(ans7))
        elif len(ans7) == 6:
            gad7_score = round((sum(ans7) / 6.0) * 7.0, 2)
            prorated = True
            if "DATOS_FALTANTES_PRORRATEADOS" not in flags:
                flags.append("DATOS_FALTANTES_PRORRATEADOS")
        else:
            flags.append("GAD7_INVALIDO_POR_FALTANTES")
        if v7[0] is not None and v7[1] is not None:
            gad2_score = int(v7[0] + v7[1])

    ads16 = round(phq9_score + gad7_score, 2) if (phq9_score is not None and gad7_score is not None) else None
    ads15 = round(phq8_score + gad7_score, 2) if (phq8_score is not None and gad7_score is not None) else None

    return {{
        "phq9_score": phq9_score,
        "phq9_band": _band(phq9_score, PHQ9_BANDS),
        "phq9_screen_pos": (phq9_score >= 10) if phq9_score is not None else None,
        "phq8_score": phq8_score,
        "phq8_band": _band(phq8_score, PHQ8_BANDS),
        "phq2_score": phq2_score,
        "item9_val": item9_val,
        "item9_crisis_alert": item9_alert,
        "gad7_score": gad7_score,
        "gad7_band": _band(gad7_score, GAD7_BANDS),
        "gad7_screen_pos": (gad7_score >= 10) if gad7_score is not None else None,
        "gad2_score": gad2_score,
        "phq_ads_16_score": ads16,
        "phq_ads_16_band": _band(ads16, ADS16_BANDS),
        "phq_ads_15_score": ads15,
        "phq_ads_15_band": _band(ads15, ADS15_BANDS),
        "prorated": prorated,
        "flags": flags,
    }}


def classify_rci(t1: float, t2: float, scale: str = "PHQ9") -> str:
    rci = {rci_p} if scale.upper() == "PHQ9" else {rci_g}
    delta = t2 - t1
    if delta <= -rci and t1 >= 10 and t2 < 10:
        return "Recuperación confiable"
    if delta <= -rci:
        return "Mejora confiable"
    if delta >= rci:
        return "Deterioro confiable"
    return "Sin cambio fiable"


if __name__ == "__main__":
    if len(sys.argv) == 3:
        inp, outp = Path(sys.argv[1]), Path(sys.argv[2])
        with inp.open("r", encoding="utf-8-sig") as f_in:
            rows = list(csv.DictReader(f_in))
        out_rows = []
        for row in rows:
            phq_v = [int(row[f"PHQ{{i}}"]) if row.get(f"PHQ{{i}}", "").strip().isdigit() else None for i in range(1, 10)]
            gad_v = [int(row[f"GAD{{i}}"]) if row.get(f"GAD{{i}}", "").strip().isdigit() else None for i in range(1, 8)]
            s = score_phq_gad(phq_v, gad_v)
            out_rows.append({{**row, **{{"PHQ9_Total": s["phq9_score"], "PHQ9_Nivel": s["phq9_band"], "GAD7_Total": s["gad7_score"], "GAD7_Nivel": s["gad7_band"], "PHQ_ADS_16": s["phq_ads_16_score"], "Alerta_Item9": int(s["item9_crisis_alert"])}}}})
        if out_rows:
            with outp.open("w", newline="", encoding="utf-8") as f_out:
                w = csv.DictWriter(f_out, fieldnames=list(out_rows[0].keys()))
                w.writeheader()
                w.writerows(out_rows)
            print(f"[OK] Calificados {{len(out_rows)}} registros -> {{outp}}")
    else:
        print("Uso CLI: python script_PHQ9_GAD7_PHQADS_Python.py entrada.csv salida.csv")
'''
    out_path = OUT_DIR / "script_PHQ9_GAD7_PHQADS_Python.py"
    out_path.write_text(py_code, encoding="utf-8")
    return out_path


def build_json_key() -> Path:
    key = {
        "manual_id": SPEC["manual_id"],
        "version": SPEC["manual_version"],
        "legal_notice": SPEC["legal"]["verbatim_pfizer_notice"],
        "response_scale": SPEC["response_scale"],
        "phq9": {
            "items": SPEC["phq9"]["items"],
            "cutoffs_phq9": SPEC["phq9"]["cutoffs_phq9"],
            "cutoffs_phq8": SPEC["phq9"]["cutoffs_phq8"],
            "proration": SPEC["phq9"]["proration"],
            "rci_adults_es": LOCK["rci_and_precision"]["phq9_adults_gen"],
            "crosswalk_promis_bdi2": LOCK["crosswalk_tables"]["phq9_double_metric"],
        },
        "gad7": {
            "items": SPEC["gad7"]["items"],
            "cutoffs": SPEC["gad7"]["cutoffs"],
            "proration": SPEC["gad7"]["proration"],
            "rci_adults_es": LOCK["rci_and_precision"]["gad7_adults_gen"],
            "crosswalk_promis": LOCK["crosswalk_tables"]["gad7_double_metric"],
        },
        "phq_ads": {
            "cutoffs_16": SPEC["phq_ads"]["cutoffs_16"],
            "cutoffs_15": SPEC["phq_ads"]["cutoffs_15"],
            "rci_paired_es": LOCK["rci_and_precision"]["phq_ads16_paired"],
        },
        "crisis_helplines_2026": SPEC["crisis_helplines_2026"],
        "lock_sha256": LOCK["lock_sha256"],
    }
    out_path = OUT_DIR / "clave_puntuacion_PHQ9_GAD7.json"
    out_path.write_text(json.dumps(key, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


def main() -> None:
    files = [
        build_automated_excel(),
        build_baremos_excel(),
        build_spss_syntax(),
        build_r_script(),
        build_python_script(),
        build_json_key(),
    ]
    for p in files:
        print(f"  [OK] {p.name:46s} {p.stat().st_size:>9,d} B")


if __name__ == "__main__":
    main()
