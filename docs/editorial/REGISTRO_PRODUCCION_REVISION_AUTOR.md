# Registro maestro de producción — revisión del autor
Fecha: 2026-11-30. Protocolo editorial V2.0.
Objetivo: edición integral editable y PDF de revisión, sin desarrollo de Foundry, arte nuevo ni imprenta.
Fuente única: docs/Tierra_Magica_Manual_Maestro.md, blob 00f6bf608dbb45ff3a6d5a27347eab9b19d6fd4f. 14.167 líneas, 865.851 caracteres JS.
## REV-A001
Inventario: Parte I 38 capítulos (85–12644), Parte II 14 (12645–13408), apéndice histórico 13409–13415, registro interno 13416–13474, anexo doce ascendencias 13475–14050, referencia rápida/glosario 14051–14167. Estructura objetivo inicial de 24 capítulos desactualizada respecto de estructura efectiva.
## REV-A002
Cuatro DOCX recuperados de Biblioteca y abiertos con python-docx. Texto de párrafos / párrafos / tablas:
- Viajes y Movimiento: 71812 / 948 / 6; SHA256 569388778f097e0e8c92fca24b62bcc73e6ddbb4c25d6618e15a2111ae6fdb8f.
- Libro Basico Tierra Magica(1): 62394 / 904 / 1; SHA256 2bdf5e0453c2cbffa2d771e6a609266c46ff827cb2ab220b6020c06916181bc6.
- Libro Basico Tierra Magica: 3493 / 19 / 0; SHA256 2710a910697627bd9bf7922638e0b8825f9779d3463d0f8c937a6c720052965f.
- Tierra Magica3: 21528 / 253 / 1; SHA256 d3a777d3df2965821154c694044ff8ac13c564b790127159f99359a211dbd7f5.
Ninguno contiene los cinco marcadores de control en párrafos (CRAFT-12, Doce Ascendencias, Glosario operativo, Canon del Mundo v1.2, Puntos de Rasgo); no se detectaron estilos Heading estándar. Son antecedentes, no base normativa. No se certifica inspección visual o exhaustiva de objetos incrustados.
PDF v0.75 integral: 451 páginas y SHA256 registrado 2dbdf1a4a9859e3d3a2be346b83cb6b1078e607ae280b085183da3ebd3943a5c. No recuperado en esta ejecución. Registro anterior indica respaldo incremental por cuota desde v0.63; v0.75 requiere v0.74 y patch.py, no anexar reemplazos. Último PDF integral respaldado antes de esa cadena por comprobar. No confundir auditorías v0.76–0.87 con nuevas ediciones.
## Continuación
Fase 0 todavía abierta: recuperar PDF por cadena incremental si es viable; utilizar evidencias anteriores de cotejo con el mismo blob; elaborar matriz por capítulo y anexo. En paralelo preparar reconstrucción editable desde Maestro, sin depender de PDF histórico. No modificar canon. Conservar cuestiones sustantivas C01–C09/X01 y magia para revisión, separando cuestiones exclusivamente técnicas como C10.
Próxima unidad REV-A003: comprobar selección editorial y procedimiento reproducible de conversión del Maestro a DOCX, y recuperar base PDF histórica si accesible. No se ha generado manual nuevo. Detención obligatoria al entregar edición integral.


