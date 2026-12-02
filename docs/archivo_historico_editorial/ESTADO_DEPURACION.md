# Estado de la depuración editorial integral

Registro interno de producción. No se incorpora al libro ni constituye autoridad normativa o narrativa.

Orden del autor: 02-12-2026. Fuente oficial única: `docs/Tierra_Magica_Manual_Maestro.md`, rama `main`. Conservar las versiones originales en Git y, para el material retirado del libro, en este archivo histórico. No expandir lore ni cambiar reglas fundamentales. Trabajar en bloques de dos a cuatro capítulos completos y no solicitar aprobaciones editoriales ordinarias. Preservar todo canon confirmado; si una contradicción sustantiva no tiene solución sustentada por el canon vigente, documentarla fuera del libro y no modificarla arbitrariamente.

## Avance

| Bloque | Unidad | Resultado | Commit verificado |
|---|---|---|---|
| DE-001 | Apertura, I.1–I.2 | Apertura orientada al lector; instrucciones y trazabilidad archivadas; redacción armonizada; tablas, ejemplos, condiciones y mecánicas conservados. | `052c388907e91530c9cc45659d58f27109ba084e` |
| DE-002 | I.3–I.4 | Nueve pasos coherentes con el procedimiento y lista de control; fichas de doce familias conservadas; códigos de auditoría sustituidos por referencias comprensibles; redacción de progresión armonizada; 26 Habilidades y tablas íntegras. | `b32de6e7d178f5d36e0138010c0bcf5b848ad013` |
| DE-003 | I.5–I.8 | Depuración de Rasgos, viaje, movimiento, Escala, maniobras y combate. Referencias B5/CRAFT convertidas en nombres de apartados; daño tras Protección diferenciado del daño final; tablas y ejemplos conservados. | `03e6e87949934d7b9c5bbc2beca98c428e72592a` |
| DE-004 | I.9–I.12 | Depuración de equipo, heridas, magia y Grimorio; propuestas no aprobadas y nombres antiguos archivados, referencias técnicas convertidas en apartados; preservados todos los perfiles jugables. | `8853ee904603d34b7677d544843e52433569158c` |

