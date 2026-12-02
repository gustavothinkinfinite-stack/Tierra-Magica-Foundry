# Archivo histórico — depuración editorial, bloque 1

Copia literal de la apertura y los capítulos I.1–I.2 antes de su depuración (02-12-2026). No constituye una fuente activa de reglas o canon. La única fuente oficial es `docs/Tierra_Magica_Manual_Maestro.md`.

Blob de origen: `acb617c20bc1274fdee7b79d5b3a1375b3fd25f8`. La versión íntegra de origen permanece en el historial de Git.

---

# Tierra Mágica — Manual Maestro Único de Trabajo

> **FUENTE ÚNICA ACTIVA DE DISEÑO Y EDICIÓN.** Desde esta consolidación, este archivo es la guía operativa única para construir, revisar y preparar el libro de **Tierra Mágica / Foundry T.M.**. Las reglas vigentes, el canon narrativo vigente, el material editorial y el archivo de recuperación se reúnen aquí. Los documentos anteriores permanecen sólo como respaldo histórico en Git/GitHub y no deben volver a usarse como autoridad paralela.

## 0. Cómo usar este documento

### Regla de fuente única

Toda decisión nueva que afecte reglas, creación de personaje, magia, equipo, Familiares, mundo, religiones, pueblos, economía o cualquier otra parte del juego debe incorporarse **primero en este archivo**. Foundry VTT, referencias rápidas, hojas, PDFs, DOCX y futuras maquetas son derivados: implementan o presentan lo definido aquí, pero no crean canon por sí mismos.

Si se descubre una contradicción, no se corrige silenciosamente en otro documento. Se corrige aquí, se registra el motivo en Git y después se propaga a la implementación.

### Anexos técnicos controlados

El Manual Maestro puede delegar **especificaciones técnicas extensas y reproducibles** a anexos especializados cuando duplicarlas aquí perjudicaría su mantenimiento. Esa delegación no crea una segunda autoridad narrativa.

Para símbolos visuales, el registro técnico autorizado es:

`docs/visual/SIMBOLOS_CANONICOS.md`

Ese archivo sólo puede desarrollar entidades y símbolos previamente autorizados por este Manual. Una ficha visual adquiere estado **CANON** únicamente después de aprobación explícita y de que este Manual registre o remita a esa definición. Si ambos documentos entran en contradicción, prevalece el Manual Maestro y la ficha técnica debe marcarse como inconsistente hasta corregirse.

Los activos `SVG/PNG` derivados implementan la ficha técnica; no crean canon por sí mismos.


### Protección contra pérdida de información

Ninguna fuente histórica vuelve a eliminarse por considerarse «vieja» hasta comprobar que su contenido útil está integrado o archivado dentro de este Manual. El historial de Git constituye el respaldo de versiones anteriores.

Este Manual distingue tres clases de contenido:

1. **VIGENTE:** regla o canon que se usa para jugar y desarrollar.
2. **EN DESARROLLO:** material que puede evolucionar, pero está aquí para trabajarse.
3. **ARCHIVO RECUPERADO / NO NORMATIVO:** texto histórico conservado para que ninguna idea se pierda; no prevalece sobre el contenido vigente hasta ser ratificado e integrado.

### Fuentes recuperadas revisadas

| Fuente | Estado dentro de este Manual |
|---|---|
| Manual Básico v0.2 Playtest — Panteón Unificado — Rev. Familiares | Fuente principal de recuperación de redacción extensa, mitología y material histórico. Sus mecánicas incompatibles con 1.0 no se reintroducen. |
| Manual Básico v0.2 Playtest — Panteón Unificado | Sustituido por la revisión de Familiares; no aporta contenido vigente adicional que justifique una segunda fuente. |
| Manual Básico v0.1 Playtest — Panteón Primordial | Antecedente histórico; su contenido útil está contenido o superado por v0.2 Rev. |
| Manual Básico v0.1 Playtest — Actualizado Eïra | Antecedente histórico; su desarrollo útil de Eïra está contenido o superado por v0.2 Rev. |
| Manual Básico v0.1 Playtest | Antecedente histórico; sustituido por versiones posteriores. |
| Canon del Mundo v1.2 — Panteón Unificado | Canon narrativo vigente. Su contenido completo se integra en la Parte II. |
| Canon del Mundo v1.1 — Panteón Unificado | Sustituido por v1.2; no contiene desarrollo sustantivo exclusivo que deba prevalecer. |
| Manual Básico 1.0 + auditorías 1.0.14 de GitHub | Autoridad mecánica usada para corregir y consolidar el núcleo vigente en la Parte I. |

