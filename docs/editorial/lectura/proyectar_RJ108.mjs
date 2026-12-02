#!/usr/bin/env node
// Generador reproducible de proyección editorial RJ-108; no modifica el Maestro.
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
function proyectar(master){
 const marker1="# PARTE I — REGLAS VIGENTES Y GUÍA DE JUEGO", marker2="# PARTE II — CANON DEL MUNDO v1.2 INTEGRADO", end="# APÉNDICE — PROCEDENCIA DEL ARCHIVO NARRATIVO HISTÓRICO", refs="# REFERENCIA RÁPIDA, GLOSARIO E ÍNDICE TEMÁTICO — EDICIÓN DEL MANUAL BÁSICO";
 const once=(t,s)=>{if(t.split(s).length!==2)throw new Error("Ancla no única: "+s.slice(0,100));return t.indexOf(s)};
 const a=once(master,marker1),b=once(master,marker2),z=once(master,end),r=once(master,refs);
 if(!(a<b&&b<z&&z<r))throw new Error("Orden estructural incorrecto");
 let body=master.slice(a,z).trimEnd(); const consultation=master.slice(r).trimEnd(); const log=[];
 function patch(old,neu,label){once(body,old);body=body.replace(old,neu);log.push(label)}
 function range(first,last,replacement,label){const s=once(body,first),e=once(body,last);if(s>=e)throw Error(label);body=body.slice(0,s)+replacement+"\n\n"+body.slice(e);log.push(label)}
 patch("Estas decisiones fueron aprobadas editorialmente; su implementación Foundry y su equilibrio empírico son verificaciones técnicas independientes, no efectos automáticos de esta redacción.","Estas decisiones fueron aprobadas editorialmente; su equilibrio empírico requiere una verificación independiente.","I.3 B5, nota de implementación");
 patch("Para que la creación del Manual y la ficha de Foundry utilicen el mismo lenguaje, todo PJ de nivel 1 registra","Todo PJ de nivel 1 registra","I.3 cardinalidad");
 patch("Foundry puede registrar tipos personalizados para una campaña. Esa capacidad es una extensión operativa:","Una campaña puede utilizar tipos personalizados, sin alterar el canon:","I.7 tipos personalizados");
 patch("de la tabla anterior, el catálogo oficial de Foundry contiene","de la tabla anterior, el catálogo oficial contiene","I.9 variantes de armas");
 patch("permanece canónico sin rango mínimo cuantificado; Foundry no inventa uno.","permanece canónico sin rango mínimo cuantificado.","I.12 requisito abierto");
 patch("El siguiente bloque es **CRAFT-13 — Implementación Foundry VTT del sistema de fabricación**.\n\n","", "I.18 anuncio técnico");
 patch("El bloque CRAFT-13 anunciado en el cierre de CRAFT-12 corresponde a la implementación digital, no a una condición para utilizar las reglas de mesa del capítulo 18. La lectura del libro continúa con el capítulo 19. El cierre editorial no certifica una implementación de Foundry ni el balance de nuevos Perfiles.","La lectura continúa con el capítulo 19. Los procedimientos de fabricación no requieren una aplicación digital; el cierre editorial no certifica el balance de nuevos Perfiles.","I.18 transición");
 patch(" En Foundry la fuente autoritativa se almacena como un entero de cobres.","","I.19 moneda");
 range("### Auditoría de disponibilidad en Foundry (pendiente de conciliación)","### Catálogo monetario de equipo","### Disponibilidad y acceso\n\nNo existe una correspondencia universal ratificada entre las cinco categorías de Disponibilidad y los niveles de mercado. La ausencia de categoría no equivale a Común; no se atribuyen nuevas clasificaciones a bienes por inferencia. El nivel comercial no demuestra derecho legal a comprar un artículo Restringido.","I.19 separar auditoría comercial");
 patch("> **Nota técnica para Foundry:** el sistema preserva el valor original del campo legado crowns y marca el Actor como pendiente hasta que una persona confirme la conversión o el archivo sin conversión.\n\n","", "I.19 nota informática de moneda");
 patch("La nota técnica de Foundry describe una implementación pendiente de conciliación. No se utiliza como tabla de equivalencias canónicas, no autoriza automáticamente compras Restringidas y no cambia ninguna clasificación del catálogo. La adquisición narrativa y la automatización digital se distinguen hasta que exista una resolución explícita de esas correspondencias.","Las categorías del catálogo no se cambian por inferencia y ninguna equivalencia de nivel de mercado autoriza automáticamente compras Restringidas.","I.19 cierre comercial");
 patch("Cada adaptación al runtime requiere resolver esos campos de forma explícita, no por inferencia.","Cada ficha concreta requiere resolver esos campos de forma explícita, no por inferencia.","I.23 campos abiertos");
 range("### Conciliación documental con el compendio Foundry VTT","### Leer la amenaza según la situación","### Límites de los once perfiles de referencia\n\nCivil conserva el ataque sin cuantificar; Soldado, el intervalo de Daño 7–8; Canalizador hostil, Maná 15, Canalización +6 y Protección posible 0–1 sin repertorio universal de hechizos; Centinela de Bronce, Defensa Corporal sin valor numérico establecido; Troll dominante, las capacidades y Reacciones especiales sólo cuando correspondan. Los perfiles de referencia no convierten diseños adicionales ni ejemplos ilustrativos en nuevas entradas canónicas.","I.23 separar auditoría técnica sin perder campos abiertos");
 patch("La tabla y los ejemplos de este capítulo siguen siendo referencias del Manual. La conciliación técnica del Compendio descrita anteriormente conserva su fecha y alcance: los 11 perfiles, los 11 encuentros ilustrativos y los Actores originales adicionales no constituyen una afirmación de que todos sean fichas exhaustivas, nuevas entradas canónicas o una prueba de ejecución en Foundry.","Los 11 perfiles y los 11 encuentros ilustrativos son referencias del Manual, no necesariamente fichas exhaustivas ni nuevas entradas canónicas.","I.23 cierre de perfiles");
 // RJ-108: conservar la incorporación editorial de Coralios del anexo histórico sin duplicar el anexo.
 const coralio = master.match(/^La \*\*Vigilia de las Aguas Turbias\*\*, posterior a la Fractura del Cielo,[^\n]+$/gm);
 if(!coralio || coralio.length!==1) throw Error("Entrada editorial Coralios no única");
 const entryStart=once(body,"##### Coralios\n"), entryEnd=body.indexOf("\n##### ",entryStart+1);
 if(entryEnd<0)throw Error("Límite de Coralios no encontrado");
 const entry=body.slice(entryStart,entryEnd);
 const insertion="###### Historias para comenzar una aventura";
 once(entry,insertion);
 body=body.slice(0,entryStart)+entry.replace(insertion,coralio[0]+"\n\n"+insertion)+body.slice(entryEnd);
 log.push("Coralios: referencia histórica del anexo actualizada");
 const out="# Tierra Mágica — Manual Básico\n\n> Edición de lectura derivada del Manual Maestro; revisión editorial RJ-108. No constituye una segunda fuente normativa ni una edición final de imprenta.\n\n"+body+"\n\n"+consultation+"\n";
 const part2=out.indexOf(marker2),consult=out.indexOf(refs);
 const nums=t=>[...t.matchAll(/^## (\d+)\. /gm)].map(x=>Number(x[1]));
 const n1=nums(out.slice(0,part2)),n2=nums(out.slice(part2,consult));
 if(n1.length!==38||n1.some((v,i)=>v!==i+1)||n2.length!==14||n2.some((v,i)=>v!==i+1))throw Error("Cobertura/orden de capítulos incorrecto");
 const spell=out.slice(once(out,"## 12. Grimorio canónico"),once(out,"## 13. Técnicas"));
 const rows=[...spell.matchAll(/^\| Hechizo \| Grado \| Maná \| Resolución canónica \|\n^\|[^\n]+\|\n((?:^\|[^\n]+\|\n)+)/gm)].map(x=>x[1].trim().split("\n").length);
 if(rows.join(",")!=="10,10,9,11,10,10")throw Error("Conteo de Grimorio incorrecto");
 const b5=[...out.slice(consult).matchAll(/^\| \*\*B5-I(\d\d)\*\* \|/gm)].map(x=>x[1]);if(new Set(b5).size!==12||b5.length!==12)throw Error("Índice B5 incompleto");
 if(/[\u0000\ufffe\ufffd]/.test(out)||/\bFoundry\b/i.test(out)||out.includes("# ANEXO CANÓNICO")||out.includes("# ESTADO DE CONSOLIDACIÓN"))throw Error("Contenido técnico o carácter inválido residual");
 return {out,report:{partI:n1.length,partII:n2.length,grimorio:rows,hechizos:rows.reduce((a,b)=>a+b,0),B5:b5.length,adaptaciones:log,excluye:["preámbulo de trabajo y archivo histórico","estado de consolidación y modelo de datos CREA-11","anexo histórico de doce dobles páginas; I.3 y B5 permanecen","auditorías técnicas I.19 e I.23, con límites de juego conservados"]}};
}
const [input='docs/Tierra_Magica_Manual_Maestro.md',output='Tierra_Magica_LECTURA_RJ108.md',reportPath=output+'.json']=process.argv.slice(2);
if(resolve(input)===resolve(output)||resolve(input)===resolve(reportPath)||resolve(output)===resolve(reportPath))throw new Error('Rutas de entrada y salida deben ser distintas');
const src=readFileSync(input,'utf8');
const {out,report}=proyectar(src);
const sha=t=>createHash('sha256').update(t,'utf8').digest('hex');
writeFileSync(output,out,'utf8');
writeFileSync(reportPath,JSON.stringify({...report,fuenteSHA256:sha(src),salidaSHA256:sha(out)},null,2)+'\n','utf8');
console.log(JSON.stringify(report,null,2));
