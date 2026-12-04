# Edición ilustrada sincronizada — prueba de composición DE-019

**Fecha:** 2026-12-04. Documento de producción, no publicable.

**Fuente única:** `docs/Tierra_Magica_Manual_Maestro.md`, blob `c95fae5fffe9424d4c8da7b2f1d4e44173b89669`, SHA-256 `e849fac05de7db9612902fc162d544414a1321c1e13d2134c307a2d9445a0816`. No se modificó el Maestro, sus reglas ni su canon.

## Composición ejecutada
Se reconstruyó una prueba integral en Carta (612 × 792 pt): portada VIS01 sin alterar el arte, índice general con 61 enlaces internos y 61 destinos de navegación, folios de cuerpo, doble columna para la prosa, tablas a ancho completo, encabezados repetidos y, cuando las columnas no caben manteniendo palabras enteras, grupos consecutivos que repiten la primera columna como identificador de fila. Se extrajeron solo funciones decorativas de la fuente histórica, no su texto obsoleto. Conserva el papel anterior, marco de filigrana, los doce grupos de Ascendencias con coincidencia de sus SHA-256 en el inventario visual, cuatro láminas adicionales procedentes de la base anterior, doce retratos de las divinidades y el mapa maestro sin recorte ni alteración geográfica. No se emplearon imágenes de muestras con reglas rasterizadas.

La matriz `EDICION_SINCRONIZADA_ACTIVOS.json` indica rutas y huellas de los activos en el paquete histórico de fuentes v0.63, preservado sin cambios. No es una nueva fuente de canon.

## Reproducción
Requiere Python 3, Pandoc (lector GFM), ReportLab, Pillow, PyMuPDF y fuentes Noto Serif y DejaVu Sans. Extraer el paquete histórico acreditado y ejecutar desde la raíz del repositorio:
```bash
python tools/editorial/maquetar_edicion_sincronizada.py \
  --master docs/Tierra_Magica_Manual_Maestro.md \
  --assets /ruta/al/paquete/extraido \
  --manifest docs/editorial/EDICION_SINCRONIZADA_ACTIVOS.json \
  --map /ruta/al/Tierra_Magica_Mapa_Maestro.png \
  --output Tierra_Magica_Edicion_Ilustrada_Sincronizada.pdf
```

## Resultado generado
- 552 páginas (3 preliminares, 549 de cuerpo).
- 52 capítulos, apertura, apéndice, 321 tablas fuente, 1.966 filas de datos y 6.992 celdas.
- 226.700 ocurrencias de palabras esperadas en el análisis estructural; 0 ocurrencias faltantes en la comparación de frecuencias con el texto extraído, 0 caracteres de sustitución, 0 segmentos de texto fuera de página.
- 29 colocaciones de ilustraciones y mapa en el cuerpo más la portada.
- PDF de 159.183.193 bytes; SHA-256 `0fdaadbcd6f891e852350f708e9d12bf449cdef38fc7016a7589f401b0070788`.
- Se revisaron visualmente muestras de portada, índice, tablas, prosa, aperturas y apéndice. El cotejo por frecuencias no constituye por sí solo certificación textual celda por celda.

## Estado y pendientes
Prueba de sincronización generada, no PDF definitivo de imprenta. Se detecta espacio libre en algunos finales de capítulo y alguna apertura de Ascendencia separada de su imagen; se requiere ajuste de composición y revisión de la conservación exacta de todas las láminas previamente utilizadas, revisión visual página a página (incluidas tablas con columnas agrupadas), verificación de resolución efectiva del mapa/arte, preflight de color/sangrado/encuadernación, índice y referencias, y empaquetado final. La transferencia persistente del PDF de prueba no se completó; se conservan el código, la matriz de activos y el informe en GitHub, y la prueba se ofrece como archivo de descarga de esta ejecución. No se da por publicada ni certificada la edición.

La única autoridad textual sigue siendo el Maestro.
