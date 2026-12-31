# Requerimientos Funcionales — Cognion

> Versión: RF_v1  
> Fecha: 2026-06-24  
> Estado: borrador verificado
> Revisión 2026-07-16: el BC "Sesiones" se renombró a "Actividad Evaluativa" (`ADR-015`) —
> este documento no se reescribe, "sesión/sesiones" en el texto original se lee con ese
> significado.
> Revisión 2026-07-17: se agrega RF-19 (cambio de contraseña por el propio usuario),
> descubierto durante el event storming del BC Identidad (Incremento 1). RF-19 extiende el
> alcance original de dos RF ya existentes, que no se reescriben: RF-01 y la alta directa de
> usuario ganan una regla de longitud mínima de contraseña (8 caracteres) que antes no existía
> en ningún lado; RF-03 gana un mecanismo de bloqueo *automático* por intentos fallidos
> (antes solo contemplaba bloqueos como acción del administrador). Sesión de elicitación en
> `docs/design/domain/BC-identidad-modelo.md` §9.
> Revisión 2026-09-30: RF-18 (KPIs históricos) queda diferido sin incremento asignado —
> decisión de Víctor al planificar el Incremento 7: su Iteración 1 original (RF-18) se
> reemplaza por una iteración de UAT manual completa de cierre de alcance v1 (ver
> `docs/plans/PLAN_v1.md`, revisión correspondiente, y `docs/plans/inc7/inc7-candidatas.md`).
> No reescribe historia — el Incremento 7 no se ejecutó todavía. RF-18 sigue en alcance
> ("En alcance" más abajo no se modifica) — solo se retira del Incremento 7, queda
> "Planificado" sin incremento en `docs/traceability/matrix.md` hasta que se le asigne uno.
> Revisión 2026-09-16: se agregan RF-24 (recuperación de contraseña por autoservicio) y RF-25
> (autoregistro de Docente/Estudiante), numerados en el cierre documental del Incremento 5-ADJ
> (`US-ADJ-52`) — elicitados y modelados durante ese incremento
> (`docs/design/domain/BC-identidad-modelo.md` §13). RF-24 amplía la regla de longitud mínima
> de contraseña de RF-19 (sube de 8 a 12 caracteres + mezcla de tipos) a los 7 comandos que
> fijan contraseña en el sistema, RF-19 no se reescribe.
> Revisión 2026-12-31: se agregan RF-27 a RF-34 (evaluación de trabajos prácticos por grupos), aprobados por Víctor para
> el Incremento 14. Origen en `docs/requirements/inc14-trabajos-practicos-descubrimiento.md`; atributos de calidad en
> `docs/rf/inc14-trabajos-practicos-atributos-calidad.md`. Ajustados el mismo día con lo resuelto en el event storming
> (`docs/design/domain/BC-trabajos-practicos-modelo.md` §6).

## Descripción del sistema

Plataforma web de evaluación universitaria basada en cuestionarios que permite al docente gestionar un banco de preguntas, ejecutar sesiones de evaluación en dos modalidades distintas, y hacer seguimiento histórico del desempeño individual y grupal de los estudiantes.

## Actores

| Actor | Rol en el sistema |
|-------|-------------------|
| Administrador | Gestiona problemas de cuentas de usuarios |
| Docente | Arma y mantiene el banco de preguntas, crea y conduce sesiones, accede a analytics y KPIs |
| Estudiante | Crea su cuenta y se anota en sus materias, participa en sesiones, consulta su propio desempeño |

## Requerimientos por área de dominio

### Gestión de cuentas y acceso

**RF-01 — Registro de estudiante por invitación**  
El docente genera un link de invitación por comisión. El estudiante se registra usando ese link y queda automáticamente asignado a la comisión correspondiente, sin requerir aprobación del docente.  
- **Criterios de aceptación:** Al completar el registro con un link válido, el estudiante aparece asignado a la comisión en el sistema.  
- **Casos límite:** Comportamiento ante link vencido o inválido — a definir.