## REV-A002 — Complemento verificable: reconstrucción de lectura (30-11-2026)
- Se recuperó base PDF v0.62 (444 páginas, 167.282.466 bytes, SHA-256 37abb4e3be0f080831bc7ac4af2bdc98c16f70f4d5ae5bded3db7206bd15e9f4, coincide con bitácora) desde Biblioteca libfile_0ed6078f33d48191af928b6ddb35a1ec.
- Se incorporaron siete páginas adicionales de v0.63 (2), v0.64 (4), v0.65 (1), y 41 páginas de reemplazo mediante manifiestos: v0.67 [17,38,50]; v0.68 [13,19,34,55]; v0.69 [42,46]; v0.70 [9,37,41,45,49]; v0.71 [21,23,29]; v0.74 [92,99,101,102,103,104,105,106,114,116,121,122,123]; v0.75 [72,74,75,76,94,118,124,127,129,130,152]. No se anexaron reemplazos. Las huellas de base, v0.64, v0.65 y los siete PDF de reemplazo coinciden con bitácora/manifiestos.
- **Salvedad v0.63:** respaldo libfile_f853df56e36c819186bf8c2d1089427f recuperado: 373.932 bytes y SHA-256 dbea340bc9ab88af6bc5c86a9b0c50d58c7219d625d5573da1abd7ee8f1c1469, distintos de 348.982 bytes y ced851efc969595957cdf994d7fa156abcecc55b4fa331a631902cfa3a774d79 registrados. Se cotejaron sus 14 operaciones, 12 claves B5 y textos con Maestro 14051–14094; inspección visual p445–446. No afirmar identidad binaria.
- Salida real entregada en conversación: Tierra_Magica_Lectura_v075_RECONSTRUIDA.pdf, 451 páginas Carta, 167.756.067 bytes, SHA-256 99b0e0e21a72a9f362e5c071198ff04990278c231f47037c5cffef021524dd8d. Distinta de SHA de v0.75 original. Se verificó texto y dimensiones página a página (451/451) contra fuentes del ensamblado, igualdad de píxeles en 53 muestras incluidas 41 sustituciones, cero páginas con NUL/U+FFFD, 325 marcadores, un enlace. No equivale a cotejo completo con Maestro ni inspección visual total. No se afirma respaldo nuevo en Biblioteca.
- DOCX: cuatro archivos históricos abiertos, ZIP CRC correcto; 585/531/11/161 párrafos no vacíos respectivamente (Viajes y Movimiento, Libro Basico Tierra Magica(1), Libro Basico Tierra Magica, Tierra Magica3); 6/1/0/1 tablas. Sin encabezados estándar, sin marcadores CRAFT-12/11, Don sin Forma, Enraizar, Glosario operativo, Doce ascendencias, Canon del Mundo v1.2, Reserva inicial ni Puntos de Rasgo en párrafos/celdas. No aptos como base integral. Ejemplo Tierra Magica3 prescribe seis características con 2d6 conservando mayor, frente a siete Atributos y presupuestos separados en Maestro 191–217. Conservar como archivo histórico, no reintroducir sin ratificación.
- Hallazgo REV-P01: p340 (folio 339) contiene 'Conciliación documental con el compendio Foundry VTT'; separar documentación exclusivamente técnica en edición de revisión, sin retirar reglas narrativas o mecánicas canónicas. Mantener respaldo histórico intacto. No se modificó Maestro ni código.

### Matriz preliminar por capítulo (presencia, no certificación de integridad)
Fuente: Maestro blob 00f6bf608dbb45ff3a6d5a27347eab9b19d6fd4f. Páginas físicas de PDF reconstruido, no folios. Rangos de capítulos 1–3 mediante texto inicial; restantes mediante marcadores y límites. Documento editable vigente aún no identificado. Todas las filas canónicas requieren cotejo de contenido y no deben marcarse cerradas sólo por presencia.

