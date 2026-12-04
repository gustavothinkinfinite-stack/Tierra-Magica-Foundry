# DE-022 · Prueba de geometría de imprenta y originales gráficos

Fecha: 2026-12-04. Registro de producción; no forma parte del texto del libro. Continúa DE-021 sin alterar el Maestro ni la edición de lectura.

## Pruebas ejecutadas

Se produjeron realmente dos PDF separados a partir del archivo de lectura DE-021 (553 páginas, SHA-256 `87e0c45d57bf49918d0b5277f41fcef8dd72e033da3077e304ae09d5cfd4a489`):

| Archivo | Páginas | SHA-256 original | Copia verificada |
| --- | ---: | --- | --- |
| Interior, 2 preliminares + 550 folios | 552 | `e87c5f257da30e2e60a67497a678232d7d4bfaee8cfaade2d4b5c1bb788c499e` | [PDF interior](https://chatgpt.com/library?file_id=libfile_8a12e36c1ea08191bb9620d47fa900d7&account_id=personal) |
| Frente de cubierta VIS-01 | 1 | `3cbf537fec4b74fe5402c07ab405860996a13589752aab86443edd7838273ac8` | [PDF frente](https://chatgpt.com/library?file_id=libfile_5484b20989c88191ab217a012b27334d&account_id=personal) |

Medida de corte Carta aprobada, 215,9 × 279,4 mm; **sangrado provisional de 3 mm por lado**, MediaBox 221,9 × 285,4 mm, BleedBox y TrimBox explícitos. No se supone que la imprenta concreta acepte ese sangrado. El papel y el arte se extienden por reflexión únicamente fuera del corte; dentro del corte se reproduce la página original mediante Form XObject, sin recomposición, reducción, nuevo lore ni conversión de color. Interior de 276 hojas a doble cara antes de guardas u otras adiciones de la imprenta. Páginas individuales, no imposición ni cubierta envolvente.

Cotejo exhaustivo contra lectura DE-021: 552/552 páginas de texto idéntico, 552/552 con imágenes originales de idénticos píxeles decodificados y máscaras, 552/552 geometrías de texto (desviación máxima 0,000122 pt), 552 renders a 72 ppp con fracción máxima de píxeles cuya diferencia supera 2 niveles de canal inferior al 0,046%, 61 enlaces y marcadores conservados, fuentes incrustadas con Unicode, cero incidencias de control. Frente: render de corte idéntico. Inspección visual de frente, índice, inicio de cuerpo, mapa y muestras de tablas y cierre. La comparación a 36 ppp mostró sensibilidad al remuestreo subpíxel; se resolvió el diagnóstico reabriendo/cortando páginas y comparando a 72 ppp, además de identidad de objetos imagen y texto.

Ambos PDF se guardaron y volvieron a descargar. El interior conserva SHA y tamaño exactos (62.080.763 bytes). En el frente, el archivo guardado de 5.967.259 bytes tiene SHA `833afc77b1f253d6fbac7cda374bef28506875a8b9de1512ce98e27ad64fb76c`; sus metadatos fueron normalizados, pero las cajas de página, imágenes decodificadas y renders de toda la página a 72 y 144 ppp son idénticos. El original local de 5.942.307 bytes conserva título y advertencia de prueba en metadatos. No se presenta el frente como cubierta completa.

## Arte y créditos

Se comprobaron las 39 ilustraciones colocadas, incluida cubierta y mapa. 16 quedan por debajo de una referencia interna de priorización de 300 ppp (no es especificación universal ni exigencia de una imprenta elegida). Portada VIS-01 original 1103 × 1426, 129,6 ppp; mapa 203,6 ppp; doce retratos divinos 185,2–214,7 ppp; dos láminas anatómicas 268,1 ppp. Preservados valores y hashes de origen. La textura de papel a 144 ppp tiene función de fondo, no de información. No se inventó resolución con escalado. 
Se examinaron seis DOCX históricos recuperados, 39 medios de imagen entre ellos (27 únicos); el JPEG 8192 × 11488 es un marco de página de una versión anterior, no el original de tapa VIS-01, y la tapa histórica RJ107 mide 1000 × 1500. No se identificó contracubierta ni una fuente de mayor resolución de VIS-01 en lo consultado. No refuta la existencia de otros originales aportados en conversaciones no disponibles.
La matriz [inventario](DE022_INVENTARIO_PREPRENSA.json) incluye seis archivos de fuentes tipográficas, hashes y licencias observadas en el paquete local. La aprobación visual no acredita por sí sola los permisos de explotación comercial; créditos, autor/titular/editor a publicar, licencias y otros datos de edición requieren evidencia del propietario. No se declara ISBN ni licencia general por inferencia.

## Reproducir

```bash
python tools/editorial/preparar_prueba_imprenta.py \
  --source /ruta/Tierra_Magica_Manual_Basico_Edicion_Ilustrada.pdf \
  --source-sha256 87e0c45d57bf49918d0b5277f41fcef8dd72e033da3077e304ae09d5cfd4a489 \
  --paper /ruta/Enanos_Fuentes_v19/paper.jpg \
  --cover '/ruta/Tierra_Magica_Fuentes_Editorial_v06/tierra_mágica_ciudad_de_los_cielos.png' \
  --bleed-mm 3 --out /ruta/prueba
```

La opción `--verify-only` repite el cotejo de archivos ya generados. Precisa Python, PyMuPDF, Pillow, NumPy y pdffonts. La fuente de código y registros se incorporan al repositorio, no las copias binarias de los PDF. El cotejo preserva el Maestro blob `c95fae5fffe9424d4c8da7b2f1d4e44173b89669`.

## Gate pendiente

El bloque de geometría provisional queda ejecutado. **No se declara PDF/X, CMYK, aprobación de prueba física ni preparación final para tirada.** La [ficha para imprenta](DE022_FICHA_IMPRENTA.md) distingue datos verificados de los pendientes: imprenta real, ICC y condición de salida, papel/calibre real, encuadernación, medidas de lomo y cubierta completa, sangrado y zonas seguras, créditos/derechos y aceptación de arte. No se puede fijar lomo/contracubierta ni certificar impresión sin dichos datos. Conservar la edición de lectura DE-021 intacta; si no hay especificaciones nuevas, no regenerar sistemáticamente ni declarar cierre ficticio.
