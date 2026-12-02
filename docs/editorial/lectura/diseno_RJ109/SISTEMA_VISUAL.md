# RJ-109 — Sistema visual de la edición de lectura

Estado: muestra editorial provisional, no libro completo ni archivo para imprenta.

## Fuente y reproducción

- Proyección congelada: `docs/editorial/lectura/Tierra_Magica_LECTURA_RJ108.md`, blob `58f3ebc2c2bcf187bf3feedab743fb2067254e8d`.
- Maestro: `f6cacd4e9f1c547a10f0462c6f5fd99761b82a37` (sin alterar).
- Arte: portada y retrato de Eïra, archivos `image1.jpg` y `image2.jpg` recuperados del paquete REV-A013. No se crean ilustraciones nuevas. Paquete original SHA-256 `446f82b7edebb1fdb42780066f535313f99eb3fd771fd64dc14b2322257281b0`.
- Ejecutar `python generar_muestra.py RUTA_LECTURA.md RUTA_ARTE salida.pdf` con Python, ReportLab, Pillow y fuentes Liberation Serif/Sans y DejaVu Serif. Disposición de fuentes según rutas documentadas en el código.
- PDF de muestra: [Tierra_Magica_RJ109_Muestra_Editorial.pdf](https://chatgpt.com/library?file_id=libfile_c708c7e1891881919ed0a191b19a7d01&account_id=personal), 7 páginas, 1.672.396 bytes, SHA-256 `d74be077bc8cab47780622af15825ad087d3fc24bf5d371f3f6509966424a93a`.

## Sistema gráfico de referencia

- Carta (612 × 792 pt), margen lateral 43 pt; dos columnas de 252,5 pt con calle de 21 pt. Mantener lectura lógica, páginas completas y reflujo natural, sin forzar todo el texto a un prototipo fijo.
- Azul profundo #132A38: encabezados, tablas y banda de fórmulas. Bronce #AB834C: filetes ornamentales. Verde arcano #315E63: subtítulos, rótulos y acentos. Marfil #FFFDF7: papel. Tinta #202629, paneles #E5EDEC y #EEE6D3. Ornamento geométrico decorativo, no símbolo canónico.
- DejaVu Serif Bold para títulos, Liberation Serif para texto (10,5–11,8 pt en muestras), Liberation Sans Bold para subtítulos y etiquetas. Tablas: 10,1–10,2 pt en los ejemplos; cuando la anchura sea insuficiente, preferir tabla a página completa o dividida con encabezados repetidos, no microtipografía.
- Jerarquía: identificador de Parte, capítulo o unidad, título principal, separador, cuerpo. Folio de muestra, unidad citada y advertencia RJ-109. Reemplazar folio de muestra por paginación real e índice al construir la edición completa.
- Reglas: fórmula destacada, datos y referencias tabuladas, ejemplo y límites visualmente diferenciados; no convertir ejemplos en nuevas reglas.
- Ascendencias: título, cita del texto, ficha de datos, desarrollo de capacidades y límites. La muestra usa extractos; en el libro completo se preservará la totalidad del texto, incluidos límites, alternativas, ejemplos y creación.
- Historia: referencia temporal verificada, dos columnas narrativas y recuadro de aventura. No inventar fechas exactas ni mapas.
- Divinidades: retrato conservado, principio y epítetos, máxima, cuerpo canónico. La muestra reutiliza el arte disponible sin modificarlo. 
- Capítulos densos: tabla de Evocación de diez hechizos en ancho completo; no omitir resolución ni coste de ninguna entrada.
- Portada: conservar diseño existente. No estirar ni recortar imágenes. El arte original de 1000 × 1500 px no ha sido certificado para impresión final; verificación de preprensa separada.

## Criterio de validación

7 páginas renderizadas e inspeccionadas, 85 bloques medidos sin desbordar pie, no caracteres inválidos ni texto fuera de hoja observado. Ejemplos seleccionados del texto, no sustitución del manual. El propósito es validar la gramática de layout antes de implementar composición integral. No se afirma equilibrio mecánico ni imprenta definitiva.

Siguiente: transportar el sistema a un compositor con flujo automático, completo y verificable (no un PDF de muestras repetidas); conservar tabla de contenidos, texto, 306 tablas y 13 imágenes, controlar paginación y revisar los casos límite de tablas, listas largas y saltos de columna. Mantener límite de extensión como objetivo, no recortar reglas para alcanzarlo.
