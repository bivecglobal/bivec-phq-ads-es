# AUDIT_LOG.md — Registro Estricto de Verificación, Bloqueos y Compuertas

**Proyecto:** Manual Técnico Unificado PHQ-9, GAD-7, PHQ-8 y PHQ-ADS en Español (`BIVEC-MT-02 · v1.0 Reproducible`)  
**Autor responsable:** Jaime Alexander Imbaquingo Castro (`ORCID: 0009-0001-3526-946X`)  
**Entidad editora:** BIVEC Open Lab (`https://somosbivec.com/phq-gad/`)

---

## Principio de Control (Contrato Nivel 0)
Ninguna tabla empírica, baremo, carga factorial, parámetro TRI, prevalencia, DOI o código LOINC puede inferirse ni fabricarse. Todo archivo crudo lleva trazabilidad SHA-256 en `data/raw/manifest_sources.json`; toda divergencia `> 0,5 pp` frente a notas oficiales (INE, INEI, CDC) detiene el pipeline hasta su diagnóstico documentado.

---

## Bitácora cronológica

### 2026-12-15 — Compuerta 1 (Infraestructura, R 4.5.1 y Verificación de Referentes)
- **Entorno verificado:** Windows + `R 4.5.1 (2025-06-13 ucrt)` en `C:\Program Files\R\R-4.5.1\bin\Rscript.exe` + Python 3.13 + Node.js. Instalación en curso de paquetes CRAN binarios (`lavaan`, `mirt`, `survey`, `psych`, `qgraph`, `sirt`, `metafor`, `quantreg`, `gamlss`, `cNORM`, `arrow`, `boot`, `data.table`, `ggplot2`, `svglite`).
- **Corrección PROsetta Stone (Choi et al., 2014) verificada contra fuente primaria:**
  - `PHQ-9 = 13` corregido de `63.4` → **`63.5`** (`EE = 3.2`).
  - `PHQ-9 = 14` corregido de `64.6` → **`64.7`** (`EE = 3.2`).
- **Estándares 2025–2026 verificados contra fuentes primarias:**
  - COSMIN Reporting Guideline 2.0: Gagnier, J. J., de Arruda, G. T., Terwee, C. B., & Mokkink, L. B. (2025). *Quality of Life Research*, 34(7), 1901–1911. DOI `10.1007/s11136-025-03950-x`.
  - LOINC verificados: `44249-1` (PHQ-9 panel), `44261-6` (PHQ-9 total score — verificar junto a ítems individuales), `69737-5` (GAD-7 panel), `70274-6` (GAD-7 total score).
- **Licenciamiento actualizado:** Separación explícita `CC BY 4.0` (manual, baremos y figuras, citando Cláusula de No Endoso Sección 2(a)(6)) + `MIT` (código, paquetes R/Python, Jamovi, Excel, SPSS, JS y FHIR) + dominio público Pfizer (21 de julio de 2010) para reactivos literales sin alteración.
- **Descubrimiento de microdatos oficiales adicionales:**
  - `NHIS 2025`: confirmado en `https://ftp.cdc.gov/pub/health_statistics/nchs/datasets/NHIS/2025/` (`adult25csv.zip`, `paradata25csv.zip`).
  - `HN_ADULT` (Honduras, `n = 381`, PHQ-9 + GAD-7 + SSS-8): nota preliminar de búsqueda señaló DOI `10.5281/zenodo.15676606`, posteriormente resuelto vía API de Zenodo como el registro real `10.5281/zenodo.24543189` bajo acceso restringido (`HTTP 403`) y excluido en Compuerta 2.
  - `ESdE 2023`, `ESdE 2025` (publicada oct. 2026, `16,2 %` cuadros depresivos ≥ 15 años) y `EESE 2020`: confirmados en INE / Ministerio de Sanidad España (en proceso de resolución de URLs directas `.zip`).
  - `ENDES Perú` (`CSALUD01`, `QS700A–QS700I`, `PESO15_AMAS`): confirmado en INEI Perú (en proceso de resolución de URLs directas `.zip`).
  - `ES_CLIN_OUT` (Figshare España HCL-32/MDQ/PHQ-9): en proceso de verificación vía API de Figshare.


