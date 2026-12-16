"""
suite/excel/build_workbooks.py
Builds two macro-free (.xlsx), zero-error, editorial-grade Excel workbooks under
BIVEC-XLS-01 directly from lock/psychometric_results.lock.json and lock/open_norms_es.csv:
  1. output/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx
     - 00_Informe_Individual_A4 (1-patient + T1->T2 follow-up dashboard, clickable 0-3 dropdowns,
       soft ice-blue input shading, native T1 vs T2 BarChart, zero clipped text, exact 1-page A4
       landscape print/PDF export, protected formulas)
     - 00_Guia_Rapida (clean instructions, zero clipped text, Pfizer 2010 legal text, APA 7 cite)
     - 01_Ingreso_y_Correccion (200-row batch table with clickable 0-3 dropdowns, exact ROUND(...,0)
       = ROUND_HALF_UP, Item-9 missing block, Dual Algorithm DSM-5, Quadrants, PROMIS T, TRI-EAP)
     - 02_Seguimiento_RCI_MCID (50-row longitudinal 3D Z_RCI + MCID 20% + Shrout <=7d flag)
     - 03_Tablas_Lookup (PROsetta + TRI-EAP + stratified Hispanic percentiles from lock v1.0)
  2. output/BIVEC_PHQ9_GAD7_Baremos_y_RCI_v1.0.xlsx
     - Stratified Hispanic Open Norms, Spain WHO-5 crosswalk, Lifespan 18-85+ norms,
       and Monte Carlo 10k Zero-Inflated Power table (all formatted cleanly for A4 print).
"""
import csv
import json
import math
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[2]
LOCK = json.loads((ROOT / "lock" / "psychometric_results.lock.json").read_text(encoding="utf-8"))
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
OUT_DIR = ROOT / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Editorial BIVEC Palette
NAVY_HEX   = "1E293B"
ACCENT_HEX = "0F766E"
SUB_HEX    = "F1F5F9"
ALT_HEX    = "F8FAFC"
INPUT_HEX  = "EFF6FF"
INPUT_BDR  = "93C5FD"
ALERT_HEX  = "FEF2F2"
ALERT_FG   = "991B1B"
BORDER_HEX = "CBD5E1"

NAVY_FILL  = PatternFill("solid", fgColor=NAVY_HEX)
SUB_FILL   = PatternFill("solid", fgColor=SUB_HEX)
ALT_FILL   = PatternFill("solid", fgColor=ALT_HEX)
INPUT_FILL = PatternFill("solid", fgColor=INPUT_HEX)
ALERT_FILL = PatternFill("solid", fgColor=ALERT_HEX)
WHITE_FILL = PatternFill("solid", fgColor="FFFFFF")

WHITE_BOLD = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
HDR_FONT   = Font(name="Calibri", size=11, bold=True, color="0F172A")
SUB_FONT   = Font(name="Calibri", size=9.5, bold=True, color=NAVY_HEX)
REG_FONT   = Font(name="Calibri", size=9.5, color="1E293B")
BOLD_FONT  = Font(name="Calibri", size=9.5, bold=True, color="0F172A")
MUTED_FONT = Font(name="Calibri", size=8.5, italic=True, color="475569")
ALERT_FONT = Font(name="Calibri", size=9.5, bold=True, color=ALERT_FG)
LINK_FONT  = Font(name="Calibri", size=9.5, bold=True, color="1D4ED8", underline="single")

THIN_SIDE   = Side(border_style="thin", color=BORDER_HEX)
INPUT_SIDE  = Side(border_style="thin", color=INPUT_BDR)
GRID_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
INP_BORDER  = Border(left=INPUT_SIDE, right=INPUT_SIDE, top=INPUT_SIDE, bottom=INPUT_SIDE)


def calc_row_height(text: str, col_chars: int, line_pt: float = 14.5, min_pt: float = 21.0) -> float:
    if not text:
        return min_pt
    lines = sum(max(1, math.ceil(len(part) / max(1, col_chars - 3))) for part in str(text).split("\n"))
    return max(min_pt, lines * line_pt + 7.0)


def setup_print(ws, orientation: str = "landscape", fit_w: int = 1, fit_h: int = 0, print_area: str | None = None):
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if orientation == "landscape" else ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = fit_w
    ws.page_setup.fitToHeight = fit_h
    ws.page_margins.left = 0.35
    ws.page_margins.right = 0.35
    ws.page_margins.top = 0.45
    ws.page_margins.bottom = 0.45
    ws.page_margins.header = 0.2
    ws.page_margins.footer = 0.2
    ws.print_options.horizontalCentered = True
    ws.oddFooter.left.text = "BIVEC Open Lab · Manual Técnico BIVEC-MT-02 (v1.0) · https://somosbivec.com/phq-gad/"
    ws.oddFooter.right.text = "Instrumento de cribado (no diagnóstico) · Pág. &P de &N"
    if print_area:
        ws.print_area = print_area


def style_header_row(ws, row_idx: int, max_col: int, start_col: int = 1, height: float = 26.0):
    for c in range(start_col, max_col + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = NAVY_FILL
        cell.font = WHITE_BOLD
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER
    ws.row_dimensions[row_idx].height = height


def autofit(ws, min_w: int = 10, max_w: int = 34):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col[:80]:
            val = str(cell.value or "")
            if val.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, min(max_w, len(val) + 4))
        ws.column_dimensions[col_letter].width = best