### Estructura de trabajo

- **Parte I:** reglas y procedimientos vigentes para jugar.
- **Parte II:** Canon del Mundo v1.2 integrado íntegramente como referencia narrativa.
- **Anexo histórico externo:** el antiguo archivo narrativo de la Parte III fue retirado del circuito activo y se conserva en el repositorio únicamente para trazabilidad.
- **Anexo de doce Ascendencias:** antecedente editorial conservado, subordinado a I.3 y B5; no se publica como duplicación de las fichas vigentes.
- **Referencia rápida, glosario e índice temático:** ayudas de consulta derivadas del contenido vigente.
- **Estado de consolidación y notas técnicas:** documentación interna de producción, no parte del cuerpo de lectura.

---

## Estructura del libro y numeración de consulta

La edición de lectura conserva la numeración de los 52 capítulos principales que ya están organizados en este Manual. Las referencias de capítulo sin prefijo en la Parte I apuntan a esa misma parte; para los temas del mundo se usa el prefijo II.

| Bloque | Capítulos |
|---|---|
| Fundamentos y creación | I.1–I.5 |
| Movimiento, maniobras, combate, equipo y recuperación | I.6–I.10 |
| Magia, Grimorio, Técnicas, Familiares y Ritualismo | I.11–I.15 |
| Alquimia, ingeniería, proyectos y economía | I.16–I.19 |
| Pueblos, identidad, vehículos, PNJ y dirección de juego | I.20–I.24 |
| Cosmología, Primordiales y Luminarias | I.25–I.38 |
| Mundo, historia, sociedades y vida material | II.1–II.9 |
| Conflictos, exploración, ley, vida cotidiana y continuidad del canon | II.10–II.14 |
| Consulta | Hoja rápida, índice B5, glosario e índice temático |

El número definitivo de página pertenece a la edición maquetada y no se anticipa en esta fuente.

# PARTE I — REGLAS VIGENTES Y GUÍA DE JUEGO

## 1. Qué es Tierra Mágica

### Una aventura por comenzar

*El vapor escapa de una vieja máquina mientras una tormenta amenaza con apagar las luces del camino. Al otro lado de un puente deteriorado, alguien pide auxilio. Una exploradora examina los apoyos de madera, un compañero prepara sus herramientas y otra aventurera considera utilizar su magia.*

*Tienen poco tiempo. ¿Cruzan de inmediato, buscan otro camino o trabajan juntos para asegurar el paso?*

**En Tierra Mágica, esa decisión está en tus manos.**

Tierra Mágica es un juego de rol ambientado en un mundo de fantasía medieval arcano-industrial, donde la magia convive con la tecnología de vapor, la ingeniería arcana, las armas tradicionales y las criaturas fantásticas. Es un mundo de dioses, pactos y familiares mágicos, donde el conocimiento, la preparación y las decisiones pueden cambiar el destino de una aventura.

### ¿Qué es un juego de rol?

Un juego de rol es una experiencia compartida en la que un grupo de personas crea una historia a través de las decisiones de sus personajes. No necesitás saber actuar ni memorizar todas las reglas para comenzar: basta con imaginar la situación, decidir qué intenta hacer tu personaje y participar junto a los demás.

Los **jugadores** interpretan a sus personajes y deciden cómo actúan. El **Director de Juego (DJ)** presenta el mundo, describe las situaciones, interpreta a sus habitantes y resuelve las consecuencias de las acciones siguiendo las reglas.

Entre todos construyen una aventura cuyo desenlace no está escrito de antemano.

Cuando el resultado de una acción es incierto y tiene importancia, las reglas y los dados ayudan a resolverlo.

### Tu personaje, tu camino

En Tierra Mágica no estás obligado a elegir una clase de personaje. Podés construir su identidad y desarrollar distintas capacidades según su historia, tus decisiones y los requisitos de las reglas.

