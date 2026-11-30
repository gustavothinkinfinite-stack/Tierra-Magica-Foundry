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
