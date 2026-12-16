
#set document(title: "Apéndice D: Dossier Ético CEISH / IRB, Guiones Clínicos y Líneas de Crisis", author: "Jaime Alexander Imbaquingo Castro")
#set page(
  paper: "a4",
  margin: (top: 20mm, bottom: 19mm, left: 22mm, right: 22mm),
  header: context {
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [ANEXO 3 (APÉNDICE D) · DOSSIER CEISH / IRB, GUIONES Y CRISIS], [BIVEC-MT-02 · PHQ-GAD-ES])
    v(3pt)
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
  },
  footer: context {
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
    v(3pt)
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.4pt, fill: rgb("#52525B"))
    grid(
      columns: (1fr, auto),
      [BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
      text(fill: rgb("#111827"), weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
    )
  }
)

#set text(font: ("Source Serif 4", "Georgia"), size: 9.2pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.68em, spacing: 0.72em, justify: true)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.0pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.50em)

#text(font: ("IBM Plex Sans", "Inter"), size: 7.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[ANEXO 3 (APÉNDICE D) · DOSSIER CEISH / IRB, GUIONES CLÍNICOS Y LÍNEAS DE CRISIS]
#v(2pt)
#text(font: ("Source Serif 4", "Georgia"), size: 14.5pt, weight: "bold", fill: rgb("#111827"))[Dossier Ético CEISH / IRB, Guiones Clínicos y Directorio de Crisis]
#v(3pt)
#text(size: 8.6pt, style: "italic", fill: rgb("#374151"))[Documentación lista para adjuntar en solicitudes ante Comités de Ética de Investigación en Seres Humanos (CEISH / IRB) y para uso directo en consulta clínica.]
#v(9pt)

#text(font: ("IBM Plex Sans", "Inter"), size: 9.6pt, weight: "semibold")[1. Carta de respaldo legal y psicométrico para Comités de Ética (CEISH / IRB)]
#v(4pt)
#box(width: 100%, stroke: (left: 1.8pt + rgb("#111827"), top: 0.45pt + rgb("#D1D5DB"), right: 0.45pt + rgb("#D1D5DB"), bottom: 0.45pt + rgb("#D1D5DB")), fill: rgb("#F8F9FA"), inset: 9pt)[
  #set par(justify: false, leading: 0.66em)
  #text(size: 8.7pt)[
    *A quien corresponda (Comité de Ética de Investigación en Seres Humanos):* #linebreak()
    Se deja constancia documental de que los instrumentos *PHQ-9* (Kroenke, Spitzer y Williams, 2001), *PHQ-8* (Kroenke et al., 2009), *GAD-7* (Spitzer et al., 2006) y su puntuación combinada *PHQ-ADS* (Kroenke et al., 2016) fueron autorizados por *Pfizer Inc.* el 21 de julio de 2010 para uso libre sin permiso ni regalías (manteniendo Pfizer Inc. la titularidad formal de derechos de autor) bajo el aviso literal: _"Copyright © Pfizer Inc. All rights reserved. No permission required to reproduce, translate, display or distribute."_ En consecuencia, su empleo en tesis, ensayos clínicos, atención primaria y encuestas poblacionales no requiere pago de licencias ni autorizaciones comerciales. #linebreak()
    #v(4pt)
    La presente edición técnica hispanohablante (BIVEC-MT-02, BIVEC Open Lab, v1.0, 2026) cuenta con evidencia verificable sobre *275.908* protocolos oficiales, invarianza escalar categórica `WLSMV` comprobada, códigos *LOINC / HL7 FHIR R4* y protocolo estricto de seguridad para el Ítem 9. Cuando la investigación no disponga de personal clínico de respuesta inmediata en encuestas anónimas masivas, el equipo investigador se compromete a utilizar la versión *PHQ-8* (validada como diagnósticamente equivalente por Wu et al., 2020) o a implementar activación automática de líneas de apoyo locales ante cualquier respuesta positiva en el Ítem 9.
  ]
]
#v(10pt)

#text(font: ("IBM Plex Sans", "Inter"), size: 9.6pt, weight: "semibold")[2. Cuatro guiones clínicos anti-nocebo para devolución verbal]
#v(4pt)
Estos cuatro guiones comunican resultados sin inducir etiquetas diagnósticas prematuras ni efecto nocebo, respetando los límites psicométricos del cribado.