Un personaje puede aprender a combatir, investigar, fabricar objetos o utilizar la magia, combinando competencias a medida que se desarrolla.

El juego busca que los personajes puedan convertirse en héroes sin que cada nuevo nivel les otorgue automáticamente una bonificación a todas sus capacidades.

La experiencia amplía sus opciones y conocimientos, pero incluso un veterano debe respetar los peligros reales del mundo. Su Defensa, Protección, posición, Reacciones y preparación pueden ser decisivas.

### Principios del juego

- **Coherencia antes que complicación.** las reglas buscan representar situaciones de manera consistente, sin intentar simular cada detalle de la realidad.
- **Tirar cuando importa.** los dados intervienen cuando existe incertidumbre significativa, no para cada acción cotidiana.
- **La situación determina las posibilidades.** También establece qué competencia necesita el personaje.
- **La táctica empieza antes de tirar.** las decisiones sobre posición, preparación y método influyen en el resultado.
- **Modificadores controlados.** Las bonificaciones y penalizaciones circunstanciales se mantienen contenidas; normalmente su total queda entre -3 y +3.
- **Ventaja y Desventaja.** Representan circunstancias importantes sin acumular bonificaciones indefinidamente.
- **Progresión controlada.** Subir de nivel no concede una bonificación universal.
- **Recursos diferenciados.** El dinero permite adquirir recursos del mundo; los Puntos de Desarrollo (PD) y los Puntos de Rasgo (PR) representan el desarrollo del personaje y se utilizan según sus propias reglas.
- **Los límites de las capacidades.** Una tirada elevada no concede conocimientos, competencias ni posibilidades físicas que el personaje no posee.
- **Simplicidad de resolución.** Siempre que sea razonable se emplea el mismo procedimiento de resolución, evitando recursos secundarios innecesarios.

## 2. Regla fundamental

### Los dados y las pruebas

Para resolver muchas situaciones se utilizan dos dados de diez caras (2d10). Cada dado tiene resultados del 1 al 10; al sumar ambos, se obtiene un valor entre 2 y 20.

A ese resultado se añaden el Atributo, que representa una capacidad propia del personaje, la Habilidad pertinente, que representa su competencia, y los modificadores que correspondan a la situación.

El resultado se compara con la Dificultad (DF) establecida para la prueba.

**2d10 + Atributo + Habilidad + modificadores >= DF**

Si el total alcanza o supera la Dificultad, la acción tiene éxito. Si queda por debajo, falla.

### Ejemplo práctico

Una aventurera necesita encontrar un paso seguro bajo presión. El Director de Juego establece una Dificultad de 14. La jugadora obtiene 6 y 5 en los dados, suma un Atributo de 2 y una Habilidad de +2, sin otros modificadores: 6 + 5 + 2 + 2 = 15. Como 15 supera 14, tiene éxito.

No todas las acciones requieren una prueba. Un personaje competente puede realizar una tarea rutinaria sin tirar cuando dispone del tiempo, las herramientas y las condiciones adecuadas.

Tampoco se tira para convertir en posible algo que la situación establece como imposible.

### Dificultades

| DF | Referencia |
|---:|---|
| 8 | Muy favorable bajo presión |
| 10 | Sencilla |
| 12 | Moderada |
| 14 | Demandante |
| 16 | Difícil |
| 18 | Muy difícil |
| 20 | Extraordinaria |
| 22 | Heroica |
| 24+ | Sobrenatural |

### Ventaja y Desventaja

A veces, las circunstancias favorecen o dificultan una acción de forma especial. Cuando una regla o situación concede Ventaja o Desventaja, se tiran tres dados de diez caras (3d10) en lugar de dos.

- **Ventaja:** conservá los dos resultados más altos.
- **Desventaja:** conservá los dos resultados más bajos.

Por ejemplo, si obtenés 8, 3 y 6, con Ventaja sumás 8 + 6 = 14; con Desventaja, 3 + 6 = 9. Después añadís los valores y modificadores correspondientes a la prueba.

Varias fuentes de Ventaja se consideran una sola Ventaja. Lo mismo ocurre con Desventaja. Si están presentes ambas, se cancelan y la prueba se realiza normalmente con 2d10, sin importar cuántas fuentes haya de cada una.

