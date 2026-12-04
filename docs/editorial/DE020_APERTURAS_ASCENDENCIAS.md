# DE-020 · Corrección de aperturas de ascendencias

Prueba de maquetación del 4 de diciembre de 2026. Alcance: títulos y arte principal de las doce ascendencias. No cierra la fase de imprenta.

En la prueba DE-019, la reserva fija de espacio permitía dibujar el título sin que entrara el arte principal. La composición ahora mide ambos elementos antes de dibujarlos y los traslada juntos si no caben. No reduce el arte, no cambia la posición relativa de las láminas complementarias en la secuencia ni modifica el Manual Maestro.

Se reprodujo DE-019 desde su commit, con el mismo Maestro, mapa y paquete de artes verificados por SHA-256. Siete separaciones confirmadas en el PDF anterior; doce aperturas juntas en la nueva prueba. Se verificaron la ubicación efectiva del encabezado y de su imagen y el tamaño del arte en ambos PDFs, y se revisaron visualmente las doce aperturas. La numeración de páginas del archivo incluye tres preliminares; el folio impreso no las incluye.

| Ascendencia | PDF anterior: título | PDF anterior: imagen | PDF nuevo: ambos | Folio impreso |
| --- | ---: | ---: | ---: | ---: |
| Humanos | 14 | 15 | 15 | 12 |
| Enanos | 19 | 20 | 20 | 17 |
| Élficos | 26 | 26 | 26 | 23 |
| Orcos | 31 | 32 | 32 | 29 |
| Goblinoides | 38 | 38 | 38 | 35 |
| Terios / Anihombres | 45 | 45 | 45 | 42 |
| Feéricos | 51 | 51 | 51 | 48 |
| Ankar | 59 | 59 | 59 | 56 |
| Cristálidos | 65 | 66 | 66 | 63 |
| Verdantes | 72 | 73 | 73 | 70 |
| Micelios | 80 | 81 | 81 | 78 |
| Coralios | 88 | 89 | 89 | 86 |

La prueba mantiene 552 páginas, 52 capítulos, 321 tablas (1966 filas de datos, 6992 celdas), 61 destinos de índice y las 29 colocaciones de arte interior más la portada. Se comprobaron todos los enlaces del índice, cero ocurrencias faltantes en el cotejo por frecuencia y cero segmentos de texto fuera de página; esto no sustituye una revisión celda por celda.

- SHA-256 del Maestro: `e849fac05de7db9612902fc162d544414a1321c1e13d2134c307a2d9445a0816`.
- SHA-256 del PDF de prueba: `af73a1e14d56a043ab9f5a1e211b4f565f2955d8a822b83953ca421e22074fae`.
- [Resumen técnico de la prueba](DE020_PRUEBA_APERTURAS.json).
- [Instrucciones de reproducción](EDICION_ILUSTRADA_SINCRONIZACION_DE019.md#reproducción): usar el generador actualizado, el mismo manifiesto de activos y el Maestro sin cambios.

Pendiente para imprenta: control visual integral de la edición, inventario completo de ilustraciones históricas y preflight según color, sangrado, resolución y encuadernación exigidos por la imprenta.