### 2026-12-15 — Compuerta 2 y 3 (Microdatos Oficiales + Benchmark Audit Gate PASSED ≤ 0,04 pp)
- **Inventario criptográfico congelado:** 33 archivos oficiales registrados con SHA-256 en `data/raw/manifest_sources.json` (164,92 MB).
- **Exclusión documentada (Contrato 0.1):** Zenodo `10.5281/zenodo.24543189` (Honduras PHQ-9/GAD-7/SSS-8) verificado vía API como `access_right: restricted` (`HTTP 403`). Excluido sin sustitución sintética.
- **Corrección crítica ENDES Perú (`Diccionario - CSALUD01.pdf`):** Confirmado mapeo no secuencial `PHQ6 = QS700I`, `PHQ7 = QS700F`, `PHQ8 = QS700G`, `PHQ9 = QS700H`, `DIFF_FUNC = QS702`. Ingestados **191.905 protocolos PHQ-9 completos (≥ 15 años)** a través de 6 olas oficiales (2018, 2020, 2022, 2023, 2024, 2025).
- **Corrección crítica INE España (`EESE 2020`, `ESdE 2023`, `ESdE 2025` — 64.745 filas totales):** Microdatos públicos suprimen ítems individuales por secreto estadístico y publican `SEVERIDAD_DEPRESIVA` (bandas PHQ-8), `CUADROS_DEPRESIVOS` e `INDICE_BIENESTAR` (`WHO-5` 0–100 exacto en 2023 y 2025). Se prohíbe explícitamente fabricar AFC de ítems sobre ESdE.
- **Resultado Hard Benchmark Audit Gate (`06_benchmark_audit.R`, tolerancia ≤ 0,50 pp):**
  - `ESDE_ES_2023` cuadro activo ≥ 15a: Oficial `14,60 %` vs. Calculado **`14,62 %`** (`+0,02 pp`, `n = 20.333`) — **PASS**.
  - `ESDE_ES_2025` cuadro activo ≥ 15a: Oficial `16,20 %` vs. Calculado **`16,24 %`** (`+0,04 pp`, `n = 20.387`) — **PASS**.
  - `EESE_ES_2020` cuadro activo ≥ 15a: Oficial `5,40 %` vs. Calculado **`5,36 %`** (`-0,04 pp`, `n = 21.908`) — **PASS**.
  - `ENDES_PE_2018` PHQ-9 ≥ 10 (≥ 15a, `svydesign` complejo): Oficial `6,20 %` vs. Calculado **`6,22 %`** (`+0,02 pp`, `n = 34.291`) — **PASS**.
- **Validación clínica empírica adicional:** `Figshare 30944546` (`n = 370` ambulatorios psiquiátricos España) ingestado limpiamente para la auditoría empírica de la Trampa Bipolar.


### 2026-12-15 — Compuerta 4, 5 y 6 (Motor R WLSMV/TRI-EAP/WHO-5/MC10k + Paridad 0,0000 en 1.028 pruebas)
- **Corrección crítica #2 en ENDES Perú (`QS702`):** Verificada codificación inversa en `Diccionario - CSALUD01.pdf` (`1 = Mucho, 2 = Poco, 3 = Nada`). Tras recodificación estricta, `svyglm` converge sin avisos (`n = 28.438`: 50 % alguna dificultad en `PHQ-9 = 4,4`, 50 % mucha dificultad en `PHQ-9 = 16,1`).
- **Identificación Bifactor `WLSMV` (`std.lv = TRUE`):** Todos los modelos 1F, 2F, Bifactor Simétrico y Bifactor S-1 convergieron al 100 % con `heywood = FALSE` en los 4 estratos (`CALI_ADULT`, `CALI_UNIV`, `MX_MED`, `NHIS_ES`).
- **Lock congelado (`lock/psychometric_results.lock.json`):** `275.908` protocolos hispanos oficiales verificados; `0` inflación por agrupación (`test_anti_inflation.py` PASS); `816` filas en `open_norms_es.csv/.parquet`.
- **Paridad determinista `ROUND_HALF_UP` (Contrato 0.4):** Durante el fuzzing de 1.000 casos se detectó y corrigió redondeo bancario residual en `pct_reduction` (`6,25 %`: `6,2` vs. `6,3`). Tras alinear `ROUND_HALF_UP` en todos los cálculos decimales, **28/28 Vectores Dorados y 1.000/1.000 protocolos aleatorios** pasaron con tolerancia **`0,0000`** entre Lock, Python (`bivec-phq`), R (`bivecphq`), JavaScript (`phq_gad_engine.js`), Excel y SPSS.
- **Evaluación de agentes (`lock/bivec_clinical_eval.jsonl`):** `50/50` viñetas clínicas verificadas; `30` códigos LOINC (`22` de panel/ítem/total + `8` códigos de respuesta `LA6568-5`..`LA6575-0`) + recursos HL7 FHIR R4 verificados; `50/50` filas PROsetta Stone verificadas (`13 → 63,5`, `14 → 64,7`).