- Progreso: 12 de 52 capítulos principales, más apertura.
- Archivo literal de origen: [DE-001_apertura_I.1-I.2.md](DE-001_apertura_I.1-I.2.md).
- Blob anterior: `acb617c20bc1274fdee7b79d5b3a1375b3fd25f8`.
- Blob posterior: `5fd8dc197568b7dc0bd816b9911fac7f9c768b82`.
- Verificación: contenido descargado desde main idéntico al escrito; capítulo I.3 y todo el resto del documento idénticos al texto anterior; sin marcadores internos detectados en la apertura ni I.1–I.2.
- Se mantiene la voz española rioplatense y la numeración de capítulos. La apertura se titula «Tierra Mágica — Manual básico» y la Parte I «Reglas y guía de juego»; al sincronizar la edición ilustrada adaptar, si procede, los identificadores del proceso de maquetación a estos encabezados.
- Archivo literal del bloque DE-002: [DE-002_I.3-I.4.md](DE-002_I.3-I.4.md).
- Blob origen DE-002: `5fd8dc197568b7dc0bd816b9911fac7f9c768b82`; blob depurado: `7460c8e52dd4143433a623337149967003dd3a9c`.
- Verificación DE-002: lectura posterior idéntica al escrito; apertura, I.1–I.2 e I.5 en adelante idénticos al contenido previo. Las 453 filas de tablas permanecen idénticas; las doce familias de Ascendencia y las 26 Habilidades están presentes. Se conservó el presupuesto, las fórmulas, las condiciones, las fechas y los ejemplos; no se añadieron reglas ni lore. Se corrigió la discrepancia de los pasos 12/9 y el nombre de las variantes registrables Feéricas y Terio/Anihombre según la lista oficial del mismo capítulo.
- La sección denominada antes «Cierre normativo de Ascendencias» ahora se titula «Interacciones de las capacidades de Ascendencia». Al depurar los capítulos restantes, reemplazar referencias a B5, su índice y claves internas por referencias directas de lectura sin perder sus reglas: B5-I01: Movimiento entre medios; B5-I02: Escala efectiva, Enraizar y Derribar; B5-I03: Sentidos y ocultación; B5-I04: Enlace Micelial; B5-I05: Respiración Teria, Coralios y Anfibio; B5-I06: Hobgoblin y Ojo para la Oportunidad; B5-I07: Voluntad, Ojo y Ayuda; B5-I08: Conductor Vivo; B5-I09: Sustento y biomas; B5-I10: 0 Vida y simultaneidad; B5-I11: Rasgos equivalentes; B5-I12: Costes profesionales.
- Archivo literal DE-003: [DE-003_I.5-I.8.md](DE-003_I.5-I.8.md).
- Blob origen DE-003: `7460c8e52dd4143433a623337149967003dd3a9c`; blob depurado: `eef0944ab73f0bdd15fc8b353f413264d9c98f89`.
- Verificación DE-003: lectura posterior idéntica a lo escrito; fuera del bloque no hay cambios; las 496 filas de tablas conservan sus datos numéricos y reglas. Se mantienen ejemplos, usos y costes. Se corrigió la denominación del cálculo intermedio de daño tras Protección para aplicar Inmunidad, Resistencia y Vulnerabilidad antes de determinar daño final, conforme a la fórmula existente del propio I.8; no se creó una mecánica. Se armonizó Derribar con la declaración y pago del flujo de I.2.
- Referencias CRAFT eliminadas de I.5–I.8 usan nombres del capítulo 18: Calidad y modificaciones; Trampas y construcciones; Runas, piedras y engarces; Objetos mágicos, encantamientos y sintonización; Ingeniería y dispositivos; Catálogo de proyectos y recetas de referencia. Al depurar I.18 conservar esos nombres sin identificadores internos.
- Archivo literal DE-004: [DE-004_I.9-I.12.md](DE-004_I.9-I.12.md).
- Blob origen DE-004: `eef0944ab73f0bdd15fc8b353f413264d9c98f89`; blob depurado: `720eddf3d2c8c752c17879a3b0c7cafb04275dfe`.
- Verificación DE-004: lectura posterior idéntica a lo escrito; fuera del bloque no hay cambios. Conservadas 624 filas de tablas jugables con todos sus valores numéricos, 29 perfiles y 171 variantes de armas, cinco perfiles y 89 variantes de armadura, tres perfiles y 51 variantes de escudo, los 25 objetos de equipo/suministros (incluidos Kits) y los 60 hechizos. Se retiraron 19 filas de tablas internas de propuestas; sus datos y listados originales permanecen en el archivo literal. Las 44 propuestas de armas, seis de armaduras, seis de escudos, 75 de equipo y nombres históricos del Grimorio no se presentan como opciones disponibles. Se mantuvieron las limitaciones de Contramagia, Reconstrucción y las demás reglas, sin incorporar fórmulas o efectos nuevos.
- El capítulo I.12 ahora se denomina «Grimorio» y la disciplina Percepción se presenta incluyendo sus ilusiones, conforme a las seis Disciplinas definidas en I.3/I.11. Se eliminaron IDs de recetas REF-ALQ en I.9–I.12; los nombres de recetas permiten consulta directa en el capítulo 18. Al depurar I.18 mantener títulos e identidades de recetas y convertir IDs internos en referencias legibles.
- Próximo bloque: I.13 (Técnicas), I.14 (Familiares, vínculos e invocaciones), I.15 (Ritualismo) e I.16 (Alquimia). Continuar en orden hasta II.14; revisar apéndices y ayudas de consulta, auditar coherencia global y sincronizar la edición ilustrada antes de producir y verificar el PDF definitivo.