| Capítulo | Líneas Maestro | PDF páginas físicas | Estado PDF | DOCX vigente | Observación |
|---|---|---|---|---|---|
| I.1 Qué es Tierra Mágica | 87–105 | 2–3 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.2 Regla fundamental | 106–190 | 4–6 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.3 Creación de personaje paso a paso | 191–1170 | 7–71 | Presente a nivel de capítulo | No identificado | Ascendencias integradas p10–57; cotejar anexo sin duplicar. |
| I.4 Desarrollo y subida de nivel | 1171–2203 | 72–87 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.5 Rasgos y Puntos de Rasgo | 2204–2341 | 88–90 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.6 Turno, movimiento y posición | 2342–2708 | 91–96 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.7 Escala y maniobras | 2709–2824 | 97–98 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.8 Combate | 2825–3299 | 99–106 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.9 Armas, armaduras, equipo y suministros | 3300–3707 | 107–120 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.10 Vida, heridas, Trauma y recuperación | 3708–3789 | 121–123 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.11 Magia | 3790–4320 | 124–130 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.12 Grimorio canónico | 4321–4449 | 131–138 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.13 Técnicas | 4450–4474 | 139–140 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.14 Familiares, vínculos e invocaciones | 4475–4547 | 141–143 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.15 Ritualismo | 4548–4565 | 144–144 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.16 Alquimia | 4566–4604 | 145–146 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.17 Ingeniería arcano-industrial | 4605–4622 | 147–147 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.18 Proyectos, fabricación e investigación | 4623–10319 | 148–320 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.19 Economía, disponibilidad y equipo | 10320–10435 | 321–326 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.20 Pueblos jugables, herencias, culturas y orígenes | 10436–10481 | 327–328 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.21 Guía narrativa de Origen y pertenencia | 10482–10497 | 329–329 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.22 Vehículos, monturas y autómatas | 10498–10515 | 330–330 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.23 PNJ y criaturas | 10516–10720 | 331–340 | Presente a nivel de capítulo | No identificado | p340 contiene conciliación técnica VTT: separar. |
| I.24 Dirección de juego | 10721–10747 | 341–341 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.25 Cosmología: los Principios Primordiales | 10748–10781 | 342–344 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.26 Eïra y la Primera Semilla | 10782–10847 | 345–348 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.27 Khorun y la Primera Forja | 10848–10935 | 349–352 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.28 Varkor y la Primera Guerra | 10936–11043 | 353–358 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.29 Aster y la Primera Elección | 11044–11151 | 359–364 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.30 Ilyr, la Primera Luz y el Primer Juramento | 11152–11268 | 365–370 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.31 Nereth y la Primera Profanación | 11269–11393 | 371–376 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.32 Vaelun y el Primer Tránsito | 11394–11553 | 377–382 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.33 Aurea, la Llama | 11554–11719 | 383–388 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.34 Nemor, el Guardián | 11720–11927 | 389–394 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.35 Oria, la Balanza | 11928–12135 | 395–400 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.36 Vael, el Navegante | 12136–12348 | 401–406 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.37 Selene, la Velada | 12349–12612 | 407–414 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| I.38 Relaciones del Panteón y límites de canon | 12613–12644 | 415–416 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.1 Los pilares canónicos | 12649–12675 | 417–417 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.2 Historia de Tierra Mágica | 12676–12781 | 418–421 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.3 La edad moderna y la Concordia | 12782–12942 | 422–428 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.4 Las seis potencias de Edria | 12943–13000 | 429–430 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.5 Ciudades canónicas | 13001–13063 | 431–432 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.6 Gremios, órdenes e instituciones | 13064–13094 | 433–433 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.7 Magia, religión y cosmología social | 13095–13170 | 434–435 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.8 Tecnología, comercio y vida material | 13171–13203 | 436–436 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.9 Pueblos, culturas y pertenencia | 13204–13235 | 437–437 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.10 Conflictos activos del presente | 13236–13262 | 438–438 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.11 Fronteras, ruinas y regiones peligrosas | 13263–13289 | 439–439 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.12 Ley, guerra y diplomacia | 13290–13317 | 440–440 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.13 Cómo se vive en Tierra Mágica | 13318–13362 | 441–442 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| II.14 Registro de canon y límites de expansión | 13363–13408 | 443–444 | Presente a nivel de capítulo | No identificado | Cotejo integral pendiente. |
| Anexo canónico doce ascendencias | 13475–14050 | 10–57 (integrado) | Presente, cotejo total pendiente | No identificado | Evitar duplicación; auditorías v0.66–0.71 documentadas. |
| Referencia rápida y glosario/índice | 14051–14167 | 445–451 | Presente, cotejo total pendiente | No identificado | Índice paginado definitivo pendiente. |
| Procedencia histórica / estado interno | 13409–13474 | No se exige presencia | Excluido justificadamente como documentación de trabajo | No aplica | Conservar en fuente; examinar si alguna decisión vigente sólo consta aquí antes de excluir. |

### Estado y continuación (prevalece sobre continuación anterior)
Fase 0: fuentes vigentes, respaldo lectura reconstruido, DOCX históricos inspeccionados, matriz de presencia completada (52/52 capítulos presentes), no equivalencia exhaustiva. Fase 1: seleccionar contenido vigente, separar documentación técnica y evitar duplicar ascendencias. Próxima unidad REV-A003: preparar manifiesto de selección de líneas y procedimiento reproducible de conversión desde Maestro al DOCX; comenzar construcción integral editable sin usar los DOCX históricos como autoridad. Conservar C01–C09/X01 y cuestiones mágicas pertinentes para revisión del autor. No detener producción por cuestiones localizadas. Sin cambios canónicos. Detención obligatoria al entregar edición de revisión completa.