> **Retirado 2026-12-20 (RF-01, `US-13.3.4`, `ADR-043`, Incremento 13):** el link de invitación, individual o grupal, **se
> retiró**. El estudiante crea su cuenta por el autoregistro (RF-25) y se anota solo en las comisiones que cursa desde
> «Mis materias» (RF-26). Los links ya emitidos dejan de servir y quien abre uno ve un aviso con «Crear cuenta» e
> «Ingresar». El texto de arriba se conserva como historia.

**RF-02 — Roles de usuario**  
El sistema distingue tres roles: administrador, docente y estudiante. Cada rol accede únicamente a las funcionalidades que le corresponden.  
- **Criterios de aceptación:** Un estudiante no puede acceder a la gestión del banco de preguntas ni a los analytics globales. Un docente no puede acceder a las herramientas de administración de cuentas.

**RF-03 — Gestión de cuentas por administrador**  
El administrador puede intervenir en cuentas de usuarios para resolver problemas (bloqueos, recuperación, etc.).  
- **Criterios de aceptación:** El administrador puede ver, modificar el estado y gestionar las cuentas sin necesidad de intervención del docente.

**RF-19 — Cambio de contraseña por el propio usuario**  
Cualquier usuario autenticado (administrador, docente o estudiante) puede cambiar su propia contraseña, ingresando la contraseña actual y la nueva.  
- **Criterios de aceptación:** El cambio requiere que la contraseña actual ingresada sea correcta. La contraseña nueva tiene un mínimo de 8 caracteres, sin otro requisito de complejidad por ahora — esta misma regla de longitud mínima aplica también a toda contraseña que se fija por primera vez (RF-01, alta directa de usuario por el administrador). Cambiar la contraseña no invalida la sesión (JWT) activa, que sigue vigente hasta su expiración natural.  
- **Casos límite:** Si la contraseña actual ingresada es incorrecta 3 veces consecutivas, la cuenta queda bloqueada — el contador se resetea a cero en cada acierto. El mismo mecanismo de bloqueo por 3 intentos fallidos consecutivos aplica al login (autenticación con contraseña incorrecta), con un contador independiente del de cambio de contraseña. Una cuenta bloqueada solo la desbloquea el administrador (RF-03), y desbloquear es la misma operación que resetear la contraseña — no existe un paso de "desbloquear" separado de fijar una contraseña nueva.

### Banco de preguntas

**RF-04 — Carga de preguntas**  
El docente puede cargar preguntas al banco. Cada pregunta tiene: texto de la pregunta, opciones de respuesta, respuesta correcta, y metadatos de clasificación.  
- **Criterios de aceptación:** Una pregunta guardada aparece disponible para ser usada en sesiones de la materia correspondiente.

**RF-05 — Tipos de pregunta**  
El sistema soporta dos tipos de pregunta: opción múltiple (una única respuesta correcta) y verdadero/falso. El diseño debe permitir incorporar nuevos tipos en el futuro.  
- **Criterios de aceptación:** Ambos tipos se pueden crear, editar y usar en cualquier modalidad de sesión.

**RF-06 — Metadatos de pregunta**  
Cada pregunta se clasifica con los siguientes atributos: materia, unidad temática, tema, nivel de dificultad (Alto / Medio / Bajo), nivel de importancia conceptual (Alto / Medio / Bajo).  
- **Criterios de aceptación:** Es posible filtrar el banco por cualquier combinación de estos atributos.

**RF-07 — Migración desde PDFs existentes**  
El sistema debe permitir importar las preguntas existentes del docente, actualmente en formato PDF.  
- **Criterios de aceptación:** Las preguntas importadas quedan disponibles en el banco con todos sus metadatos correctamente asignados.  
- **Casos límite:** Mecanismo de importación a definir (parseo automático vs. asistido).

### Sesiones — Modo en vivo (Kahoot!-style)

**RF-08 — Creación de sesión en vivo**  
El docente crea una sesión en vivo seleccionando materia, unidad temática o tema, y la cantidad de preguntas. Todos los estudiantes reciben el mismo set de preguntas.  
- **Criterios de aceptación:** El docente puede iniciar la sesión y los estudiantes de la comisión pueden unirse seleccionándola desde su portal.