#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion A. Puntuación mínima o leve (0 a 9, sin marca en Ítem 9):* "Estas respuestas muestran que en las últimas dos semanas ha tenido pocas molestias o molestias manejables en su estado de ánimo y tranquilidad. Este cuestionario no es un examen que se aprueba o reprueba, sino una fotografía breve de cómo se ha sentido recientemente para acompañarle mejor."]
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion B. Cribado positivo (≥ 10) sin convertirlo en diagnóstico:* "Sus respuestas indican que en las últimas dos semanas ha estado cargando con un nivel importante de malestar emocional o cansancio. Esto no significa automáticamente que tenga un trastorno psiquiátrico, porque un cuestionario breve nunca hace un diagnóstico por sí solo; es una señal útil para que ahora conversemos con calma sobre lo que está viviendo, su sueño, su salud física y qué apoyos le servirían más."]
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 2.6pt + rgb("#111827")), fill: rgb("#F3F4F6"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion C · Prioridad clínica ante Ítem 9 ≥ 1 (incluso con puntaje total bajo):* "Gracias por responder con honestidad esta última pregunta. Veo que en estos días ha pasado por pensamientos de que estaría mejor muerto o de hacerse daño. Quiero que sepa que no está solo con eso y que me importa su seguridad. Vamos a tomarnos unos minutos tranquilos para entender qué tan frecuentes son esas ideas, si existe algún plan concreto y acordar juntos una red de apoyo y protección."]
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion D. Devolución de seguimiento longitudinal (cambio real frente a fluctuación):* "Si comparamos sus respuestas de hoy con las de hace cuatro semanas, observamos una reducción real y medible de los síntomas que va más allá de las variaciones normales de un mal día. Cuando los cambios se miden en pocos días pueden oscilar por cansancio puntual, pero la tendencia sostenida nos confirma que las estrategias que está aplicando están dando resultado."]
  ]
]

#pagebreak()

#text(font: ("IBM Plex Sans", "Inter"), size: 9.6pt, weight: "semibold")[3. Directorio verificado de líneas gratuitas de prevención y crisis (10 países, 2026)]
#v(3pt)
#text(size: 8.5pt, style: "italic", fill: rgb("#374151"))[Verificar periódicamente la vigencia local antes de imprimir materiales institucionales. Ante riesgo inminente para la vida, activar siempre el número nacional de emergencias.]
#v(7pt)
#table(
  columns: (2.25cm, 4.15cm, 2.75cm, 1fr, 1.55cm),
  inset: (x: 4.5pt, y: 5.0pt),
  stroke: none,
  align: (left, left, left, left, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + rgb("#111827")),
    [*País*], [*Servicio oficial*], [*Teléfono*], [*Horario y cobertura*], [*Urgencias*],
    table.hline(stroke: 0.5pt + rgb("#111827")),
  ),
  [*Ecuador*], [Línea 171 (Opción 6) · MSP / ECU 911], [*171 opc. 6 / 911*], [Gratuita nacional / 24/7 emergencias], [*911*],
  [*México*], [Línea de la Vida (CONASAMA)], [*800 911 2000*], [24/7, gratuita y confidencial], [*911*],
  [*España*], [Línea 024 (Ministerio de Sanidad)], [*024*], [24/7, gratuita y confidencial], [*112*],
  [*Colombia*], [Línea 106 / Línea 192 (Opción 4)], [*106 / 192 opc. 4*], [24/7 gratuita (WhatsApp Bogotá: 300 754 8933)], [*123*],
  [*Argentina*], [Línea 135 / Línea Nacional de Salud Mental], [*135 / 0800-345-1435*], [24/7, gratuita y confidencial], [*911*],
  [*Chile*], [Línea de Prevención del Suicidio (MINSAL)], [*\*4141*], [24/7, gratuita desde celulares y fijos], [*131*],
  [*Perú*], [Línea 113 Salud (Opción 5, MINSA)], [*113 opc. 5*], [24/7 gratuita (WhatsApp: 955 557 000)], [*106*],
  [*Uruguay*], [Línea de Prevención del Suicidio (MSP/ASSE)], [*0800 0767 / \*0767*], [24/7, gratuita y confidencial], [*911*],
  [*Costa Rica*], [Línea Aquí Estoy / Sistema 9-1-1], [*800-273-7869 / 911*], [L-V 14-22h, Sáb 9-16h / 911 24/7], [*911*],
  [*Estados Unidos (Español)*], [Línea 988 de Prevención del Suicidio y Crisis], [*988 (SMS: AYUDA al 988)*], [24/7, gratuita en español], [*911*],
  table.hline(stroke: 1.0pt + rgb("#111827")),
)
#v(12pt)
#box(width: 100%, stroke: (left: 2.2pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: 8pt)[
  #set par(justify: false, leading: 0.64em)
  #text(size: 8.4pt)[*Nota ética sobre contraindicaciones absolutas:* BIVEC Open Lab prohíbe el uso del PHQ-9, PHQ-8, GAD-7 y PHQ-ADS en procesos de selección de personal, evaluaciones laborales punitivas o peritajes forenses de alto riesgo. Su transparencia facial permite simulación y disimulación deliberada, por lo que su validez se restringe a cribado clínico, investigación científica y monitoreo terapéutico colaborativo.]
]