## REV-A003 — Selección editorial y generador editable (30-11-2026)
- Releído registro y Maestro vigente, mismo blob. Se conserva reconstrucción PDF anterior de 451 páginas con sus salvedades; no repetida.
- Manifiesto provisional `docs/editorial/seleccion_revision_autor.json` (commit 4a964e3f15d1d93897c86b1720b27857a1b9e344): partición exhaustiva sin huecos ni solapamientos de 14.167 líneas; 52 capítulos y 846.920 caracteres JS proyectados, anexo y referencia rápida incluidos. Excluye administración, archivo histórico, dos bloques exclusivamente técnicos con reemplazos editoriales derivados de la guía existente, nota de migración y anuncio CRAFT-13. Conserva CRAFT-12 mecánico; otras menciones técnicas y duplicaciones de ascendencias pendientes de análisis. No se cambia el Maestro.
- Comprobadas decisiones administrativas en cuerpo: 2 PD Disciplina (623,2055), máximo 3 iniciales (624), Familiar 3 PR/6 PD (739), 6 aumentos gratuitos (199), una resolución de área (4032). No se certifica todavía el resto de las precisiones administrativas.
- Generador `tools/editorial/generar_revision_autor.py` (commit b3d89d77277c97cff00d579b56c5c70bda03a860), lectura posterior idéntica: valida blob Git, partición y capítulos, llama Pandoc con tablas y TOC, verifica ZIP y XML y guarda huellas. No ejecutado contra Maestro completo: el conector recupera texto, pero el entorno local no resuelve github.com. No hay DOCX nuevo certificado ni PDF nuevo. No confundir código de producción documental con implementación del juego.
- Próxima unidad REV-A004: ejecutar generador sobre checkout autorizado, por ejemplo mediante flujo editorial de GitHub Actions; descargar DOCX, comprobar fidelidad textual, tablas, estilos y revisar render. Pendiente auditoría de duplicaciones y menciones técnicas. No declarar entrega integral hasta completar controles. Fase 1 activa; continuar autónomamente.

## REV-A004 — Primer borrador DOCX integral generado (30-11-2026)
- Rama editorial/rev-a004-docx, PR #132 abierto como borrador, commit f81b83a53c660f11027893a3be0e9bf4329a7ab4. Flujo editorial .github/workflows/manual-revision-autor.yml; sin cambios al canon o implementación del juego.
- Ejecución Actions 46421600358, artifact 15378802404 descargado realmente, ZIP 666.533 bytes, SHA256 8919cefb20cfbedeb309ccdd237baa273978025822d1ea1197d8dda929104fe6, coincide con digest de Actions. Contiene DOCX (395.160 bytes, SHA256 e159547948ef31b971575464c5d14b988a58dfd1b633f8925fb683ed26172bc4), Markdown (862.120 bytes, SHA256 aca659f5932b3393fec45662ca440cc94661cb3a9e46cf032572583265d29721) y manifest; huellas coinciden. Fuente blob 00f6bf608dbb45ff3a6d5a27347eab9b19d6fd4f, SHA256 1ed0ce9e4a90ddf20d1ba3be499adb2bbcdbf6ee485a0d1784764db9f7fc8903.
- DOCX abierto con python-docx, CRC correcto, 121 tablas nativas, 10.805 párrafos XML, cero dibujos, 52 Heading2 y 991 encabezados de contenido (AST Markdown y DOCX coinciden por niveles salvo encabezado adicional de índice). Campo TOC dinámico presente, índice no actualizado. La fuente contiene 121 bloques de tablas, diez de siete o más columnas (máximo 12), siete menciones a Foundry de carácter mixto; deben revisarse sin perder reglas (en particular 171 variantes de armas aprobadas). Comparación plana no idéntica por representación de tablas; equivalencia de contenido aún no certificada.
- Exportación local de prueba: PDF Carta 531 páginas, todas contienen texto, ninguna con NUL ni U+FFFD; renderizado parcial de PNG por límite temporal, inspección de muestra de página 1: título de índice en inglés y campo vacío, diseño básico sin arte. No se certifican todas las páginas ni se entrega PDF como revisión aprobada. Borrador DOCX/Markdown y ZIP entregables provisionales, no edición integral validada. Artifact accesible hasta 30-12-2026; respaldo permanente en Biblioteca no comprobado.
- Próxima unidad REV-A005: cotejar texto y tablas por bloque, resolver encabezados Markdown no interpretados, revisar siete menciones a Foundry y anexo sin duplicación, aplicar plantilla funcional, índice en español paginado y numeración, comprobar tablas anchas y exportación. Mantener cuestiones C01–C09/X01 y magia sin modificar reglas. Continuar autónomamente; no alcanzada detención obligatoria.

