# Licenciamiento Dual Abierto · BIVEC-MT-02 (`PHQ-GAD-ES v1.0`)

Este repositorio mantiene una separación explícita en tres capas para garantizar transparencia legal ante comités de ética (CEISH / IRB), repositorios universitarios (DSpace) y sistemas de historia clínica electrónica (HCE / HL7 FHIR):

1. **Reactivos literales de PHQ-9, PHQ-8 y GAD-7 (Uso libre sin permiso ni regalías — Pfizer Inc., 21 de julio de 2010):**
   Los reactivos oficiales se reproducen íntegros y sin modificaciones, conservando la atribución literal oficial:
   > *Copyright © Pfizer Inc. All rights reserved. Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.*

2. **Manual Técnico Maestro (37 páginas), baremos estratificados, figuras y apéndices A–D — Licencia CC BY 4.0 Internacional:**
   El contenido documental en `output/*.pdf`, `lock/open_norms_es.*` y `build/typst_v3/` se distribuye bajo **Creative Commons Atribución 4.0 Internacional (CC BY 4.0)** (ver texto completo en [`LICENSE_MANUAL_CC_BY_4.0.txt`](./LICENSE_MANUAL_CC_BY_4.0.txt)). Se autoriza expresamente su reproducción y anexado en tesis, trabajos de grado y repositorios universitarios (DSpace) citando la autoría oficial y las fuentes originales de Kroenke et al. (2001, 2016) y Spitzer et al. (2006), sujeta a la Cláusula de No Endoso (Sección 2(a)(6)).

3. **Código fuente, plantillas Excel, sintaxis SPSS, paquetes R/Python/Jamovi, JavaScript y esquemas HL7 FHIR R4 / LOINC — Licencia MIT:**
   Todo el software en `suite/`, `analysis/`, `data_ingest/`, `fhir/`, `src/`, `tests/` y `output/*.xlsx` se distribuye bajo la **Licencia MIT** (ver texto completo en [`LICENSE_CODE_MIT.txt`](./LICENSE_CODE_MIT.txt)).