### Hazañas y Pifias

Una **Hazaña** ocurre cuando los dos dados conservados muestran 10 y 10 naturales. Una **Pifia** ocurre cuando muestran 1 y 1 naturales.

Sólo cuenta lo que muestran los dados conservados, sin añadir Atributos, Habilidades ni modificadores para reconocer una Hazaña o Pifia.

Primero determiná el éxito o el fallo de acuerdo con el criterio de resolución de la prueba. En una prueba contra una Dificultad, compará el total con la DF. Después interpretá el resultado extraordinario.

**Regla universal:** una Hazaña nunca convierte un fallo en éxito, y una Pifia nunca convierte un éxito en fallo.

Esta regla se aplica a todo el sistema. Sus consecuencias deben ser coherentes con la acción intentada y la situación.

Por ejemplo, un personaje puede fallar al intentar abrir un mecanismo complejo y, gracias a una Hazaña, descubrir una pista útil sin llegar a abrirlo.

También puede superar una prueba con una Pifia: alcanza su objetivo, pero puede sufrir una complicación apropiada.

### Margen y grados de resultado

Cuando una regla requiere medir el grado de éxito, restá la Dificultad al total de una prueba exitosa:

**Margen de éxito = total de la prueba - DF**

| Margen | Grado de éxito |
|---:|---|
| 0-4 | Ajustado |
| 5-9 | Claro |
| 10+ | Dominante |

Si obtenés un total de 21 contra DF 14, el margen es 7: éxito Claro.

No es necesario calcularlo en todas las pruebas.

### Ayuda

Los personajes pueden colaborar cuando sus acciones aportan algo significativo a la tarea, disponen de la competencia o el método apropiado y realmente pueden intervenir.

La Ayuda normalmente concede **Ventaja** a quien realiza la prueba.

Por ejemplo, un personaje puede iluminar el interior de un mecanismo y señalar un componente mientras otro lo examina. Si esa colaboración ayuda de forma significativa, puede conceder Ventaja.

Varias personas ayudando no añaden dados adicionales.

### Repetición

Una prueba idéntica no se repite hasta que cambie algo significativo. Si fallás, no podés volver a tirar simplemente para buscar un resultado favorable.

Para realizar una nueva prueba debe existir un cambio significativo:

- Más tiempo.
- Otras herramientas.
- Información nueva.
- Ayuda pertinente.
- Otra posición.
- Otro método.
- La aceptación de un riesgo o coste diferente.

Por ejemplo, si no conseguís abrir una cerradura, repetir exactamente el mismo intento no justifica otra prueba. Conseguir una herramienta apropiada o descubrir información sobre el mecanismo sí podría cambiar la situación.

### Pruebas enfrentadas

Cuando dos participantes compiten directamente entre sí y no existe una defensa pasiva adecuada, ambos realizan la prueba pertinente. Gana quien obtenga el total mayor.

Si ambos obtienen el mismo total, compará únicamente la suma del **Atributo y la Habilidad** utilizados en cada prueba.

No se tienen en cuenta los dados ni los modificadores circunstanciales u otros modificadores de la prueba en este desempate.

Si el empate persiste, se mantiene la situación anterior o prevalece el defensor, según corresponda.

#### Ejemplo práctico

| | Personaje A | Personaje B |
|---|---:|---:|
| Resultado total | 17 | 17 |
| Atributo | 2 | 2 |
| Habilidad | 3 | 2 |
| Bono de desempate | 5 | 4 |

Aunque ambos participantes obtuvieron un resultado total de 17, gana el primero por su bono de 5 frente a 4.

### Flujo de resolución

Cuando una acción requiere una resolución completa, se sigue este procedimiento:

1. Declará qué intenta hacer el personaje.
2. Pagá los costes obligatorios.
3. Comprobá los requisitos.
4. Resolvé las Reacciones válidas.
5. Realizá la prueba, si corresponde.
6. Determiná éxito o fallo y si hay Hazaña o Pifia.
7. Aplicá los efectos.
8. Aplicá las consecuencias.

Los costes ya pagados no se recuperan por fallar, salvo que una regla indique expresamente lo contrario.

### Ejemplo de juego: una resolución de exploración