### 2026-12-15 — Compuerta 7 y Remediación Post-Auditoría Ciega PhD (14/14 Hallazgos Cerrados)
- **Auditoría ciega inicial (revisor PhD en psicometría, COSMIN 2.0 / CET-R):** Identificó 14 hallazgos críticos y metodológicos sobre la compilación v1 (`7,2/10`). Todos fueron remediados desde el código R/Python primario y verificados en CI:
  1. **Integridad criptográfica viva del lock:** `analysis/10_export_lock_json.R` escribe atómicamente `lock/psychometric_results.lock.sha256` mediante `tools::sha256sum()` (`4fff27d62bb4723e4b0745b828310a3734dac2ca6ff6dca672787d6608c9fb51`), validado en vivo por `tests/test_anti_inflation.py`.
  2. **DIF ordinal real (sin degradación binaria):** `analysis/03_invariance_dmacs_dif.R` actualizado a regresión logística ordinal de momios proporcionales `MASS::polr` sobre las 4 categorías intactas `0..3` (`27/27` contrastes `ΔR² < 0,035`, `PHQ8` `0,0013–0,0026`; `PHQ9` `OR = 2,66–2,80` en básica/≥60a), blindado en CI contra regresiones.
  3. **Invarianza balanceada 1:1 y `d_MACS` en los 3 pares:** Añadida sensibilidad balanceada 1:1 (`n = 1.270` vs. `1.270`, Yoon y Lai 2018: `ΔCFI = -0,0033`, `Max d_MACS = 0,385`) y evaluación completa de todos los pares en 3 grupos (`PHQ-9` `CALI_UNIV_vs_MX_MED` `0,465`; `GAD-7` `CALI_ADULT_vs_MX_MED` `0,441`, `ETS = -0,568`).
  4. **Ajuste de personas `Zh` sin dilución por ceros:** `analysis/04_irt_grm_eap_personfit.R` filtra explícitamente perfiles no extremos (`0 < raw < max_raw`), reportando tasas no extremas (`1,79 %–4,25 %` PHQ-9; `2,72 %–5,70 %` GAD-7) junto a tasas totales.
  5. **Transparencia Bifactor Simétrico vs. Bifactor (S-1):** Tabla 6 reporta ambos modelos (`Eid et al., 2017`) declarando el fenómeno `bipolar_s_dep` en 3/4 estratos simétricos y su resolución limpia en `Bifactor (S-1)` (`CFI = 0,974–0,994`, `ω_H = 0,864–0,943`).
  6. **Simulación Monte Carlo estocástica calibrada (10.000 iter.):** Corregido el sesgo de discretización en `d = 0,30` (`N = 176` vs. G*Power `175`, razón `1,01x`) con heterogeneidad terapéutica individual, redondeo estocástico de Bernoulli y verificación de potencia no paramétrica de Wilcoxon (`≥ 80,0 %` real garantizado).
  7. **Puente WHO-5 ↔ PHQ-8 estratificado por ola:** Reportados explícitamente `ESdE 2023` (`equipercentil = 52`, `Sens ≤50 = 57,7 %`) y `ESdE 2025` (`equipercentil = 44`, `Sens ≤50 = 72,4 %`) ante el cambio parcial de modo documentado por el INE.
  8. **Citas APA 7 nativas y verificación bibliográfica:** Eliminado `full: true`; `71/71` referencias en `spec/references_verified.bib` (UTF-8 limpio, 0 escapes rotos, corregidos `Caldichoury, Nicole` y `Quiñonez-Freire 2021` + 12 referencias primarias añadidas) están citadas en prosa mediante `@clave`.
  9. **Alineación numérica 100 % viva y `ROUND_HALF_UP`:** `src/build_manual_v2_typst.py` usa `Decimal(..., ROUND_HALF_UP)` (0 `-0,00`, 0 redondeo bancario), calcula dinámicamente `Z_RCI = -2,70 / -0,98 / +2,74`, `N = 191.727`, mínimo de ciclo vital a los 35 años, desglose lingüístico (`264.011` español estricto + `11.897` EE. UU. inglés), nota `ENDES 28.599 vs 28.438`, sección `§9.3 Limitaciones Metodológicas` y numeración exacta de las 14 tablas y 6 figuras.
  10. **FHIR R4 + Eval LLM vivo:** Añadidos 4 códigos LOINC oficiales de respuesta (`LA6572-7`, `LA6573-5`, `LA6575-0`, `LA6574-3`) para `PHQ_DIFF` (`69722-7`), `50/50` viñetas autocontenidas en `lock/bivec_clinical_eval.jsonl` con recomputación en vivo de `40/40` viñetas contra `bivec_phq.scorer` (`0,0000` deriva).
  11. **Verificación final 7/7 CI GREEN:** `test_prosetta_reference`, `test_fhir_schema` (30 LOINC), `test_anti_inflation`, `test_clinical_eval_jsonl`, `test_parity_all_platforms` (1.028 pruebas), `lint_anti_ai` (`0` issues, `SD = 25,56`) y `test_pdf_visual_qa` (`0` errores en los 5 PDFs: Monografía 23 pág. + 4 Anexos).