**RF-09 — Dinámica en tiempo real**  
Durante la sesión en vivo, las preguntas se presentan de forma sincronizada para todos los participantes. Al cerrar cada pregunta, se muestra la respuesta correcta y se actualiza el ranking en tiempo real.  
- **Criterios de aceptación:** Todos los estudiantes conectados ven la misma pregunta al mismo tiempo. El ranking se actualiza tras cada pregunta.

**RF-10 — Puntaje en sesión en vivo**  
El puntaje de cada respuesta se calcula en función del tiempo de respuesta, la corrección de la respuesta, el nivel de dificultad y el nivel de importancia conceptual de la pregunta.  
- **Criterios de aceptación:** El algoritmo exacto está pendiente de definición (ver Ítems que requieren decisión).  
- **Casos límite:** Una respuesta incorrecta puede dar puntaje negativo, neutro o cero — a definir en el algoritmo.

### Sesiones — Modo período abierto

**RF-11 — Creación de sesión de período abierto**  
El docente crea una sesión definiendo: materia, período de disponibilidad (fecha/hora de apertura y cierre), cantidad de preguntas, y cantidad de intentos permitidos (por defecto: 1).  
- **Criterios de aceptación:** La sesión solo es accesible para los estudiantes dentro del período definido.

**RF-11b — Modificación del período de disponibilidad**  
El docente puede modificar la fecha/hora de cierre de una sesión de período abierto ya creada, incluso mientras está activa. Esto permite extender el plazo en caso de contingencias (caída del sistema, problemas técnicos, etc.).  
- **Criterios de aceptación:** El cambio de fecha/hora de cierre tiene efecto inmediato. Los estudiantes que ya iniciaron la sesión pueden seguir respondiendo hasta el nuevo límite.  
- **Casos límite:** No se puede acortar el período si hay estudiantes con sesiones activas en ese momento.

**RF-12 — Set aleatorio por estudiante**  
Al ingresar a la sesión, el sistema genera un set aleatorio de preguntas del banco, filtrado por materia, de la cantidad definida por el docente. Cada estudiante recibe un set diferente.  
- **Criterios de aceptación:** Dos estudiantes que inician la misma sesión reciben preguntas distintas (salvo colisión aleatoria aceptable).

**RF-13 — Revisión al finalizar**  
Al terminar la sesión, el estudiante ve el detalle de cada pregunta: su respuesta, si fue correcta o incorrecta, y la respuesta correcta en caso de error.  
- **Criterios de aceptación:** El detalle completo es visible inmediatamente al finalizar, no antes.

### Notificaciones

**RF-14 — Notificación de apertura y cierre de sesión**  
El sistema envía notificaciones por email al estudiante cuando se abre y cuando se cierra una sesión de período abierto que le corresponde.  
- **Criterios de aceptación:** El email se envía automáticamente al momento de apertura y cierre. El estudiante recibe la notificación en el correo registrado.  
- **Casos límite:** El canal de notificación debe ser extensible a otros medios en el futuro.

### Portal del estudiante

**RF-15 — Vista de desempeño individual**  
El estudiante accede a un portal donde puede consultar su historial de participación en sesiones. Para sesiones de período abierto, ve cantidad de respuestas correctas e incorrectas con el detalle por pregunta. Para sesiones en vivo, ve su puntaje y posición en el ranking.  
- **Criterios de aceptación:** El historial refleja todas las sesiones en las que participó el estudiante.

### Analytics del docente

**RF-16 — Seguimiento por alumno**  
El docente puede ver el desempeño individual de cada estudiante: respuestas correctas e incorrectas por sesión y acumuladas a lo largo de la cursada.  
- **Criterios de aceptación:** El docente puede seleccionar un estudiante y ver su historial completo.

**RF-17 — Seguimiento por curso y tema**  
El docente puede ver el desempeño agregado por comisión e identificar qué temas concentran más errores.  
- **Criterios de aceptación:** El sistema muestra qué temas/unidades tienen mayor tasa de error a nivel grupal.

