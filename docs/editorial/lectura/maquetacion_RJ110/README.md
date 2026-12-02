# RJ-110 — Composición integral del manual

Estado: edición de lectura provisional producida; no certificación para imprenta.

Fuente: RJ-108 (proyección `58f3ebc2c2bcf187bf3feedab743fb2067254e8d`, Maestro `f6cacd4e9f1c547a10f0462c6f5fd99761b82a37`), DOCX congelado con SHA-256 `4548a540f6d35b10be0e92d9c22c81f9a7702ec91fbf7421916af22b4c0b969e`. Conserva íntegramente 52 capítulos, 306 tablas, 13 ilustraciones, texto y orden; 13 imágenes originales con bytes idénticos.

Implementación: python-docx, LibreOffice headless, PyMuPDF, Pillow, fuentes Liberation Serif/Sans y DejaVu Serif. Composición híbrida de 100 grupos a dos columnas (umbral 3000 caracteres entre tablas, grandes títulos, imágenes y fórmulas), 200 transiciones continuas; tablas nativas a ancho completo. Cuerpo 10,5 pt; paleta de RJ-109 aplicada a títulos, reglas, tablas, bordes y recuadros; papel blanco por economía de impresión, 12 retratos ampliados proporcionalmente a 3,35 pulgadas. La muestra manual RJ-109 no se reproduce página por página: se adapta a flujo editable integral.

## Reproducción

1. Recuperar el DOCX RJ-108 exacto. La proyección fuente está en `docs/editorial/lectura/Tierra_Magica_LECTURA_RJ108.md`; arte de REV-A013 recuperado previamente. El índice de 59 entradas y anclas se conserva aquí en `indice.json`.
2. Ejecutar `python maquetar.py entrada_RJ108.docx salida_RJ110.docx indice_salida.json indice.json`.
3. Renderizar el DOCX provisional a PDF con LibreOffice; ejecutar `python actualizar_indice.py salida_RJ110.docx provisional.pdf indice_salida.json`.
4. Renderizar nuevamente; verificar que cada entrada del índice coincide con el marcador PDF.
5. `verificar.py` conserva el control utilizado en el workspace (rutas relativas rj108/output, rj110/output y rj110/indice.json); adaptar ruta de trabajo si corresponde.

## Resultado observado

- 423 páginas frente a 469 en RJ-108 y 554 en RJ-107; 46 y 131 páginas menos respectivamente.
- 306 tablas editables, 13 imágenes visibles en 13 páginas, 57 tratamientos de recuadro, 59 números y vínculos de índice válidos, 1452 marcadores.
- Igualdad exacta de la secuencia de texto, tablas y relaciones de dibujo en XML de cuerpo; medios comparados por SHA-256; comprobación de extracción PDF contra fuente (los seis tokens largos adicionales que se fragmentan por salto de línea se verifican completos al unir espacios). Ningún texto fuera de hoja, caracteres inválidos ni páginas vacías detectados.
- Render de 423 páginas y control panorámico, inspección ampliada de casos representativos. No revisión a escala de detalle de cada página ni prueba de mesa ni certificación de impresión.
- `Tierra_Magica_RJ110.docx`: 8.575.292 bytes, SHA-256 `0f673533037491539206a0638d43c041042c6080c9acb035130899ebd94f5bd7`.
- `Tierra_Magica_RJ110.pdf`: 13.771.152 bytes, SHA-256 `fcc9a72581213c0eba5eaa5a1a5ef69fa32fceda3a2938b8a4a70988446acbdd`.
- Los archivos se produjeron y entregaron en conversación; no se confirmó guardado persistente. No incluir referencias de archivo no comprobadas.

## Siguiente intervención

Preparar producción gráfica diferencial y preimpresión, empezando por la planificación de arte de ascendencias, mapa ratificado y aperturas de partes, sin repetir auditorías del texto. El diseño completo ya existe; no sacrificar legibilidad o contenido para reducir extensión. La incorporación de ilustraciones nuevas requiere definir y aprobar identidad y procedencia; no prometer impresión final con las resoluciones actuales.
