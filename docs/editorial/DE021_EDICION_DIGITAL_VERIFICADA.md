# DE-021 · Edición ilustrada sincronizada y verificada para lectura digital

Fecha: 2026-12-04. Registro de producción; no forma parte del libro. Continúa el ajuste previo DE-020 de aperturas sin alterar el texto del Maestro.

## Libro generado y comprobado

- Fuente única: `docs/Tierra_Magica_Manual_Maestro.md`, blob `c95fae5fffe9424d4c8da7b2f1d4e44173b89669`, SHA-256 `e849fac05de7db9612902fc162d544414a1321c1e13d2134c307a2d9445a0816`.
- Archivo: **Tierra_Magica_Manual_Basico_Edicion_Ilustrada.pdf**, 553 páginas (3 preliminares + 550 folios del cuerpo), 62.398.448 bytes, SHA-256 `87e0c45d57bf49918d0b5277f41fcef8dd72e033da3077e304ae09d5cfd4a489`. [PDF de lectura guardado](https://chatgpt.com/library?file_id=libfile_6ef3c20121c48191891471461b9c2de3&account_id=personal). Confirmada creación y consulta posterior por nombre: ID y tamaño coincidentes. El PDF se distribuye como archivo separado; el repositorio conserva sus fuentes de fabricación editorial y controles.
- Los 52 capítulos, apertura y apéndice, 321 tablas, 1.966 filas de datos y 6.992 celdas de origen se preservan.
- Cotejo individual por regiones del PDF: **9.619/9.619 párrafos** completos de origen, 10.077/10.077 fragmentos de párrafo, **7.210/7.210 celdas impresas** (incluidas repeticiones de cabeceras), 323/323 grupos de filas. Se comparan signos, letras y cifras, normalizando exclusivamente espacios y Unicode NFC. Ningún carácter de sustitución, NUL o texto fuera de página; 226.700 ocurrencias de palabras fuente, cero faltantes en cotejo global. El primer control individual detectó 36 casillas de lista que se corrigieron con fuente de símbolos disponible. No fue necesario alterar la regla ni la fuente textual.
- Las tablas de 12 y 8 columnas se dividen en grupos consecutivos con la primera columna repetida; las filas permanecen completas, sin corte entre páginas. Se verificaron visualmente las páginas correspondientes.
- 61 enlaces y destinos de índice general, comprobados contra el encabezado efectivo del PDF; se corrigió el destino del Glosario. Se agregan folios de inicio calculados para las 15 entradas del índice temático. La portada conserva VIS-01; folios, margen interior alternante y texto seleccionable. 
- Render de todas las páginas; revisión de ocho hojas de contacto y muestras en tamaño de página de tablas, portadas, índice, aperturas, mapa y apéndice. Todas las fuentes del PDF incrustadas con mapa Unicode. Sin incidencias en el preflight digital automatizado. Se mantienen aperturas de capítulo independientes; queda una página con un párrafo breve al cerrar alquimia (p. PDF 307), además de dos láminas autónomas (p. 25 y 44). No se rellenan con lore nuevo.

## Inventario gráfico
Se cotejaron los 64 archivos de imagen del paquete histórico v0.63. Se recuperaron nueve retratos usados en v0.08–0.09 y acreditados por SHA-256 en el registro visual de Ascendencias. Las doce aperturas tienen título e imagen en la misma página. 38 colocaciones interiores (12 grupos de Ascendencias, 9 retratos, 4 láminas, 12 deidades y mapa) más portada. Todos los originales quedan intactos: se clasifican los duplicados exactos, derivados de retrato v0.35, originales de láminas con máscara, elementos de ornamento y muestras de referencia no publicables por contener texto rasterizado. La matriz no pretende certificar una identidad página a página con la base v0.75 de 451 páginas, cuyo PDF completo no está disponible en la carpeta histórica consultada. No se presenta como una ampliación de canon ni como nueva aprobación de iconografía.
 
## Reproducción
Usar el Maestro y el paquete de fuentes histórico acreditado en `EDICION_SINCRONIZADA_ACTIVOS.json` junto con el mapa canónico:
```bash
python tools/editorial/maquetar_edicion_sincronizada.py \
  --master docs/Tierra_Magica_Manual_Maestro.md \
  --assets /ruta/al/paquete/extraido \
  --manifest docs/editorial/EDICION_SINCRONIZADA_ACTIVOS.json \
  --map /ruta/al/Tierra_Magica_Mapa_Maestro.png \
  --output Tierra_Magica_Manual_Basico_Edicion_Ilustrada.pdf
python tools/editorial/verificar_edicion_sincronizada.py \
  Tierra_Magica_Manual_Basico_Edicion_Ilustrada.pdf \
  --preview-dir /ruta/previews
```
La compresión JPEG de la edición de lectura mantiene las dimensiones originales en píxeles sin remuestrear; la codificación del mapa y placas con alfa sigue siendo sin pérdida. Los originales verificados no se reescriben. Archivo anterior de 159.183.193 bytes reducido a 62.398.448 bytes (aprox. 61 % menos). El texto y las tablas permanecen seleccionables; la ornamentación se conserva como trazado vectorial.

## Gate para salida de imprenta y comercialización
Edición digital de lectura generada, guardada y verificada. **No equivale a certificación de imprenta ni lanzamiento comercial.** Resolución efectiva de portada 129,6 ppp (1103 × 1426), mapa 203,6 ppp, retrato divino mínimo 185,2 ppp. No se fabrican nuevos píxeles para simular calidad de origen. Pendiente especificación de la imprenta sobre sangrado, perfil ICC, tipo de papel, margen de encuadernación, cubierta/lomo/contracubierta y entrega requerida; verificar créditos/permisos, resolución de fuentes originales y densidad/paginación de la tirada física. No declarar PDF/X ni certificación de impresión sin esos datos.