**RF-18 — KPIs históricos**  
El sistema mantiene un historial de KPIs por sesión y por cursada que el docente puede consultar a lo largo del tiempo.  
- **Criterios de aceptación:** Los datos de sesiones anteriores son accesibles y comparables. Los KPIs específicos a mostrar serán definidos por el docente (ver Diferidos).

> **Agregado 2026-09-09** (sesión de estabilización post-`BL-007`, prueba manual E2E del portal
> Estudiante) — RF-20 a RF-23 abajo. Concretan, para el caso de "período abierto", parte de lo
> que `RF-18` dejaba diferido como "definición detallada de KPIs a mostrar" — no lo reemplazan,
> lo especifican.

**RF-20 — Desempeño por comisión, con drill-down a la revisión de un estudiante**  
El docente elige una materia y una comisión (una por vez) y ve una tabla con todos los estudiantes de esa comisión: su % de aciertos acumulado y la cantidad de actividades abiertas que todavía no respondió. Desde esa tabla entra al detalle de un estudiante (desempeño por actividad, ya cubierto por `RF-16`) y, desde ahí, a la revisión completa de una evaluación puntual — la misma vista pregunta por pregunta que hoy ve el propio estudiante al finalizar (`RF-15`), pero consultada por el docente.  
- **Criterios de aceptación:** La tabla es ordenable por cualquier columna. Un estudiante sin evaluaciones finalizadas muestra "Sin datos" en el % de aciertos, nunca 0%. "Actividades pendientes" cuenta solo las actividades abiertas en este momento que el estudiante no respondió — no incluye actividades programadas a futuro. La revisión de una evaluación puntual expone lo mismo que ve el propio estudiante (enunciado, respuesta dada, respuesta correcta, acierto/error por pregunta), pero para un estudiante de una comisión del docente que consulta.  
- **Casos límite:** Una comisión sin ningún estudiante con evaluaciones finalizadas — la tabla se muestra igual, todos con "Sin datos".

**RF-21 — Evolución temporal del desempeño**  
El docente ve un gráfico de línea con el % de aciertos a lo largo de las actividades rendidas, tanto para un estudiante individual (desde el drill-down de `RF-20`) como para el promedio de toda la comisión.  
- **Criterios de aceptación:** El eje X respeta el orden cronológico de las actividades efectivamente rendidas — las no respondidas se saltean, sin dejar un punto en cero ni un hueco marcado.  
- **Casos límite:** Un estudiante con una sola evaluación finalizada muestra un único punto, no una línea.

**RF-22 — Ranking de preguntas más falladas**  
El docente ve una lista completa y ordenable de las preguntas que aparecieron en al menos una actividad, con su tasa de error (fallos sobre cantidad de veces que la pregunta fue presentada a un estudiante) — no un conteo bruto de fallos. Filtrable por comisión o agregado de todas las comisiones de la materia, mismo criterio que `RF-17`.  
- **Criterios de aceptación:** Solo se listan preguntas que efectivamente aparecieron en alguna actividad, no todo el banco. Usa la misma escala de color por severidad que `RF-17` (≥50% rojo, 20-49% ámbar, <20% verde).  
- **Casos límite:** Una pregunta que apareció en una actividad pero todavía nadie respondió — sin tasa calculable, queda fuera del ranking hasta tener al menos una respuesta registrada.

**RF-23 — Completitud y participación por actividad**  
Para una actividad abierta puntual, el docente ve una tabla con todos los estudiantes de la comisión y su estado respecto de esa actividad: sin iniciar, en curso, suspendida o finalizada.  
- **Criterios de aceptación:** Los cuatro estados se distinguen entre sí — "en curso" y "suspendida" no se agrupan.  
- **Casos límite:** Ninguno explorado todavía — a definir al especificar la US si aparece alguno.

> **Agregado 2026-09-16** (revisión documental de cierre del Incremento 5-ADJ, `US-ADJ-52`) —
> RF-24 y RF-25 abajo. Elicitados junto con RF-20 a RF-23 en `docs/plans/inc5-adj/
> inc5-adj-candidatas.md`, numerados formalmente recién ahora que el alcance quedó cerrado e
> implementado.

