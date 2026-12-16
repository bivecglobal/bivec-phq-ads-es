# Aclaración Legal, Propiedad Intelectual y Ética Clínica — Manual #2 BIVEC Open Lab

## 1. Estatus de Dominio Público de PHQ-9, PHQ-8 y GAD-7
El **21 de julio de 2010**, Pfizer Inc. liberó públicamente el acceso sin restricciones ni regalías a la familia de instrumentos **PHQ** (incluidos PHQ-9, PHQ-8 y PHQ-2) y **GAD-7** (incluido GAD-2), originalmente desarrollados por los Dres. Robert L. Spitzer, Janet B. W. Williams, Kurt Kroenke y colaboradores.

**Cláusula literal oficial que se preserva íntegra en todos los cuadernillos, manuales y herramientas de BIVEC Open Lab:**
> *Copyright © Pfizer Inc. All rights reserved. Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.*

## 2. Separación de Licencias
- **Ítems oficiales de PHQ-9, PHQ-8 y GAD-7:** se reproducen **de manera íntegra y sin modificaciones ni adición de ítems**, conservando la atribución literal de Pfizer Inc. y sus autores originales.
- **Texto editorial del Manual Técnico, figuras, tablas normativas y análisis originales de BIVEC Open Lab:** licencia **Creative Commons Atribución 4.0 Internacional (CC BY 4.0)**, sujeta a la Cláusula de No Endoso (Sección 2(a)(6)).
- **Código fuente de cálculo y verificación (Python, R, Jamovi, SPSS, Excel, JavaScript, HL7 FHIR R4):** licencia **MIT**.
- **Microdatos secundarios analizados:** utilizados estrictamente bajo sus licencias abiertas originales (`CC BY 4.0` para los repositorios de Colombia, México y Clínica YACHAY Perú; **Acceso Público Institucional** para INEI ENDES Perú e INE España; **Dominio Público** del gobierno de EE. UU. para CDC NHIS y CDC NHANES), con atribución completa y hash SHA-256 en `data/raw/manifest_sources.json`.

## 3. Alcance Clínico y Protocolo de Seguridad (Ítem 9)
1. Tanto el PHQ-9 como el GAD-7 y el compuesto PHQ-ADS son instrumentos estandarizados de **cribado y seguimiento sintomático**, y **no sustituyen una entrevista clínica ni un diagnóstico médico o psicológico**.
2. En cualquier evaluación con **Ítem 9 >= 1**, la plataforma muestra automáticamente las líneas nacionales gratuitas de atención en crisis según país (`crisis_helplines_2026`), con independencia de la puntuación total y del modo de visualización elegido por el evaluador.
3. En encuestas poblacionales o académicas en línea sin supervisión clínica directa, se documenta y habilita la modalidad **PHQ-8** (omisión del Ítem 9), respaldada por la equivalencia diagnóstica demostrada en el metaanálisis de datos individuales de Wu et al. (2020; $r = 0,996$).
4. En administración clínica supervisada con PHQ-9, se prohíbe imputar o prorratear silenciosamente un Ítem 9 omitido.
