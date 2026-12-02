# Proyección editorial RJ-106 — 02-12-2026

**Estado:** fuente Markdown de lectura reconstruida, sin paginación, ilustraciones ni maquetación. No es una segunda fuente normativa. El Maestro es autoridad exclusiva; no editar la proyección a mano.

## Archivos

| Elemento | Ruta | Blob |
|---|---|---|
| Maestro vigente | `docs/Tierra_Magica_Manual_Maestro.md` | `1a30794b82433dc29e5439ce782df89ce5264399` |
| Proyección | `docs/editorial/lectura/Tierra_Magica_LECTURA_RJ106.md` | `e07810972525c2ba024a64198a3db94a80a7d5da` |
| Generador | `docs/editorial/lectura/proyectar_RJ106.mjs` | `dd0f131890c07883b7396e11b548d1bb4cb9c1f3` |

Desde raíz del repositorio, con Node.js:

```sh
node docs/editorial/lectura/proyectar_RJ106.mjs docs/Tierra_Magica_Manual_Maestro.md /tmp/Tierra_Magica_LECTURA_RJ106.md /tmp/RJ106_control.json
git hash-object /tmp/Tierra_Magica_LECTURA_RJ106.md
```

Con el Maestro de este manifiesto el blob esperado es `e07810972525c2ba024a64198a3db94a80a7d5da`. El generador falla ante anclas ausentes o duplicadas, capítulos fuera de orden, cantidades de Grimorio/B5 incompatibles o caracteres inválidos y notas Foundry residuales. Si cambia el Maestro, actualizar y volver a comprobar esta proyección; no sobrescribir el Maestro usando una salida generada.

## Cobertura y decisiones

- 38 capítulos consecutivos de Parte I y 14 de Parte II, 60 entradas del Grimorio (10/10/9/11/10/10), 12 claves B5 de consulta.
- Conservadas las ayudas finales de consulta, actualizadas en RJ-106.
- El anexo de dobles páginas de Ascendencias permanece íntegro en el Maestro como antecedente de maquetación. Se omite como bloque repetido en lectura; las entradas principales I.3 y reglas B5 prevalecen. No se ha certificado aquí una auditoría semántica exhaustiva de cada fragmento del anexo.
- Se excluyen preámbulo de trabajo, estado de consolidación, modelos técnicos de datos y archivo histórico externo.
- Adaptaciones de lectura (14): 
  - I.3 B5, nota de implementación
  - I.3 cardinalidad
  - I.7 tipos personalizados
  - I.9 variantes de armas
  - I.12 requisito abierto
  - I.18 anuncio técnico
  - I.18 transición
  - I.19 moneda
  - I.19 separar auditoría comercial
  - I.19 nota informática de moneda
  - I.19 cierre comercial
  - I.23 campos abiertos
  - I.23 separar auditoría técnica sin perder campos abiertos
  - I.23 cierre de perfiles
- Los apartados de auditoría técnica I.19/I.23 se mantienen completos en el Maestro; la proyección conserva explícitamente los límites de acceso comercial y los campos abiertos de los once perfiles.
- Función de proyección ejecutada contra el Maestro completo y generador comprobado con `node --check`; la reconstrucción integral desde el CLI y el cotejo con la maqueta anterior siguen siendo controles de la etapa de producción. No equivale a balance probado.

## Próxima etapa: reconstrucción de edición de lectura

1. Recuperar el paquete REV-A013 de fecha 30-11-2026 (ver registro de producción), comprobar huella y usar sus materiales de diseño y arte ya existentes, no su texto antiguo como fuente vigente.
2. Generar DOCX desde esta proyección; reaplicar portada, estilo, tablas nativas, retratos aprobados y referencias. No incluir el anexo duplicado.
3. Exportar PDF y recalcular índice y enlaces internos según la paginación real. Verificar 52 capítulos, 60 hechizos, 12 referencias B5 y cobertura de tablas.
4. Revisar la legibilidad visual, cortes y contenido antes de entregar DOCX/PDF. Mantener abierta la producción artística, balance empírico, créditos y preflight final. Las cuestiones mecánicas no resueltas conservan su estatus en el registro; X01 se cerró únicamente como error documental.