**RF-24 — Recuperación de contraseña por autoservicio**  
Cualquier usuario que no recuerde su contraseña puede solicitar restablecerla ingresando su email, sin depender del administrador. El sistema envía un link con token de un solo uso al email registrado; al confirmarlo con una contraseña nueva, la cuenta queda accesible de inmediato.  
- **Criterios de aceptación:** El token expira a la hora de generado. La respuesta a la solicitud es indistinguible exista o no una cuenta con ese email (no debe ser posible enumerar cuentas). Solicitar un token nuevo invalida cualquier token anterior sin usar de la misma cuenta. La contraseña nueva cumple la misma regla de complejidad que RF-19 (ver nota de complejidad abajo).  
- **Casos límite:** Token vencido, inválido, o ya usado — el sistema rechaza la confirmación con un mensaje explicando el motivo, sin recuperación automática (mismo criterio de `ADR-012` para la invitación, aplicado acá a un concepto distinto — ver `ADR-012` nota de alcance).

**RF-25 — Autoregistro de Docente y Estudiante**  
Cualquier persona puede crear su propia cuenta como Docente o Estudiante sin invitación previa ni aprobación del administrador, eligiendo su perfil. Un Estudiante que se autoregistra debe elegir su Materia y Comisión de una lista pública. Una cuenta autoregistrada queda activa de inmediato.  
- **Criterios de aceptación:** El autoregistro convive con el alta directa por el administrador (RF-03) — son dos vías de alta independientes (el registro por invitación, RF-01, se retiró en `US-13.3.4`). El autoregistro no admite el perfil Administrador. La contraseña elegida cumple la misma regla de complejidad que RF-19/RF-24.  
- **Casos límite:** Email ya registrado — el sistema rechaza el autoregistro con un mensaje explicando el motivo. Comisión inexistente en el autoregistro de Estudiante — mismo rechazo.

> **Revisión 2026-12-17 (RF-25, `US-13.2.1`, Incremento 13):** el Estudiante **ya no elige Materia ni Comisión al
> autoregistrarse**: la cuenta nace sin inscripciones y después se anota en las comisiones que cursa («Mis materias»,
> `US-13.2.2`). Deja de regir el caso límite de comisión inexistente. El alta directa por el administrador (RF-03) crea
> la cuenta de un Estudiante también sin inscripciones.