Iria, la exploradora que conoceremos en el capítulo de creación de personajes, atraviesa con su grupo una zona boscosa inundada.

Acompañaremos sus decisiones para comprender cuándo se realiza una prueba, cómo intervienen la Ayuda, la Ventaja y las Especializaciones, qué representa el margen y cuándo puede repetirse un intento.

#### Primera escena: encontrar el camino

Iria consulta su mapa para confirmar una ruta conocida. Tiene tiempo suficiente y no hay incertidumbre significativa.

**Jugadora de Iria:** Consulto el mapa y compruebo que seguimos el camino correcto.

**Director de Juego:** Reconocés la ruta. No hace falta tirar: tenés la información y el tiempo necesarios.

Más adelante, una crecida ha cubierto el paso habitual. Todavía es posible cruzar, pero encontrar una ruta segura bajo presión exige una prueba. Si el grupo no la encuentra, perderá tiempo buscando otro paso.

**Director de Juego:** El agua ha cubierto el sendero. La Dificultad para encontrar una ruta segura es 14 (Demandante). ¿Qué hacés?

**Jugadora de Iria:** Observo la corriente, la profundidad, la vegetación arrastrada y los posibles puntos de apoyo.

Iria utiliza Percepción (PER 2) y Supervivencia Entrenada (+2). Su Especialización Bosque representa experiencia concreta en ese entorno, pero no añade por sí sola un bono numérico a la prueba.

Otro viajero con competencia apropiada examina desde un punto seguro la estabilidad de los apoyos y aporta información útil. Su Ayuda concede Ventaja a Iria.

Iria tira tres dados de diez caras y obtiene 9, 8 y 3. Conserva los dos más altos:

**9 + 8 + PER 2 + Supervivencia 2 = 21.**

El total supera DF 14 por un margen de 7: éxito Claro.

**Director de Juego:** Encontrás una línea segura entre los apoyos firmes. El grupo puede cruzar por ella y ahorrar tiempo gracias a tu precisión.

El grado de éxito no concede información ajena a la acción ni elimina peligros que no se hayan resuelto. En este caso, el paso encontrado permite cruzar sin otra incertidumbre significativa.

#### Segunda escena: el misterio de las ruinas

Al otro lado, Iria descubre una marca arcana dañada sobre una ruina.

**Jugadora de Iria:** Intento reconocer la marca. ¿Puedo saber qué significa?

**Director de Juego:** Es difícil distinguir los trazos. Realizá una prueba de Intelecto y Arcana contra DF 16 (Difícil).

Iria utiliza Intelecto (INT 2) y Arcana Aprendiz (+1). Los dados suman 12.

**12 + INT 2 + Arcana 1 = 15.**

El total no alcanza DF 16: fallo.

**Director de Juego:** No conseguís identificarla con la información disponible.

Iria no puede repetir inmediatamente la misma pregunta utilizando Arcana, Investigación u otra Habilidad sólo para buscar un resultado mejor.

Más tarde, el grupo encuentra una inscripción relacionada. Esa nueva información cambia la situación; si la marca sigue siendo relevante, una nueva prueba puede estar justificada.

### Ejemplo breve: prueba enfrentada social

Un informante intenta sostener una coartada mientras una investigadora observa su conducta. No existe una Defensa pasiva adecuada y ambos compiten directamente, por lo que se realiza una prueba enfrentada.

| | Informante | Investigadora |
|---|---:|---:|
| Atributo | Presencia (PRE) 2 | Percepción (PER) 2 |
| Habilidad | Engaño Entrenado (+2) | Empatía Entrenada (+2) |
| Suma de los dados | 13 | 13 |
| Resultado total | 17 | 17 |
| Atributo + Habilidad | 4 | 4 |

Como ambos obtienen el mismo total, se compara exclusivamente la suma de Atributo y Habilidad, sin dados ni otros modificadores.

En este caso, ambos tienen +4, por lo que el empate persiste y se mantiene la situación anterior: la investigadora no obtiene de esa lectura conductual una razón suficiente para desmontar la coartada.

Esto no la obliga a creer al informante ni convierte Empatía en un detector de mentiras. Sólo determina qué consigue en esa confrontación concreta con la información disponible.

