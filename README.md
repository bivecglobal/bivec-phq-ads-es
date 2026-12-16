# Test de Depresión y Ansiedad en Español: PHQ-9, PHQ-8, GAD-7 y PHQ-ADS

*Manual Técnico Unificado en Español (37 páginas), Baremos Hispanos Estratificados (N = 275.908 en 4 países), Seguimiento Clínico RCI/MCID, Cuadernillo Imprimible A4, Excel Automatizado sin Macros, Sintaxis SPSS, Paquetes R/Python/Jamovi e Interoperabilidad HL7 FHIR R4 / LOINC.*

[![CI Psychometric Integrity](https://github.com/bivecglobal/bivec-phq-ads-es/actions/workflows/ci_psychometric_pipeline.yml/badge.svg)](https://github.com/bivecglobal/bivec-phq-ads-es/actions/workflows/ci_psychometric_pipeline.yml)
[![Licencia](https://img.shields.io/badge/Licencia-CC_BY_4.0_%2F_MIT-142B47.svg?style=flat-square)](./LICENSE.md)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0001--3526--946X-A6CE39.svg?style=flat-square&logo=orcid)](https://orcid.org/0009-0001-3526-946X)
[![BIVEC Open Lab](https://img.shields.io/badge/Portal-somosbivec.com%2Fphq--gad-0F766E.svg?style=flat-square)](https://somosbivec.com/phq-gad/)

| Acceso rápido | Enlace oficial |
| :--- | :--- |
| **Aplicar Test PHQ-9 y GAD-7 Online (Gratis · 0 PII)** | [**Abrir Aplicador Web (Individual y Grupal) →**](https://somosbivec.com/test-phq-gad-es/) |
| **Guías clínicas y puntos de corte** | [Guía PHQ-9 + GAD-7](https://somosbivec.com/phq-gad/) · [Solo Depresión (PHQ-9)](https://somosbivec.com/phq-9/) · [Solo Ansiedad (GAD-7)](https://somosbivec.com/gad-7/) |
| **Vista previa en línea y descargas** | [Documentación Técnica y Calificador CSV →](https://somosbivec.com/test-phq-gad-es/recursos.html) |
| **Manual Técnico Completo (PDF · 37 págs.)** | [`Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf`](./output/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf) |
| **Excel Automatizado A4 + Grupal (sin macros)** | [`BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx`](./output/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx) |
| **Sintaxis Oficial SPSS (.sps)** | [`sintaxis_PHQ9_GAD7_PHQADS.sps`](./suite/spss/sintaxis_PHQ9_GAD7_PHQADS.sps) |

---

## Acerca del proyecto (`BIVEC-MT-02 · v1.0`)

Este repositorio aloja el paquete científico reproducible del **Manual Técnico #2 de [BIVEC Open Lab](https://somosbivec.com/)** para las escalas de cribado y seguimiento de **depresión (PHQ-9 / PHQ-8)**, **ansiedad generalizada (GAD-7)** y **malestar afectivo combinado (PHQ-ADS-16)** en población adulta hispanohablante ($\ge 18$ años).

La base empírica primaria audita **`275.908` protocolos** (`264.011` administrados estrictamente en español en **Perú, España, Colombia, México y EE. UU.** + `11.897` hispanos entrevistados en inglés como contraste lingüístico), estratificados por país y modalidad de administración (entrevista domiciliaria CAPI, encuesta urbana cara a cara, autoinforme digital universitario y clínica ambulatoria psiquiátrica YACHAY en Lima, Perú), sin mezclar poblaciones heterogéneas.

---

## Quién puede utilizar este instrumento

- **Psicólogos clínicos, médicos de atención primaria y equipos de salud mental:** aplicación en consulta con informe PDF A4 editable de 2 páginas, seguimiento longitudinal (RCI / MCID) y protocolo innegociable de seguridad para el Ítem 9.
- **Estudiantes de tesis (grado y posgrado):** uso gratuito autorizado para **anexar cuadernillo, baremos y ficha técnica en repositorios universitarios (DSpace)** citando este manual y las fuentes originales.
- **Investigadores y comités de ética (CEISH / IRB):** incluye dossier legal Pfizer (2010), párrafos éticos listos para protocolo, guiones anti-nocebo, líneas gratuitas de crisis en 10 países y modalidad **PHQ-8** para encuestas poblacionales masivas sin guardia clínica.
- **Equipos de ciencia de datos e historia clínica electrónica (HCE):** motor determinista verificado (`ROUND_HALF_UP`, paridad `0,0000` en 1.028 pruebas) en Python, R, Jamovi, SPSS, Excel y JavaScript, más esquemas **HL7 FHIR R4** y **30 códigos LOINC** verificados.

---

## Materiales descargables incluidos

| Archivo / Módulo | Descripción | Formato |
| :--- | :--- | :---: |
| [Manual Técnico Completo (`v1.0`, 37 págs.)](./output/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf) | Guía clínica, caso resuelto, Bifactor S-1, invarianza categórica, TRI-MRG, RCI/MCID, Trampa Bipolar y Apéndices A–D | PDF |
| [Excel Automatizado A4 + Grupal (200 casos)](./output/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx) | Desplegables 0–3, alerta Ítem 9, seguimiento T1→T2 con gráfico e impresión en 1 hoja A4 (sin macros) | XLSX |
| [Libro Maestro de Baremos y RCI (4 hojas)](./output/BIVEC_PHQ9_GAD7_Baremos_y_RCI_v1.0.xlsx) | Normas estratificadas por país/modo, ciclo vital 18–85+, crosswalk PROMIS T y WHO-5 | XLSX |
| [Apéndice A: Cuadernillo Imprimible (1 pág. A4)](./output/Anexo1_Cuadernillo_Imprimible_1Pagina_PHQ9_GAD7_ES.pdf) | Hoja única lista para consulta o anexo de tesis con anclaje de 14 días y nota legal Pfizer | PDF |
| [Apéndice B: Tarjeta Showcard 18 pt](./output/Anexo1B_Tarjeta_Showcard_18pt_ContrasteAlto.pdf) | Tarjeta visual de alto contraste AAA lista para plastificar (entrevistas CAPI / baja visión) | PDF |
| [Apéndice C: Hoja de Perfil Clínico y RCI](./output/Anexo2_Hoja_Perfil_Clinico_y_Seguimiento_RCI_MCID.pdf) | Perfil visual, conversión PROMIS T / TRI-EAP y criterios de cambio fiable | PDF |
| [Apéndice D: Dossier CEISH, Guiones y Crisis](./output/Anexo3_Dossier_CEISH_Guiones_y_Lineas_Crisis.pdf) | Carta legal CEISH/IRB, 4 guiones clínicos anti-nocebo y líneas 24/7 en 10 países | PDF |
| [Sintaxis Oficial SPSS](./suite/spss/sintaxis_PHQ9_GAD7_PHQADS.sps) | Calificación exacta sin imputar Ítem 9, banderas de calidad, cortes clínicos y RCI | SPS |
| [Paquete Python (`bivec-phq`)](./suite/python/) · [Paquete R (`bivecphq`)](./suite/r/) · [Módulo Jamovi](./suite/jamovi/) · [Motor JS](./suite/js/phq_gad_engine.js) | Suite determinista multiplataforma (`ROUND_HALF_UP`, 28/28 Vectores de Oro + 1.000 fuzz) | Código |
| [HL7 FHIR R4 y LOINC (30 códigos)](./fhir/) | `Questionnaire` PHQ-9/GAD-7, `QuestionnaireResponse` de ejemplo y mapa oficial LOINC | JSON |
| [Normas Abiertas y Resultados Bloqueados (`SHA-256`)](./lock/) | `psychometric_results.lock.json`, `open_norms_es.csv`/`.parquet`, crosswalk WHO-5 y 50 viñetas clínicas | JSON / CSV |

---

## Propiedades psicométricas y seguridad clínica verificadas (`v1.0`)

| Escala | Ítems (Rango) | Fiabilidad ordinal ($\omega$) | Corte clínico (S / E) | Cambio fiable (RCI 95 %) | Regla de seguridad y notas |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **PHQ-9 (Depresión)** | 9 (`0–27`) | `0,92 – 0,95` | $\ge 10$ (S 85 %, E 85 %; Negeri et al., 2021) | $\ge 5\text{–}7$ pts *(6–7 urbano/digital)* | **Ítem 9 no imputable ni prorrateable.** Alerta obligatoria ante Ítem 9 $\ge 1$ |
| **PHQ-8 (Epidemiológico)** | 8 (`0–24`) | `0,91 – 0,94` | $\ge 10$ ($r = 0,996$ con PHQ-9) | $\ge 6\text{–}7$ pts | Solo para encuestas masivas sin guardia clínica (adultos $\ge 18$) |
| **GAD-7 (Ansiedad)** | 7 (`0–21`) | `0,93 – 0,96` | $\ge 10$ (S 74 %, E 83 %; corte ópt. $\ge 8$: S 83 %, E 84 %) | $\ge 6\text{–}7$ pts | Sensibilidad/especificidad Plummer et al. (2016) |
| **PHQ-ADS-16 (Combinado)** | 16 (`0–48`) | `0,95 – 0,97` | `10 / 20 / 30` (Leve / Mod. / Sev.) | $\ge 10$ pts | Modelo **Bifactor (S-1)** WLSMV; MCID = reducción $\ge 20\,\%$ (Kounali et al., 2022) |

- **Invarianza categórica (Svetina et al., 2020, submuestreo 1:1):** aprobada por sexo, pero no invariante entre entrevista CAPI domiciliaria, encuesta urbana cara a cara y autoinforme digital universitario (exige seleccionar el baremo del estrato correspondiente).
- **Auditoría Ítem 9 ($N = 188.607$ en español estricto):** entre el 29,5 % (digital) y el 64,8 % (ENDES CAPI) de las personas con Ítem 9 $\ge 1$ puntuaron $< 10$ en PHQ-8; nunca debe omitirse su revisión en consulta clínica.
- **Auditoría de Trampa Bipolar (Clínica YACHAY, Lima, Perú, $n = 370$):** el 77,1 % de los pacientes con trastorno bipolar (CIE-10 F31.x) puntuó $\ge 10$ en PHQ-9; todo cribado positivo exige descartar historia de hipomanía/manía antes de decisiones farmacológicas.

---

## Cómo citar (APA 7.ª edición y BibTeX)

**Manual Técnico BIVEC-MT-02 (v1.0):**
> Imbaquingo Castro, J. A. (2026). *Escalas de Depresión y Ansiedad en Español (PHQ-9, PHQ-8, GAD-7 y PHQ-ADS): Guía Clínica, Baremos Hispanos (N = 275.908) y Protocolo de Seguimiento* (Manual Técnico BIVEC-MT-02, Versión 1.0, pp. 1–37). BIVEC Open Lab. https://somosbivec.com/phq-gad/

**Fuentes originales de las escalas (citar conjuntamente):**
> Kroenke, K., Spitzer, R. L., & Williams, J. B. W. (2001). The PHQ-9: Validity of a brief depression severity measure. *Journal of General Internal Medicine*, *16*(9), 606–613. https://doi.org/10.1046/j.1525-1497.2001.016009606.x
>
> Spitzer, R. L., Kroenke, K., Williams, J. B. W., & Löwe, B. (2006). A brief measure for assessing generalized anxiety disorder: The GAD-7. *Archives of Internal Medicine*, *166*(10), 1092–1097. https://doi.org/10.1001/archinte.166.10.1092
>
> Kroenke, K., Wu, J., Yu, Z., Bair, M. J., Kean, J., Stump, T., & Monahan, P. O. (2016). Patient Health Questionnaire Anxiety and Depression Scale: Initial validation in three clinical trials. *Psychosomatic Medicine*, *78*(6), 716–727. https://doi.org/10.1097/PSY.0000000000000322

```bibtex
@techreport{imbaquingo_castro_2026_bivec_mt02,
  author      = {Imbaquingo Castro, Jaime Alexander},
  title       = {Escalas de Depresión y Ansiedad en Español (PHQ-9, PHQ-8, GAD-7 y PHQ-ADS): Guía Clínica, Baremos Hispanos (N = 275.908) y Protocolo de Seguimiento},
  institution = {BIVEC Open Lab},
  number      = {BIVEC-MT-02},
  month       = dec,
  year        = {2026},
  pages       = {1--37},
  url         = {https://somosbivec.com/phq-gad/}
}
```

### Párrafo sugerido para la sección de Instrumentos (APA 7 / JARS)

> Para evaluar sintomatología depresiva y ansiosa durante las últimas dos semanas se administraron las escalas **PHQ-9** (Kroenke et al., 2001; 9 ítems, rango 0–27) y **GAD-7** (Spitzer et al., 2006; 7 ítems, rango 0–21), integradas en el índice combinado **PHQ-ADS** (Kroenke et al., 2016; 16 ítems, rango 0–48), siguiendo la sistematización normativa y de calificación abierta de **BIVEC Open Lab** (Imbaquingo Castro, 2026; *N* = 275.908 en 4 países hispanohablantes, $\omega$ ordinal = 0,92–0,97). Los reactivos se emplearon íntegros bajo la liberación sin regalías de Pfizer Inc. (2010), aplicando el protocolo de seguridad clínica ante puntuaciones $\ge 1$ en el Ítem 9 sin imputación ni prorrateo de dicho reactivo.

---

## Reproducibilidad y Compuertas Automáticas CI (`tests/`)

Los microdatos primarios (~157 MB) no se duplican en Git; sus URLs oficiales y hashes criptográficos SHA-256 se conservan en [`data/raw/manifest_sources.json`](./data/raw/manifest_sources.json). Todas las compuertas deterministas corren en segundos sin microdatos crudos:

```bash
pip install openpyxl pdfplumber pypdfium2 numpy
python tests/test_prosetta_reference.py     # 50/50 filas Choi (2014) & Schalet (2014)
python tests/test_fhir_schema.py            # 30 códigos LOINC + HL7 FHIR R4
python tests/test_anti_inflation.py         # 0 inflación agrupada + SHA-256 lock + WLSMV + Benchmark <=0.5pp
python tests/test_parity_all_platforms.py   # 28 Vectores de Oro + 1.000 fuzz (Python/R/JS/Excel/SPSS, tol. 0.0000)
python tests/test_clinical_eval_jsonl.py    # 50/50 viñetas clínicas verificadas
python tests/test_pdf_visual_qa.py          # 0 páginas vacías, escasas o recortadas
python src/lint_anti_ai.py build/typst_v3/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.typ
```

---

## Preguntas frecuentes y Consorcio Normativo Abierto

- **¿Puedo anexar el cuadernillo, Excel y baremos en mi tesis en DSpace?** Sí. Los reactivos son de uso libre sin permiso previo (Pfizer Inc., 2010), el Manual y baremos están bajo **CC BY 4.0** y las plantillas/scripts bajo **MIT**.
- **¿Cómo aportar datos anónimos o registrar mi tesis para futuras ediciones?** Desde [somosbivec.com/colaborar/](https://somosbivec.com/colaborar/) puedes validar y enviar matrices anonimizadas (`0 PII`) con comprobante verificable para anexos (`BIVEC-AAAA-XXXX`) y enlazar tu tesis defendida en [Impacto Abierto](https://somosbivec.com/impacto/).
- **Restricción etaria:** los baremos de este manual están calibrados exclusivamente para **adultos ($\ge 18$ años)** y no deben utilizarse en niños ni adolescentes.

## Licenciamiento en tres capas

| Componente | Licencia | Condiciones |
| :--- | :--- | :--- |
| **Reactivos literales PHQ-9, PHQ-8 y GAD-7** | **Uso libre sin permiso ni regalías (Pfizer Inc., 21 jul 2010)** | Se conserva la atribución literal oficial sin alterar reactivos |
| **Manual Técnico (37 págs.), baremos, figuras y Apéndices A–D** | **CC BY 4.0 Internacional** | Atribución obligatoria · Cláusula de No Endoso (Sección 2(a)(6)) |
| **Código R, Python, Jamovi, SPSS, JS, Excel y HL7 FHIR R4** | **MIT License** | Libre uso, auditoría y redistribución sin regalías |

Ver detalles completos en [`LICENSE.md`](./LICENSE.md).