def build_automated_workbook():
    wb = Workbook()

    # ==================================================================
    # 1. Sheet: 00_Informe_Individual_A4 (Default opening tab — 1-page A4!)
    # ==================================================================
    ws_ind = wb.active
    ws_ind.title = "00_Informe_Individual_A4"
    ws_ind.views.sheetView[0].showGridLines = False

    widths = {"A": 13.5, "B": 62, "C": 12.5, "D": 12.5, "E": 2.5, "F": 34, "G": 15, "H": 25}
    for col_l, w in widths.items():
        ws_ind.column_dimensions[col_l].width = w

    # Title bar
    ws_ind.merge_cells("A1:H1")
    ws_ind["A1"] = "BIVEC Open Lab · Evaluación Individual y Seguimiento Clínico (T1 → T2) · PHQ-9, PHQ-8, GAD-7 y PHQ-ADS (v1.0)"
    for c in range(1, 9):
        cell = ws_ind.cell(1, c)
        cell.fill = NAVY_FILL
        cell.font = TITLE_FONT
        cell.alignment = Alignment(vertical="center", indent=1)
    ws_ind.row_dimensions[1].height = 28

    # Metadata row (row 2)
    meta_labels = [("A2", "ID / Iniciales:"), ("C2", "Fecha T1:"), ("F2", "Evaluador / Centro:")]
    for ref, txt in meta_labels:
        ws_ind[ref] = txt
        ws_ind[ref].font = SUB_FONT
        ws_ind[ref].fill = SUB_FILL
        ws_ind[ref].border = GRID_BORDER
        ws_ind[ref].alignment = Alignment(vertical="center", indent=1)

    ws_ind["B2"] = "Ej. PAC-001"
    ws_ind["D2"] = ""
    ws_ind.merge_cells("G2:H2")
    ws_ind["G2"] = ""
    for ref in ("B2", "D2", "G2", "H2"):
        ws_ind[ref].fill = INPUT_FILL
        ws_ind[ref].border = INP_BORDER
        ws_ind[ref].font = REG_FONT
        ws_ind[ref].alignment = Alignment(vertical="center", indent=1)
        ws_ind[ref].protection = Protection(locked=False)
    ws_ind.row_dimensions[2].height = 22

    # Legend strip (row 3)
    ws_ind.merge_cells("A3:H3")
    ws_ind["A3"] = "Escala (últimas 2 semanas) — seleccione en los desplegables azules:   0 = Ningún día   ·   1 = Varios días   ·   2 = Más de la mitad de los días   ·   3 = Casi todos los días"
    ws_ind["A3"].font = MUTED_FONT
    ws_ind["A3"].fill = ALT_FILL
    ws_ind["A3"].alignment = Alignment(vertical="center", indent=1)
    for c in range(1, 9):
        ws_ind.cell(3, c).border = GRID_BORDER
    ws_ind.row_dimensions[3].height = 20

    # Left & Right table headers (row 4)
    left_hdrs = [(1, "Código"), (2, "Ítem oficial en español (Pfizer Inc., 2010 · uso libre sin permiso)"), (3, "T1 (Basal)"), (4, "T2 (Seguim.)")]
    for col_i, txt in left_hdrs:
        cell = ws_ind.cell(4, col_i, txt)
        cell.fill = NAVY_FILL
        cell.font = WHITE_BOLD
        cell.border = GRID_BORDER
        cell.alignment = Alignment(horizontal="center" if col_i != 2 else "left", vertical="center", wrap_text=True)

    right_hdrs = [(6, "Indicador Clínico / Psicométrico"), (7, "T1 (Basal)"), (8, "T2 / Interpretación")]
    for col_i, txt in right_hdrs:
        cell = ws_ind.cell(4, col_i, txt)
        cell.fill = NAVY_FILL
        cell.font = WHITE_BOLD
        cell.border = GRID_BORDER
        cell.alignment = Alignment(horizontal="center" if col_i > 6 else "left", vertical="center", wrap_text=True)
    ws_ind.row_dimensions[4].height = 24

    # PHQ-9 items (rows 5..13)
    for idx, it in enumerate(SPEC["phq9"]["items"], start=5):
        is_i9 = (it["num"] == 9)
        c_code = ws_ind.cell(idx, 1, it["code"])
        c_txt  = ws_ind.cell(idx, 2, it["text_es"])
        c_code.alignment = Alignment(horizontal="center", vertical="center")
        c_txt.alignment  = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c_code.font = ALERT_FONT if is_i9 else BOLD_FONT
        c_txt.font  = ALERT_FONT if is_i9 else REG_FONT
        c_code.fill = ALERT_FILL if is_i9 else (ALT_FILL if idx % 2 == 0 else WHITE_FILL)
        c_txt.fill  = ALERT_FILL if is_i9 else (ALT_FILL if idx % 2 == 0 else WHITE_FILL)
        c_code.border = GRID_BORDER
        c_txt.border  = GRID_BORDER
        for col_i in (3, 4):
            ci = ws_ind.cell(idx, col_i, None)
            ci.fill = INPUT_FILL
            ci.border = INP_BORDER
            ci.font = BOLD_FONT
            ci.alignment = Alignment(horizontal="center", vertical="center")
            ci.protection = Protection(locked=False)
        ws_ind.row_dimensions[idx].height = calc_row_height(it["text_es"], 60, line_pt=13.5, min_pt=21.0)

    # GAD-7 subheader (row 14)
    ws_ind["A14"] = "GAD-7"
    ws_ind["B14"] = "Escala del Trastorno de Ansiedad Generalizada (7 ítems · 0 a 3)"
    ws_ind.merge_cells("B14:D14")
    for c in range(1, 5):
        cell = ws_ind.cell(14, c)
        cell.fill = SUB_FILL
        cell.font = SUB_FONT
        cell.border = GRID_BORDER
        cell.alignment = Alignment(horizontal="center" if c == 1 else "left", vertical="center")
    ws_ind.row_dimensions[14].height = 22

    # GAD-7 items (rows 15..21)
    for idx, it in enumerate(SPEC["gad7"]["items"], start=15):
        c_code = ws_ind.cell(idx, 1, it["code"])
        c_txt  = ws_ind.cell(idx, 2, it["text_es"])
        c_code.alignment = Alignment(horizontal="center", vertical="center")
        c_txt.alignment  = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c_code.font = BOLD_FONT
        c_txt.font  = REG_FONT
        c_code.fill = ALT_FILL if idx % 2 == 0 else WHITE_FILL
        c_txt.fill  = ALT_FILL if idx % 2 == 0 else WHITE_FILL
        c_code.border = GRID_BORDER
        c_txt.border  = GRID_BORDER
        for col_i in (3, 4):
            ci = ws_ind.cell(idx, col_i, None)
            ci.fill = INPUT_FILL
            ci.border = INP_BORDER
            ci.font = BOLD_FONT
            ci.alignment = Alignment(horizontal="center", vertical="center")
            ci.protection = Protection(locked=False)
        ws_ind.row_dimensions[idx].height = calc_row_height(it["text_es"], 60, line_pt=13.5, min_pt=20.0)

    # Clickable dropdown list 0,1,2,3 (allows BOTH mouse dropdown AND keyboard typing!)
    dv_ind = DataValidation(type="list", formula1='"0,1,2,3"', allow_blank=True)
    dv_ind.promptTitle = "Escala 0–3"
    dv_ind.prompt = "0=Ningún día | 1=Varios días | 2=Más de la mitad | 3=Casi todos los días"
    dv_ind.errorTitle = "Valor inválido"
    dv_ind.error = "Seleccione o escriba 0, 1, 2 o 3."
    ws_ind.add_data_validation(dv_ind)
    dv_ind.add("C5:D13")
    dv_ind.add("C15:D21")

    # Right panel: Automatic Clinical Indicators (rows 5..18, Cols F:H) — exact ROUND_HALF_UP & Item-9 block
    phq9_t1_f = '=IF(COUNT(C5:C13)=0,"",IF(ISBLANK(C13),"BLOQ_I9",IF(COUNT(C5:C13)=9,SUM(C5:C13),IF(COUNT(C5:C13)>=7,ROUND(SUM(C5:C13)*9/COUNT(C5:C13),0),"INV"))))'
    phq9_t2_f = '=IF(COUNT(D5:D13)=0,"",IF(ISBLANK(D13),"BLOQ_I9",IF(COUNT(D5:D13)=9,SUM(D5:D13),IF(COUNT(D5:D13)>=7,ROUND(SUM(D5:D13)*9/COUNT(D5:D13),0),"INV"))))'
    phq8_t1_f = '=IF(COUNT(C5:C12)=0,"",IF(COUNT(C5:C12)=8,SUM(C5:C12),IF(COUNT(C5:C12)=7,ROUND(SUM(C5:C12)*8/7,0),"INV")))'
    gad7_t1_f = '=IF(COUNT(C15:C21)=0,"",IF(COUNT(C15:C21)=7,SUM(C15:C21),IF(COUNT(C15:C21)=6,ROUND(SUM(C15:C21)*7/6,0),"INV")))'
    gad7_t2_f = '=IF(COUNT(D15:D21)=0,"",IF(COUNT(D15:D21)=7,SUM(D15:D21),IF(COUNT(D15:D21)=6,ROUND(SUM(D15:D21)*7/6,0),"INV")))'

    summary_rows = [
        (5,  "PHQ-9 Depresión (0–27)", phq9_t1_f, phq9_t2_f),
        (6,  "Nivel de gravedad PHQ-9",
             '=IF(NOT(ISNUMBER(G5)),"",IF(G5<=4,"Mínima o ausente",IF(G5<=9,"Leve",IF(G5<=14,"Moderada",IF(G5<=19,"Moderadamente severa","Severa")))))',
             '=IF(NOT(ISNUMBER(H5)),"",IF(H5<=4,"Mínima o ausente",IF(H5<=9,"Leve",IF(H5<=14,"Moderada",IF(H5<=19,"Moderadamente severa","Severa")))))'),
        (7,  "Percentil Perú / Cali + PROMIS T",
             '=IF(NOT(ISNUMBER(G5)),"",CONCATENATE("P",VLOOKUP(G5,\'03_Tablas_Lookup\'!$A$4:$N$31,13,FALSE)," / P",VLOOKUP(G5,\'03_Tablas_Lookup\'!$A$4:$N$31,14,FALSE)))',
             '=IF(NOT(ISNUMBER(G5)),"",CONCATENATE("PROMIS T = ",VLOOKUP(G5,\'03_Tablas_Lookup\'!$A$4:$E$31,2,FALSE)))'),
        (8,  "ALERTA Ítem 9 (Autolesión)",
             '=IF(ISBLANK(C13),IF(COUNT(C5:C12)>0,"Omitido (verificar)",""),IF(C13>=1,"ALERTA: activar protocolo","Sin marca (0)"))',
             '=IF(ISBLANK(D13),"",IF(D13>=1,"ALERTA T2: activar protocolo","Sin marca T2 (0)"))'),
        (9,  "PHQ-8 sin Ítem 9 (0–24)", phq8_t1_f,
             '=IF(NOT(ISNUMBER(G9)),"",IF(G9>=10,"Cribado positivo (>=10)","Bajo punto de corte (<10)"))'),
        (10, "GAD-7 Ansiedad (0–21)", gad7_t1_f, gad7_t2_f),
        (11, "Nivel de gravedad GAD-7",
             '=IF(NOT(ISNUMBER(G10)),"",IF(G10<=4,"Mínima",IF(G10<=9,"Leve",IF(G10<=14,"Moderada","Severa"))))',
             '=IF(NOT(ISNUMBER(H10)),"",IF(H10<=4,"Mínima",IF(H10<=9,"Leve",IF(H10<=14,"Moderada","Severa"))))'),
        (12, "Percentil NHIS / Cali + PROMIS T",
             '=IF(NOT(ISNUMBER(G10)),"",CONCATENATE("P",VLOOKUP(G10,\'03_Tablas_Lookup\'!$G$4:$Q$25,10,FALSE)," / P",VLOOKUP(G10,\'03_Tablas_Lookup\'!$G$4:$Q$25,11,FALSE)))',
             '=IF(NOT(ISNUMBER(G10)),"",CONCATENATE("PROMIS T = ",VLOOKUP(G10,\'03_Tablas_Lookup\'!$G$4:$K$25,2,FALSE)))'),
        (13, "PHQ-ADS Combinado (0–48)",
             '=IF(AND(ISNUMBER(G5),ISNUMBER(G10)),G5+G10,"")',
             '=IF(AND(ISNUMBER(H5),ISNUMBER(H10)),H5+H10,"")'),
        (14, "Nivel PHQ-ADS",
             '=IF(NOT(ISNUMBER(G13)),"",IF(G13<=9,"Mínimo",IF(G13<=19,"Leve",IF(G13<=29,"Moderado","Severo"))))',
             '=IF(NOT(ISNUMBER(H13)),"",IF(H13<=9,"Mínimo",IF(H13<=19,"Leve",IF(H13<=29,"Moderado","Severo"))))'),
        (15, "Cambio T2–T1 PHQ-9 (RCI = 7)",
             '=IF(AND(ISNUMBER(G5),ISNUMBER(H5)),H5-G5,"")',
             '=IF(NOT(ISNUMBER(G15)),"",IF(AND(G15<=-7,G5>=10,H5<10),"Recuperación fiable",IF(G15<=-7,"Mejora fiable",IF(G15>=7,"Deterioro fiable","Sin cambio fiable"))))'),
        (16, "Cambio T2–T1 GAD-7 (RCI = 6)",
             '=IF(AND(ISNUMBER(G10),ISNUMBER(H10)),H10-G10,"")',
             '=IF(NOT(ISNUMBER(G16)),"",IF(AND(G16<=-6,G10>=10,H10<10),"Recuperación fiable",IF(G16<=-6,"Mejora fiable",IF(G16>=6,"Deterioro fiable","Sin cambio fiable"))))'),
        (17, "Cambio T2–T1 PHQ-ADS (RCI = 10)",
             '=IF(AND(ISNUMBER(G13),ISNUMBER(H13)),H13-G13,"")',
             '=IF(NOT(ISNUMBER(G17)),"",IF(G17<=-10,"Mejora fiable",IF(G17>=10,"Deterioro fiable","Sin cambio fiable")))'),
        (18, "Triaje breve PHQ-2 / GAD-2 (T1)",
             '=IF(AND(ISNUMBER(C5),ISNUMBER(C6)),C5+C6,"")',
             '=IF(AND(ISNUMBER(C15),ISNUMBER(C16)),C15+C16,"")'),
    ]

    for r_i, lbl, f1, f2 in summary_rows:
        is_al = (r_i == 8)
        c_lbl = ws_ind.cell(r_i, 6, lbl)
        c_lbl.font = ALERT_FONT if is_al else BOLD_FONT
        c_lbl.fill = ALERT_FILL if is_al else SUB_FILL
        c_lbl.border = GRID_BORDER
        c_lbl.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        for col_i, form in [(7, f1), (8, f2)]:
            cell = ws_ind.cell(r_i, col_i, form)
            cell.font = ALERT_FONT if is_al else (BOLD_FONT if r_i in (5, 10, 13) else REG_FONT)
            cell.fill = ALERT_FILL if is_al else WHITE_FILL
            cell.border = GRID_BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Compact chart data block (hidden cleanly inside rows 23..26 Cols F:H with subtle styling, or visible mini-table)
    ws_ind["F20"] = "Resumen gráfico (T1 vs T2)"
    ws_ind["G20"] = "T1 (Basal)"
    ws_ind["H20"] = "T2 (Seguim.)"
    style_header_row(ws_ind, 20, 8, start_col=6, height=20)
    chart_links = [
        (21, "PHQ-9 (0–27)", "=IF(ISNUMBER(G5),G5,0)", "=IF(ISNUMBER(H5),H5,0)"),
        (22, "GAD-7 (0–21)", "=IF(ISNUMBER(G10),G10,0)", "=IF(ISNUMBER(H10),H10,0)"),
        (23, "PHQ-ADS (0–48)", "=IF(ISNUMBER(G13),G13,0)", "=IF(ISNUMBER(H13),H13,0)"),
    ]
    for rr, cname, cf1, cf2 in chart_links:
        ws_ind.cell(rr, 6, cname).font = REG_FONT
        ws_ind.cell(rr, 6).border = GRID_BORDER
        ws_ind.cell(rr, 7, cf1).alignment = Alignment(horizontal="center")
        ws_ind.cell(rr, 7).border = GRID_BORDER
        ws_ind.cell(rr, 8, cf2).alignment = Alignment(horizontal="center")
        ws_ind.cell(rr, 8).border = GRID_BORDER
        ws_ind.row_dimensions[rr].height = 18

    # Native Excel BarChart comparing T1 vs T2 anchored cleanly in A23:E31? Better: F25:H33 (or A23:H31)!
    # Let's place a crisp wide BarChart in A23:E31 (left bottom below GAD-7!) AND clinical note in F25:H31 so Page 1 A4 Landscape is 100% balanced!
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.overlap = -15
    chart.title = "Perfil Sintomático (Puntaje): T1 (Basal) vs. T2 (Seguimiento)"
    chart.y_axis.delete = False
    chart.x_axis.delete = False
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 48
    chart.legend.position = "r"
    data_ref = Reference(ws_ind, min_col=7, min_row=20, max_col=8, max_row=23)
    cats_ref = Reference(ws_ind, min_col=6, min_row=21, max_row=23)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.series[0].graphicalProperties.solidFill = NAVY_HEX
    chart.series[1].graphicalProperties.solidFill = ACCENT_HEX
    chart.width = 16.5
    chart.height = 6.8
    ws_ind.add_chart(chart, "A23")

    # Clinical footer card on bottom right (F25:H31)
    ws_ind.merge_cells("F25:H31")
    ws_ind["F25"] = (
        "NOTA CLÍNICA Y VERSIÓN WEB INTERACTIVA\n"
        "• Umbral de relevancia clínica: ≥ 10 en PHQ-9 o GAD-7.\n"
        "• Ítem 9 ≥ 1 activa exploración directa de riesgo independientemente del total.\n"
        "• Para aplicar online por enlace a pacientes/grupos y generar informe PDF automático, visite: https://somosbivec.com/phq-gad/\n"
        "• Este instrumento es de cribado y seguimiento; no constituye diagnóstico clínico."
    )
    ws_ind["F25"].font = Font(name="Calibri", size=8.5, color="334155")
    ws_ind["F25"].fill = ALT_FILL
    ws_ind["F25"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    for rr in range(25, 32):
        for cc in range(6, 9):
            ws_ind.cell(rr, cc).border = GRID_BORDER
        ws_ind.row_dimensions[rr].height = 17.5
    ws_ind.row_dimensions[24].height = 10

    setup_print(ws_ind, orientation="landscape", fit_w=1, fit_h=1, print_area="A1:H31")
    ws_ind.protection.sheet = True

    # ==================================================================
    # 2. Sheet: 00_Guia_Rapida (Zero clipped text, 1-page A4 Portrait)
    # ==================================================================
    ws_g = wb.create_sheet("00_Guia_Rapida")
    ws_g.views.sheetView[0].showGridLines = False
    ws_g.column_dimensions["A"].width = 28
    ws_g.column_dimensions["B"].width = 86

    ws_g.merge_cells("A1:B1")
    ws_g["A1"] = "BIVEC Open Lab · Plantilla Automatizada PHQ-9, PHQ-8, GAD-7 y PHQ-ADS (v1.0)"
    for c in (1, 2):
        ws_g.cell(1, c).fill = NAVY_FILL
        ws_g.cell(1, c).font = TITLE_FONT
        ws_g.cell(1, c).alignment = Alignment(vertical="center", indent=1)
    ws_g.row_dimensions[1].height = 30

    guide_rows = [
        ("Qué incluye este archivo", "1) '00_Informe_Individual_A4': ficha de 1 paciente + seguimiento T1→T2 con desplegables 0–3, gráfico nativo y exportación directa a PDF en 1 hoja A4.\n2) '01_Ingreso_y_Correccion': base grupal de 200 filas para tesis, clínicas o investigación.\n3) '02_Seguimiento_RCI_MCID': calculadora longitudinal 3D (Z_RCI por TRI-EAP + MCID 20 % + aviso Shrout ≤ 7 días).\n4) '03_Tablas_Lookup': tablas normativas y PROsetta Stone protegidas."),
        ("Escala de respuesta (últimas 2 semanas)", "0 = Ningún día  |  1 = Varios días  |  2 = Más de la mitad de los días  |  3 = Casi todos los días. No existen ítems invertidos."),
        ("Celdas editables", "Todas las celdas de fórmulas están protegidas contra borrado accidental (sin contraseña). Ingrese o seleccione respuestas únicamente en las celdas sombreadas en azul suave."),
        ("Regla de prorrateo y seguridad", "PHQ-9 admite hasta 2 ítems faltantes solo si el Ítem 9 fue respondido (si el Ítem 9 se omite, el cálculo se bloquea y pasa a PHQ-8). PHQ-8 y GAD-7 admiten hasta 1 faltante. Cualquier Ítem 9 ≥ 1 activa alerta clínica obligatoria independientemente del puntaje total."),
        ("Versión web y baremos vivos", "Para aplicar el test por enlace a pacientes o grupos, generar informes PDF automáticos y descargar actualizaciones del manual, visite: https://somosbivec.com/phq-gad/"),
        ("Alcance clínico y ético", "Instrumento estandarizado de cribado y seguimiento sintomático para adultos (≥ 18 años). No constituye ni sustituye una entrevista diagnóstica ni una valoración clínica profesional."),
        ("Aviso legal oficial (Pfizer, 2010)", "Los reactivos literales del PHQ-9, PHQ-8 y GAD-7 son de uso libre sin permiso ni regalías, reteniendo Pfizer Inc. la titularidad formal de derechos de autor conforme a su liberación gratuita del 21 de julio de 2010: \"Copyright © Pfizer Inc. All rights reserved. Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.\""),
        ("Citación recomendada (APA 7)", "Imbaquingo Castro, J. A. (2026). Manual Técnico: Escalas de Depresión y Ansiedad PHQ-9 y GAD-7 en Español (incluye PHQ-8 y Escala Combinada PHQ-ADS) (Manual Técnico BIVEC-MT-02, Versión 1.0). BIVEC Open Lab. https://somosbivec.com/phq-gad/"),
    ]
    for r_i, (k, v) in enumerate(guide_rows, start=3):
        ck = ws_g.cell(r_i, 1, k)
        cv = ws_g.cell(r_i, 2, v)
        ck.font = SUB_FONT
        ck.fill = SUB_FILL
        ck.border = GRID_BORDER
        ck.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True, indent=1)
        cv.font = LINK_FONT if "somosbivec.com/phq-gad/" in v and r_i == 7 else REG_FONT
        cv.fill = WHITE_FILL
        cv.border = GRID_BORDER
        cv.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        if r_i == 7:
            cv.hyperlink = "https://somosbivec.com/phq-gad/"
        ws_g.row_dimensions[r_i].height = calc_row_height(v, 82, line_pt=14.5, min_pt=26.0)

    setup_print(ws_g, orientation="portrait", fit_w=1, fit_h=1, print_area="A1:B10")
    ws_g.protection.sheet = True

    # ==================================================================
    # 3. Sheet: 03_Tablas_Lookup (exact A:E and G:K for parity + M:Q percentiles!)
    # ==================================================================
    ws_lu = wb.create_sheet("03_Tablas_Lookup")
    ws_lu["A1"] = "TABLAS DE REFERENCIA DETERMINISTAS — PROsetta Stone (2014) + TRI-EAP + Percentiles Hispanos Estratificados (BIVEC v1.0)"
    ws_lu["A1"].font = HDR_FONT

    phq_headers = ["PHQ9_Raw", "PROMIS_T_Choi2014", "PROMIS_SE", "EAP_Theta_PE25", "EAP_SE_PE25"]
    for idx, h in enumerate(phq_headers, 1):
        ws_lu.cell(row=3, column=idx, value=h)
    style_header_row(ws_lu, 3, 5)
    eap_p = {r["raw"]: r for r in LOCK["irt_grm_eap_personfit"]["phq9_ENDES_PE_2025"]["eap_sum_table"]}
    ns_p = LOCK["norms_lifespan_who5_drift"]["norms_stratified"]["phq9"]
    p_pe25 = {r["raw"]: round(r["pct"], 1) for r in ns_p["ENDES_PE_2025_general"]["midrank_table"]}
    p_cali = {r["raw"]: round(r["pct"], 1) for r in ns_p["CALI_ADULT_selfreport"]["midrank_table"]}

    for i, r in enumerate(SPEC["phq9"]["prosetta_promis_crosswalk"], start=4):
        rw = r["raw"]
        ws_lu.cell(row=i, column=1, value=rw)
        ws_lu.cell(row=i, column=2, value=r["promis_t"])
        ws_lu.cell(row=i, column=3, value=r["se"])
        ws_lu.cell(row=i, column=4, value=eap_p[rw]["theta_eap"])
        ws_lu.cell(row=i, column=5, value=eap_p[rw]["se_theta"])
        ws_lu.cell(row=i, column=13, value=p_pe25[rw])
        ws_lu.cell(row=i, column=14, value=p_cali[rw])

    ws_lu.cell(row=3, column=13, value="Pct_PE_ENDES25")
    ws_lu.cell(row=3, column=14, value="Pct_CO_Cali22")
    style_header_row(ws_lu, 3, 14, start_col=13)

    gad_headers = ["GAD7_Raw", "PROMIS_T_Schalet2014", "PROMIS_SE", "EAP_Theta_NHIS", "EAP_SE_NHIS"]
    for idx, h in enumerate(gad_headers, 7):
        ws_lu.cell(row=3, column=idx, value=h)
    style_header_row(ws_lu, 3, 11, start_col=7)

    eap_g = {r["raw"]: r for r in LOCK["irt_grm_eap_personfit"]["gad7_NHIS_US_ES"]["eap_sum_table"]}
    ns_g = LOCK["norms_lifespan_who5_drift"]["norms_stratified"]["gad7"]
    g_nhis = {r["raw"]: round(r["pct"], 1) for r in ns_g["NHIS_US_ES_weighted"]["midrank_table"]}
    g_cali = {r["raw"]: round(r["pct"], 1) for r in ns_g["CALI_ADULT_selfreport"]["midrank_table"]}

    for i, r in enumerate(SPEC["gad7"]["prosetta_promis_crosswalk"], start=4):
        rw = r["raw"]
        ws_lu.cell(row=i, column=7, value=rw)
        ws_lu.cell(row=i, column=8, value=r["promis_t"])
        ws_lu.cell(row=i, column=9, value=r["se"])
        ws_lu.cell(row=i, column=10, value=eap_g[rw]["theta_eap"])
        ws_lu.cell(row=i, column=11, value=eap_g[rw]["se_theta"])
        ws_lu.cell(row=i, column=16, value=g_nhis[rw])
        ws_lu.cell(row=i, column=17, value=g_cali[rw])

    ws_lu.cell(row=3, column=16, value="Pct_US_NHIS_ES")
    ws_lu.cell(row=3, column=17, value="Pct_CO_Cali22")
    style_header_row(ws_lu, 3, 17, start_col=16)
    autofit(ws_lu)
    setup_print(ws_lu, orientation="landscape", fit_w=1, fit_h=1)
    ws_lu.protection.sheet = True

    # ==================================================================
    # 4. Sheet: 01_Ingreso_y_Correccion (200-row batch table — exact parity!)
    # ==================================================================
    ws1 = wb.create_sheet("01_Ingreso_y_Correccion", 2)
    ws1["A1"] = "BIVEC Open Lab — Base Grupal Automatizada (200 filas): PHQ-9, PHQ-8, GAD-7 y PHQ-ADS (v1.0 · ROUND_HALF_UP · Sin Macros)"
    ws1["A1"].font = HDR_FONT
    ws1["A2"] = "Ingrese o seleccione respuestas 0–3 en las columnas azules B..Q. Ítem 9 omitido bloquea el prorrateo de PHQ-9 (pasa a PHQ-8). Cita: Imbaquingo Castro (2026), BIVEC Open Lab · https://somosbivec.com/phq-gad/"
    ws1["A2"].font = MUTED_FONT

    cols = [
        "ID_Caso",
        "PHQ1", "PHQ2", "PHQ3", "PHQ4", "PHQ5", "PHQ6", "PHQ7", "PHQ8", "PHQ9",
        "GAD1", "GAD2", "GAD3", "GAD4", "GAD5", "GAD6", "GAD7",
        "PHQ9_Total", "PHQ9_Banda", "PHQ8_Total", "GAD7_Total", "GAD7_Banda",
        "PHQ_ADS16", "PHQ_ADS16_Banda", "Cuadrante", "Alerta_Item9",
        "Algoritmo_Dual_DSM", "PROMIS_T_PHQ9", "PROMIS_T_GAD7", "EAP_Theta_PHQ9", "EAP_Theta_GAD7"
    ]
    for idx, h in enumerate(cols, 1):
        ws1.cell(row=4, column=idx, value=h)
    style_header_row(ws1, 4, len(cols))

    samples = [
        ("EJ-01_Asintomatico", [0,0,0,0,0,0,0,0,0], [0,0,0,0,0,0,0]),
        ("EJ-02_Prorrateo_HalfUp", [2,2,2,2,2,2,0,None,0], [2,2,2,1,1,1,None]),
        ("EJ-03_Bloqueo_Item9", [2,2,2,2,1,1,1,1,None], [1,1,1,1,0,0,0]),
        ("EJ-04_Somatico_SinNuclear", [0,1,3,3,2,0,1,2,0], [1,1,1,1,0,0,0]),
        ("EJ-05_Comorbido_AlertaI9", [2,2,2,2,2,2,2,1,1], [3,3,2,2,2,2,2]),
    ]

    for r in range(5, 205):
        ws1.cell(row=r, column=1).fill = INPUT_FILL
        ws1.cell(row=r, column=1).border = INP_BORDER
        ws1.cell(row=r, column=1).protection = Protection(locked=False)
        for col_i in range(2, 18):
            ci = ws1.cell(row=r, column=col_i)
            ci.fill = INPUT_FILL
            ci.border = INP_BORDER
            ci.alignment = Alignment(horizontal="center")
            ci.protection = Protection(locked=False)
        if r - 5 < len(samples):
            sid, pv, gv = samples[r - 5]
            ws1.cell(row=r, column=1, value=sid)
            for j, val in enumerate(pv):
                if val is not None:
                    ws1.cell(row=r, column=2 + j, value=val)
            for j, val in enumerate(gv):
                if val is not None:
                    ws1.cell(row=r, column=11 + j, value=val)

        ws1.cell(row=r, column=18, value=f'=IF(COUNT(B{r}:J{r})=0,"",IF(ISBLANK(J{r}),"BLOQ_I9",IF(COUNT(B{r}:J{r})=9,SUM(B{r}:J{r}),IF(COUNT(B{r}:J{r})>=7,ROUND(SUM(B{r}:J{r})*9/COUNT(B{r}:J{r}),0),"INV"))))')
        ws1.cell(row=r, column=19, value=f'=IF(NOT(ISNUMBER(R{r})),"",IF(R{r}<=4,"Mínima o ausente",IF(R{r}<=9,"Leve",IF(R{r}<=14,"Moderada",IF(R{r}<=19,"Moderadamente severa","Severa")))))')
        ws1.cell(row=r, column=20, value=f'=IF(COUNT(B{r}:I{r})=0,"",IF(COUNT(B{r}:I{r})=8,SUM(B{r}:I{r}),IF(COUNT(B{r}:I{r})=7,ROUND(SUM(B{r}:I{r})*8/7,0),"INV")))')
        ws1.cell(row=r, column=21, value=f'=IF(COUNT(K{r}:Q{r})=0,"",IF(COUNT(K{r}:Q{r})=7,SUM(K{r}:Q{r}),IF(COUNT(K{r}:Q{r})=6,ROUND(SUM(K{r}:Q{r})*7/6,0),"INV")))')
        ws1.cell(row=r, column=22, value=f'=IF(NOT(ISNUMBER(U{r})),"",IF(U{r}<=4,"Mínima",IF(U{r}<=9,"Leve",IF(U{r}<=14,"Moderada","Severa"))))')
        ws1.cell(row=r, column=23, value=f'=IF(AND(ISNUMBER(R{r}),ISNUMBER(U{r})),R{r}+U{r},"")')
        ws1.cell(row=r, column=24, value=f'=IF(NOT(ISNUMBER(W{r})),"",IF(W{r}<=9,"Mínimo",IF(W{r}<=19,"Leve",IF(W{r}<=29,"Moderado","Severo"))))')
        ws1.cell(row=r, column=25, value=f'=IF(AND(ISNUMBER(R{r}),ISNUMBER(U{r})),IF(AND(R{r}<10,U{r}<10),"Q1 Sin malestar",IF(AND(R{r}>=10,U{r}<10),"Q2 Depresión pura",IF(AND(R{r}<10,U{r}>=10),"Q3 Ansiedad pura","Q4 Comorbilidad mixta"))),"")')
        ws1.cell(row=r, column=26, value=f'=IF(ISBLANK(J{r}),IF(COUNT(B{r}:I{r})>0,"OMITIDO_VERIFICAR",""),IF(J{r}>=1,"ALERTA_SEGURIDAD","Sin marca"))')
        ws1.cell(row=r, column=27, value=f'=IF(NOT(ISNUMBER(R{r})),"",IF(R{r}<10,"Bajo umbral (<10)",IF(OR(B{r}>=2,C{r}>=2),"Nuclear DSM-5 presente","SOMATICO_SIN_NUCLEAR (Bit 64)")))')
        ws1.cell(row=r, column=28, value=f'=IF(ISNUMBER(R{r}),VLOOKUP(R{r},\'03_Tablas_Lookup\'!$A$4:$E$31,2,FALSE),"")')
        ws1.cell(row=r, column=29, value=f'=IF(ISNUMBER(U{r}),VLOOKUP(U{r},\'03_Tablas_Lookup\'!$G$4:$K$25,2,FALSE),"")')
        ws1.cell(row=r, column=30, value=f'=IF(ISNUMBER(R{r}),VLOOKUP(R{r},\'03_Tablas_Lookup\'!$A$4:$E$31,4,FALSE),"")')
        ws1.cell(row=r, column=31, value=f'=IF(ISNUMBER(U{r}),VLOOKUP(U{r},\'03_Tablas_Lookup\'!$G$4:$K$25,4,FALSE),"")')

    dv_grp = DataValidation(type="list", formula1='"0,1,2,3"', allow_blank=True)
    ws1.add_data_validation(dv_grp)
    dv_grp.add("B5:Q204")
    ws1.freeze_panes = "B5"
    autofit(ws1, min_w=8, max_w=24)
    setup_print(ws1, orientation="landscape", fit_w=1, fit_h=0)
    ws1.protection.sheet = True

    # ==================================================================
    # 5. Sheet: 02_Seguimiento_RCI_MCID (50-row 3D longitudinal)
    # ==================================================================
    ws2 = wb.create_sheet("02_Seguimiento_RCI_MCID", 3)
    ws2["A1"] = "Calculadora Longitudinal 3D: Z_RCI Individualizado por TRI-EAP + MCID (20 %, Kounali 2022) + Sesgo de Elevación Inicial (Shrout 2018)"
    ws2["A1"].font = HDR_FONT
    s2_hdrs = [
        "ID_Paciente", "Escala (PHQ9/GAD7)", "Punt_T1", "Punt_T2", "Dias_T1_T2",
        "Delta_Bruto", "Reduccion_%", "MCID_20%", "Respuesta_50%", "Remision_<10",
        "Theta_T1", "SE_T1", "Theta_T2", "SE_T2", "Z_RCI_TRI", "Estado_TRI_95%", "Alerta_Shrout_<=7d"
    ]
    for idx, h in enumerate(s2_hdrs, 1):
        ws2.cell(row=3, column=idx, value=h)
    style_header_row(ws2, 3, len(s2_hdrs))

    long_ex = [
        ("PAC-001", "PHQ9", 18, 7, 28),
        ("PAC-002", "PHQ9", 16, 12, 4),
        ("PAC-003", "PHQ9", 6, 17, 28),
        ("PAC-004", "GAD7", 15, 6, 35),
    ]
    for r in range(4, 54):
        for col_i in range(1, 6):
            ci = ws2.cell(row=r, column=col_i)
            ci.fill = INPUT_FILL
            ci.border = INP_BORDER
            ci.alignment = Alignment(horizontal="center")
            ci.protection = Protection(locked=False)
        if r - 4 < len(long_ex):
            for c_i, val in enumerate(long_ex[r - 4], 1):
                ws2.cell(row=r, column=c_i, value=val)
        ws2.cell(row=r, column=6, value=f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(D{r})),D{r}-C{r},"")')
        ws2.cell(row=r, column=7, value=f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(D{r}),C{r}>0),ROUND(100*(C{r}-D{r})/C{r},1),"")')
        ws2.cell(row=r, column=8, value=f'=IF(ISNUMBER(G{r}),IF(G{r}>=20,"Sí (>=20%)","No"),"")')
        ws2.cell(row=r, column=9, value=f'=IF(ISNUMBER(G{r}),IF(G{r}>=50,"Sí (>=50%)","No"),"")')
        ws2.cell(row=r, column=10, value=f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(D{r})),IF(AND(C{r}>=10,D{r}<10),"Remisión","No"),"")')
        ws2.cell(row=r, column=11, value=f'=IF(ISNUMBER(C{r}),IF(B{r}="PHQ9",VLOOKUP(C{r},\'03_Tablas_Lookup\'!$A$4:$E$31,4,FALSE),VLOOKUP(C{r},\'03_Tablas_Lookup\'!$G$4:$K$25,4,FALSE)),"")')
        ws2.cell(row=r, column=12, value=f'=IF(ISNUMBER(C{r}),IF(B{r}="PHQ9",VLOOKUP(C{r},\'03_Tablas_Lookup\'!$A$4:$E$31,5,FALSE),VLOOKUP(C{r},\'03_Tablas_Lookup\'!$G$4:$K$25,5,FALSE)),"")')
        ws2.cell(row=r, column=13, value=f'=IF(ISNUMBER(D{r}),IF(B{r}="PHQ9",VLOOKUP(D{r},\'03_Tablas_Lookup\'!$A$4:$E$31,4,FALSE),VLOOKUP(D{r},\'03_Tablas_Lookup\'!$G$4:$K$25,4,FALSE)),"")')
        ws2.cell(row=r, column=14, value=f'=IF(ISNUMBER(D{r}),IF(B{r}="PHQ9",VLOOKUP(D{r},\'03_Tablas_Lookup\'!$A$4:$E$31,5,FALSE),VLOOKUP(D{r},\'03_Tablas_Lookup\'!$G$4:$K$25,5,FALSE)),"")')
        ws2.cell(row=r, column=15, value=f'=IF(AND(ISNUMBER(K{r}),ISNUMBER(M{r})),ROUND((M{r}-K{r})/SQRT(L{r}^2+N{r}^2),3),"")')
        ws2.cell(row=r, column=16, value=f'=IF(ISNUMBER(O{r}),IF(O{r}<=-1.96,"Mejora fiable (95%)",IF(O{r}>=1.96,"Deterioro fiable (95%)","Sin cambio fiable")),"")')
        ws2.cell(row=r, column=17, value=f'=IF(ISNUMBER(E{r}),IF(E{r}<=7,"AVISO: Intervalo <=7d (Shrout 2018)","Intervalo adecuado"),"")')

    dv_sc = DataValidation(type="list", formula1='"PHQ9,GAD7"', allow_blank=True)
    ws2.add_data_validation(dv_sc)
    dv_sc.add("B4:B53")
    ws2.freeze_panes = "B4"
    autofit(ws2)
    setup_print(ws2, orientation="landscape", fit_w=1, fit_h=0)
    ws2.protection.sheet = True

    out1 = OUT_DIR / "BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx"
    wb.save(out1)
    print(f">>> SAVED {out1}")