## REV-A005 — Cotejo del editable y primera maqueta paginada (30-11-2026)
- Recuperados DOCX/Markdown REV-A004; comparación AST de 4.851 bloques (se excluyen separadores decorativos y TOC), detectados 14 encabezados absorbidos por párrafos y U+FFFE en arcano-industrial. Se añadieron exclusivamente 14 líneas en blanco antes de encabezados y se sustituyó U+FFFE por guion ASCII en la proyección, sin cambiar Maestro. Verificación de igualdad de texto tras normalizar saltos y esa sustitución.
- Proyección REV-A005 SHA256 92443c7dbc9d950546852c3848de936f7359a179d370c12beb582fc324c2f9f8. Cotejo por AST tras conversión: 4.876 bloques de contenido, 1.005 encabezados (52 capítulos), 121 tablas y 3.456 celdas con texto y dimensiones de combinación coincidentes; cero diferencias textuales normalizadas o de tipo. 20 separadores Markdown no reaparecen como HorizontalRule en lectura inversa (decorativos). No certifica formato de énfasis ni todas las fórmulas. Se aplicó tipografía provisional, márgenes Carta 0,72 pulgadas, cabecera, folio dinámico, tablas ajustadas y cabeceras repetibles.
- Índice en español de 68 entradas con campo TOC y marcadores originales; cache reconstruida contra PDF real, 68/68 números coincidentes con destinos de marcadores. Texto XML del cuerpo fuera del índice idéntico al anterior. PDF 345 páginas, 1.005 marcadores, 65 enlaces PDF (diferencia 3 por analizar); cero páginas con NUL/U+FFFD o menos de 100 caracteres. DOCX SHA256 c7911fe964e47193d69cbbdcbde511fd3f61224909e493d4349873b62704f925; PDF SHA256 f29a3cd76e732625dee34b93900e9ef2724b093f2db9c478f417295699838cc7. Se renderizaron 345 páginas, inspección visual de muestra (11 páginas en contacto y p254 ampliada), no exhaustiva. Tabla PNJ p254: columnas extremas demasiado estrechas, palabras partidas; deben corregirse proporciones o adaptar a paisaje/fichas sin pérdida de celdas. Índice paginado provisional no certificado en Word tras actualización.
- Hallazgo documental: Maestro ratifica Lysendra en vertiente oriental del Espinazo, sudoeste de Erelia y noroeste de Solenar (2026-10-09); inventario geográfico v1 del proyecto aún dice abierto. Prevalece Maestro; no modificar mapa ni inventar geografía.
- DOCX paginado, PDF provisional, Markdown y ZIP de evidencias entregados en conversación. No se afirma respaldo en Biblioteca ni incorporación de scripts locales al repositorio. No se ha cambiado canon. Pendientes: resolver tablas anchas y 3 enlaces, revisar siete menciones a Foundry sin perder regla/variantes, anexo sin duplicación, recuperar recursos existentes y comprobar cobertura Maestro completa, inspección visual exhaustiva, registro de cuestiones sustantivas. Próxima unidad REV-A006: corregir tablas anchas, verificar enlaces y preparar cotejo final del contenido. Fase 3 activa; no alcanzada detención obligatoria.

## REV-A006 / REV-A007 — Ajuste de tablas anchas (30-11-2026)
- REV-A006 verificó maqueta REV-A005 paginada: 345 páginas, 121 tablas, 68 entradas de índice con números coincidentes, 65 enlaces y 1.005 marcadores. Sin generación nueva en esa unidad.
- REV-A007 ajustó anchos de columnas de diez tablas (índices Python 7,56,66,67,68,70,82,93,96,102) con 121 tablas conservadas. Dos exportaciones, 344 y 343 páginas; última muestra visual p252 corrige corte de Maniobra y conserva cifras de PNJ. Igualdad de nodos textuales XML respecto a REV-A005 paginado, cero destinos internos inválidos, cero páginas con NUL/U+FFFD, 1.005 marcadores y 65 enlaces.
- Intermedios locales REV_A007_PRUEBA.docx SHA256 f764138bbdecc441ff7be07fc531f819ffe09859e30f523f2aba8f34a41f51ba; REV_A007_PRUEBA.pdf SHA256 68d1b163fb7980aaf783c0565fe9d725fe079d9db166d6a6a48a763b66e8e416. No entregados como edición válida: índice desactualizado por repaginación, nueve tablas pendientes de comprobación visual individual, portada/arte no integrados. Registro de control verificacion_REV_A007.json y script ajustar.py en conversación. No se afirma respaldo de binarios en Biblioteca.
- REV-A008: recuperar intermedio; recalcular caché del índice, verificar discrepancia de tres enlaces, revisar nueve tablas restantes, integrar recursos existentes conforme a fase de revisión si procede, sin arte nuevo; después cotejo Maestro, revisión de menciones técnicas y registro de cuestiones sustantivas. No cambiar canon ni detener por cuestiones localizadas. Fase 3 abierta, continuar autónomamente.