> **Agregado 2026-12-17** (Incremento 13, `US-13.2.2`, Issue #810): surge del pedido de que un Estudiante pueda cursar
> varias materias con una sola cuenta.

**RF-26 — Inscripción del Estudiante en comisiones**  
Un Estudiante se anota por sí mismo en las comisiones que cursa, desde «Mis materias», sin invitación ni aprobación. Puede cursar varias materias a la vez, con una sola comisión por materia, y si recursa una materia puede hacerlo en otra comisión.  
- **Criterios de aceptación:** Se ofrecen solo las comisiones abiertas y habilitadas, de una materia activa y con al menos un docente asignado, con su materia, horario y docentes. Al anotarse, el Estudiante ve de inmediato las actividades de esa comisión. Una inscripción en una comisión cerrada no impide anotarse en otra comisión de la misma materia. Volver a anotarse en una comisión que dejó y sigue abierta reactiva la inscripción anterior. Solo el propio Estudiante se anota por esta vía.  
- **Casos límite:** Ya cursa la materia en otra comisión abierta, o pide anotarse en dos comisiones de la misma materia a la vez — se acepta una sola inscripción. Comisión cerrada, dada de baja, de una materia dada de baja, sin docente o inexistente — el sistema rechaza la inscripción aunque se la pida directamente a la API.

> **Ampliado 2026-12-17 (RF-26, `US-13.2.3`, Issue #811):** el Estudiante también puede **dejar una materia** que cursa y
> **pasarse a otra comisión de esa materia** en un solo paso, desde «Mis materias». Lo que ya rindió no se borra y cambiar
> de comisión no le da otro intento en una actividad que ya rindió. Las comisiones que dejó o que se cerraron aparecen en
> «Cursadas anteriores», solo de consulta. No puede dejar ni cambiar de comisión mientras tenga una evaluación sin terminar
> (en curso o suspendida) en la comisión que cursa, ni dejar una comisión cerrada. Si el cambio se rechaza, sigue anotado
> donde estaba.

> **Ampliado 2026-12-17 (RF-26, `US-13.2.4`, Issue #812):** «Mis actividades» reúne en una sola pantalla las actividades de todas
> las comisiones que cursa, agrupadas por materia, y «Mi desempeño» se elige por **materia y comisión** (las que cursa y las
> cursadas anteriores), con los resultados de cada una por separado. Una cursada anterior se consulta desde «Ver mi
> desempeño» en «Mis materias»; es solo de consulta. La nota final no se muestra al estudiante.

> **Ampliado 2026-12-19 (RF-26, `US-13.3.1`, Issue #813):** el **Docente** (en sus comisiones) y el **Administrador** pueden
> **dar de baja a un inscripto** desde el detalle de la comisión. Lo rendido no se borra, el Estudiante la ve en «Cursadas
> anteriores» como «De baja» y puede volver a anotarse. No se puede con una evaluación sin terminar ni en una comisión
> cerrada, y no se envía correo. El listado de inscriptos se muestra ordenado por nombre.

> **Ampliado 2026-12-20 (RF-26, `US-13.3.2`, Issue #814):** el **Administrador** ve en la cuenta de un Estudiante lo que cursa,
> las comisiones abiertas y sus cursadas anteriores, y puede **inscribirlo, cambiarlo de comisión o darlo de baja**, con las
> mismas reglas que al anotarse. Un cambio hecho por el Administrador deja la comisión anterior como «De baja». Una cuenta
> inactiva no se puede inscribir ni cambiar.

> **Ampliado 2026-12-20 (RF-26, `US-13.3.3`, Issue #815):** una comisión no vuelve a estar abierta si eso deja a algún
> inscripto en dos comisiones abiertas de la misma materia. **Reabrirla**, o **reactivarla** si estaba dada de baja, se
> rechaza diciendo quiénes chocan y en qué horario cursan la materia.

> **Nota de complejidad de contraseña (afecta RF-01, RF-03, RF-19, RF-24, RF-25):** desde el
> Incremento 5-ADJ (`US-ADJ-36`), toda contraseña nueva exige mínimo 12 caracteres (sube de 8)
> y al menos una mayúscula, un número y un símbolo — regla única y transversal a los 7 comandos
> que fijan contraseña en el sistema. Ninguno de los RF que mencionan "mínimo 8 caracteres" se
> reescribe; esta nota documenta la ampliación vigente, igual criterio que la nota de RF-19
> arriba.

### Evaluación de trabajos prácticos

> Un **trabajo práctico (TP)** atraviesa la cursada: tiene varias **entregas**, cada una con su **rúbrica** (lista de
> criterios), y una **entrega final** de cierre. Lo hacen grupos de estudiantes y lo evalúan uno o varios docentes.

**RF-27 — Definir el trabajo práctico, sus entregas y sus rúbricas**  
El docente define el TP de una materia: sus entregas en orden, cada una con nombre, consigna y rúbrica. El TP se aplica a una o más comisiones de la materia y se puede copiar para otra cursada.  
- **Criterios de aceptación:** La cantidad de entregas es libre. Cada rúbrica tiene uno o más criterios, propios de esa entrega. Todos los criterios pesan lo mismo dentro de la entrega y todas las entregas pesan lo mismo en el promedio.  
- **Casos límite:** Una rúbrica no se puede cambiar una vez que un docente confirmó una evaluación con ella, en cualquier comisión: es la misma para todas. Se pueden agregar entregas durante la cursada, y anular una en una sola comisión: deja de contar ahí, sin borrar lo evaluado.

**RF-28 — Armar los grupos de una comisión**  
Cualquier docente de la comisión arma los grupos con estudiantes inscriptos en ella; no hay un responsable único.  
- **Criterios de aceptación:** Un estudiante está en un solo grupo por TP. El sistema muestra quiénes quedaron sin grupo.  
- **Casos límite:** Quien cambia de grupo conserva la nota que tuvo en cada uno; por entrega le cuenta una sola, la primera que se cerró, y si le falta alguna se promedian las que tiene. Quien deja la comisión sale del grupo y conserva sus notas. Con evaluaciones hechas no se suman estudiantes nuevos.

**RF-29 — Repartir los grupos entre los docentes**  
Cualquier docente de la comisión indica qué docentes, uno o varios, evalúan a cada grupo.  
- **Criterios de aceptación:** Solo se asignan docentes de la comisión. La asignación vale para todas las entregas y se puede cambiar en una entrega puntual.

**RF-30 — Evaluar una entrega desde el celular**  
El docente elige la entrega y el grupo, durante la exposición o después, y marca cada criterio con un toque: Insuficiente, Alcanzado o Superado. Puede agregar una observación propia, opcional.  
- **Criterios de aceptación:** Ve primero los grupos que le tocan y cuáles le faltan. Lo marcado se guarda a medida que avanza. No ve lo que marcaron los demás hasta confirmar lo suyo. Puede corregir su evaluación mientras la entrega no esté cerrada para ese grupo.  
- **Casos límite:** No se puede confirmar con criterios sin marcar.

**RF-31 — Calcular y cerrar la nota de una entrega**  
Insuficiente vale 4, Alcanzado 7 y Superado 10. La nota de cada docente es el promedio de sus criterios, y la nota de la entrega es el promedio de las notas de los docentes que confirmaron. Es la misma para todo el grupo.  
- **Criterios de aceptación:** La nota se calcula con cada confirmación, con los docentes que ya confirmaron, pero no se publica sola: un docente del grupo la revisa y cierra la entrega con un paso aparte. Nivel: menos de 5,5, Insuficiente; desde 5,5, Alcanzado; desde 8,5, Superado. Los docentes de la comisión pueden ver qué puso cada docente, cuándo, y qué se corrigió, para responder reclamos.  
- **Casos límite:** Si falta algún docente, otro del grupo puede cerrar igual: el sistema avisa quién falta y no cuenta en el promedio. No se puede cerrar si no confirmó ninguno. Quien faltó a la presentación recibe la nota del grupo. Una entrega cerrada se puede reabrir y queda registrado quién lo hizo y cuándo. No hay reentregas: una entrega insuficiente queda con su nota.

**RF-32 — Evaluar la entrega final**  
Cada docente pone una nota oral de 1 a 10 a cada estudiante; si evalúan varios, se promedian. La presentación del material lleva un único valor por grupo (Insuficiente, Alcanzado o Superado), que carga uno de sus docentes.  
- **Criterios de aceptación:** Dos integrantes de un mismo grupo pueden tener notas orales distintas. El valor del material es igual para todo el grupo.  
- **Casos límite:** Si un estudiante no se presenta al oral, un docente lo marca ausente y su nota final es 4 (Insuficiente), sin importar las entregas ni el material.

**RF-33 — Calcular la nota final y ver el resumen**  
La nota final de cada estudiante es 70 % promedio de las entregas, 20 % oral y 10 % material. El docente ve el resumen de la comisión (grupos por entregas y nota final por estudiante) y lo exporta a PDF.  
- **Criterios de aceptación:** Los pesos se pueden cambiar por TP y suman 100 %. Se redondea a entero recién al final y una nota terminada en ,5 sube; el nivel se calcula antes de redondear. Ejemplo: entregas 7,50, oral 8 y material Superado dan 5,25 + 1,60 + 1,00 = 7,85, que se informa como 8, Alcanzado.  
- **Casos límite:** Mientras falte un componente, la nota final figura como pendiente. Las entregas anuladas no cuentan. Un docente del grupo la revisa y la cierra; se puede reabrir igual que una entrega. La comisión se puede cerrar con algo sin evaluar, con un aviso de lo que falta, y después todo queda solo para consultar.

**RF-34 — El estudiante ve las notas de su grupo**  
Cada estudiante ve, de su propio grupo, la nota de cada criterio de cada entrega, la nota de cada entrega y el promedio de todas. Cuando un docente la cierra, ve también su nota final con su oral y el material.  
- **Criterios de aceptación:** Una entrega aparece apenas se cierra para su grupo, sin esperar a los demás. La nota de un criterio es el promedio de los docentes, sin mostrar qué puso cada uno. No ve notas de otros grupos ni la nota oral de sus compañeros.  
- **Casos límite:** Las observaciones de los docentes no se le muestran. Una entrega reabierta figura «En revisión», sin nota, hasta que se cierra otra vez.

---

## Decisiones de alcance

### En alcance
- Dos modalidades de sesión: en vivo (Kahoot!-style) y período abierto
- Banco de preguntas con metadatos de clasificación temática y dificultad
- Tipos de pregunta: opción múltiple (una correcta) y verdadero/falso
- ~~Registro de estudiantes por invitación por comisión~~ (retirado en `US-13.3.4`, RF-01)
- Portal del estudiante con historial y desempeño propio
- Analytics del docente: por alumno, por curso, por tema
- Notificaciones por email en apertura y cierre de sesiones abiertas
- Migración inicial desde PDFs
- Cambio de contraseña self-service, con bloqueo automático de cuenta a los 3 intentos
  fallidos consecutivos (login o cambio de contraseña) — RF-19
- Tabla de desempeño por comisión con drill-down a la revisión completa de una evaluación de
  un estudiante puntual, evolución temporal del % de aciertos, ranking de preguntas más
  falladas del banco, y completitud/participación por actividad — RF-20 a RF-23
  (agregado 2026-09-09)
- Recuperación de contraseña por autoservicio, sin depender del administrador — RF-24
  (agregado 2026-09-16)
- Autoregistro de Docente y Estudiante sin invitación ni aprobación, conviviendo con el
  alta directa por administrador (RF-03) — RF-25
  (agregado 2026-09-16)
- Evaluación de trabajos prácticos por grupos, con rúbricas y varios docentes, y resumen en PDF — RF-27 a RF-34
  (agregado 2026-12-31, Incremento 14)

### Fuera de alcance
- En trabajos prácticos (RF-27 a RF-34): subir los archivos de las entregas, reentregas, variar por integrante la nota de
  las entregas, combinar la nota con los cuestionarios, otras escalas y pesos por criterio o por entrega (2026-12-31).
- Múltiples docentes — *Razón:* el sistema es de uso personal del docente por ahora; se extiende después.
- Reportes exportables — *Razón:* se evalúa en una etapa posterior.
- Comparativa de desempeño entre comisiones de una misma materia — *Razón:* descartada
  explícitamente por Víctor al elicitar RF-20 a RF-23 (2026-09-09).

### Diferidos
- Algoritmo de selección de preguntas no aleatorio — *Razón del diferimiento:* requiere definir criterios de personalización (historial, desempeño previo, etc.).
- Notificaciones por canales distintos al email — *Razón del diferimiento:* la arquitectura debe preverlo pero la implementación queda para después.
- Definición detallada de KPIs a mostrar en el dashboard del docente — *Razón del diferimiento:* el docente los irá definiendo a medida que use el sistema.
- Reporte de uso de intentos por pregunta (cuántos estudiantes necesitaron 2do/3er intento) —
  *Razón del diferimiento:* alcance sin definir todavía, "no por el momento" (2026-09-09).

---

## Ítems que requieren decisión

- **Algoritmo de puntaje en modo en vivo**: debe combinar tiempo de respuesta, corrección, dificultad e importancia conceptual. Requiere una sesión de diseño con opciones concretas y ejemplos numéricos antes de implementar.
- **Mecanismo de importación desde PDF**: definir si el parseo es automático, asistido, o manual con plantilla estructurada.
- ~~**Comportamiento ante link de invitación vencido o inválido**~~ — sin objeto desde que se retiró la invitación (`US-13.3.4`).
- **Puntaje negativo en modo en vivo**: definir si una respuesta incorrecta resta puntos, da cero, o tiene otro tratamiento.