def build_norms_workbook():
    wb = Workbook()

    ws1 = wb.active
    ws1.title = "01_Baremos_Estratificados"
    with (ROOT / "lock" / "open_norms_es.csv").open(encoding="utf-8") as f:
        rows = list(csv.reader(f))
    for r_i, row in enumerate(rows, 1):
        for c_i, val in enumerate(row, 1):
            try:
                v = int(val) if r_i > 1 and c_i in (4, 7) else (float(val) if r_i > 1 and c_i in (5, 6, 8, 9, 10, 11, 12) and val not in ("", "NA") else val)
            except ValueError:
                v = val
            ws1.cell(row=r_i, column=c_i, value=v)
    style_header_row(ws1, 1, len(rows[0]))
    ws1.freeze_panes = "A2"
    autofit(ws1)
    setup_print(ws1, orientation="landscape", fit_w=1, fit_h=0)

    ws2 = wb.create_sheet("02_Crosswalk_WHO5_PHQ8_ES")
    with (ROOT / "lock" / "crosswalk_phq8_who5_es.csv").open(encoding="utf-8") as f:
        rows2 = list(csv.reader(f))
    for r_i, row in enumerate(rows2, 1):
        for c_i, val in enumerate(row, 1):
            try:
                v = float(val) if r_i > 1 and c_i not in (1, 5) else val
            except ValueError:
                v = val
            ws2.cell(row=r_i, column=c_i, value=v)
    style_header_row(ws2, 1, len(rows2[0]))
    ws2.freeze_panes = "A2"
    autofit(ws2)
    setup_print(ws2, orientation="landscape", fit_w=1, fit_h=1)

    ws3 = wb.create_sheet("03_CicloVital_18_85_PE25")
    hdr3 = ["Sexo", "Edad", "P50", "P75", "P85", "P90", "P95"]
    for idx, h in enumerate(hdr3, 1):
        ws3.cell(row=1, column=idx, value=h)
    style_header_row(ws3, 1, 7)
    r_i = 2
    for sx, lst in LOCK["norms_lifespan_who5_drift"]["lifespan_norms_pe2025_phq9"].items():
        for pt in lst:
            ws3.cell(row=r_i, column=1, value="Hombres" if sx == "M" else "Mujeres")
            ws3.cell(row=r_i, column=2, value=pt["age"])
            ws3.cell(row=r_i, column=3, value=pt["P50"])
            ws3.cell(row=r_i, column=4, value=pt["P75"])
            ws3.cell(row=r_i, column=5, value=pt["P85"])
            ws3.cell(row=r_i, column=6, value=pt["P90"])
            ws3.cell(row=r_i, column=7, value=pt["P95"])
            r_i += 1
    ws3.freeze_panes = "A2"
    autofit(ws3)
    setup_print(ws3, orientation="portrait", fit_w=1, fit_h=1)

    ws4 = wb.create_sheet("04_Potencia_MonteCarlo_10k")
    with (ROOT / "lock" / "montecarlo_power_zero_inflated.csv").open(encoding="utf-8") as f:
        rows4 = list(csv.reader(f))
    for r_i, row in enumerate(rows4, 1):
        for c_i, val in enumerate(row, 1):
            try:
                v = float(val) if r_i > 1 and c_i >= 3 else val
            except ValueError:
                v = val
            ws4.cell(row=r_i, column=c_i, value=v)
    style_header_row(ws4, 1, len(rows4[0]))
    ws4.freeze_panes = "A2"
    autofit(ws4)
    setup_print(ws4, orientation="landscape", fit_w=1, fit_h=1)

    out2 = OUT_DIR / "BIVEC_PHQ9_GAD7_Baremos_y_RCI_v1.0.xlsx"
    wb.save(out2)
    print(f">>> SAVED {out2}")


if __name__ == "__main__":
    build_automated_workbook()
    build_norms_workbook()