### 2026-12-15 — Re-Auditoría Ciega Final PhD (Ronda 2): APROBADO PARA PUBLICACIÓN (`9,6 / 10`) + Pulido Final
- **Dictamen ciego Ronda 2 (`ad87e214`):** `14/14` hallazgos críticos/metodológicos de Ronda 1 verificados en disco como **CERRADOS**; calificación global ascendió de `7,2/10` → **`9,6 / 10`** (Trazabilidad `9,8`, Rigor Psicométrico `9,5`, Epidemiología Clínica `9,5`, Citas/COSMIN `9,5`, Artesanía Editorial/FHIR `9,6`).
- **Cierre de los 6 micro-detalles cosméticos de Ronda 2:**
  - Sincronizado tope `ω_H` de `Bifactor (S-1)` a `0,864–0,944` en nota y prosa de Tabla 6 (coincidencia exacta `ROUND_HALF_UP` con NHIS `0,944`).
  - Eliminadas las 5 redundancias narrativas `Autor (Autor, año)` y el doble paréntesis de PROsetta Stone usando `#cite(<clave>, form: "prose")`.
  - Actualizada referencia de tablas en `CE29–CE34` de `lock/bivec_clinical_eval.jsonl` (`Tablas 9 y 10`).
  - Formateados con coma decimal española los valores de `fig05` Panel A y `fig04` Panel C.
  - Limpieza automática de vistas previas obsoletas en `tests/test_pdf_visual_qa.py` (eliminado `p24.png` residual).


### 2026-12-15 — Remediación de Auditoría Externa de Fuentes Primarias (7/7) y Rediseño Editorial Definitivo `BIVEC-STD-01`
- **Correcciones factuales y legales verificadas contra fuentes primarias (7/7 cerradas en R, lock, figuras, Excel, JSONL, BibTeX y monografía):**
  1. **Origen geográfico de la Trampa Bipolar (`Figshare 30944546`, `n = 370`):** Corregido de «España» a **Clínica de Salud Mental YACHAY, Lima, Perú** (`bipolar_trap_peru_yachay_clinical`) en `analysis/05`, `10`, `build_figures_v2.py`, `build_clinical_eval_jsonl.py` y toda la monografía.
  2. **Precisión diagnóstica GAD-7 (Plummer et al., 2016):** Corregido el corte **GAD-7 ≥ 10** a **S = 74 %, E = 83 % (`LR+ = 4,35`, `LR- = 0,31`)**, reportando en paralelo el corte óptimo **GAD-7 ≥ 8** (**S = 83 %, E = 84 %**, `LR+ = 5,19`, `LR- = 0,20`) en `analysis/07`, `fig06` Panel B y §6.4.
  3. **Año y modalidad de Cali Población General (`Mendeley 10.17632/h4kk7nr2cs.1`, Martínez, Zafra et al., 2024):** Reetiquetada con precisión como **encuesta urbana cara a cara (Cali, 2022)** (`cali_adult_face2face_2022`). Se añadieron en `analysis/03` los contrastes de **modo puro balanceado 1:1 (CAPI nacional vs. autoinforme digital universitario CO/MX)**: PHQ-9 (`n = 3.757/grupo`, `ΔCFI = -0,0011`, `Max d_MACS = 0,480`, `ETS = -0,285`) y GAD-7 (`n = 2.323/grupo`, `ΔCFI = -0,0013`, `Max d_MACS = 0,195`, `ETS = +0,169`).
  4. **Alineación estricta del denominador Ítem 9:** Prosa (§6.4) y `fig04` Panel A unificados exactamente en **`N = 188.607` protocolos administrados en español estricto** (`181.822 + 1.758 + 1.270 + 2.992 + 765`).
  5. **Precisión legal de Pfizer Inc. (21 de julio de 2010):** Sustituida la frase genérica «dominio público» por **«uso libre sin permiso ni regalías (copyright retenido por Pfizer Inc., liberación gratuita del 21 de julio de 2010)»** en portada, página legal, `CITATION.cff`, `README.md`, `spec/instrument_spec.json`, Excel, apéndices y `bivec_clinical_eval.jsonl` (`0` ocurrencias residuales en el PDF final).
  6. **Orden explícito LOINC `69722-7`:** Listados explícitamente los 4 códigos ordenados (`LA6572-7`, `LA6573-5`, `LA6575-0`, `LA6574-3`) en la Tabla 13.
  7. **URLs CDC NHIS, CSL APA 7 y alcance geográfico:** Actualizadas las URLs de NHIS a `/documentation/2019|2022|2025-nhis.html`; corregido el recorte `et al.` de Hayagriva en bibliografía mediante `templates/apa7_bivec.csl` (listas completas de autores en `Martínez et al., 2024a/b`); declarado explícitamente el alcance geográfico en Portada, Página 2, §1.2 y §7.5.
- **Rediseño monográfico definitivo bajo `BIVEC-STD-01` (Monografía `BIVEC-MT-02 · PHQ-GAD-ES`, v1.0, 37 páginas):**
  - Fuentes OFL empaquetadas localmente (`assets/fonts/`: `Source Serif 4` 10 pt, `IBM Plex Sans` tabular, `IBM Plex Mono`), estética monocromática atemporal tipo Oxford/APA/TEA, tablas Booktabs APA 7 sin huecos a media página, cero meta-habla de IA, estructura en 3 Partes (Parte I Guía Práctica con caso clínico resuelto y párrafo APA 7 para tesis; Parte II Evidencia Psicométrica con cápsulas «En la práctica:»; Parte III Apéndices A–D integrados en B/N y exportados como 4 PDFs independientes desde `src/build_appendices_std01.py`).
  - Nueva huella `SHA-256` del lock canónico: `5c508bfe65be0e4de0c839e32028b7aeab58cd8a30f99feddca918a1867f7fe3`.
  - Archivados en `archive_v0_draft/` los 7 borradores antiguos del 14 de diciembre para dejar `output/` limpio con exclusivamente los 7 entregables oficiales v1.0.
  - Verificación integral 7/7 CI GREEN + `71/71` citas BibTeX verificadas (`Missing = 0`, `Extra = 0`, `0` errores visuales, `0` issues anti-IA, `SD = 27,29`).
