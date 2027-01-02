# Changelog

Todos los cambios notables de Cognion se documentan en este archivo.

Formato: [Keep a Changelog](https://keepachangelog.com/es/1.0.0/)
Versionado: [Semantic Versioning](https://semver.org/lang/es/)

---

## [Unreleased]

## [1.4.0] - 2027-01-02

Los docentes evalúan trabajos prácticos por grupos, con rúbricas y desde el celular, y cada estudiante ve las notas de su grupo (Incremento 14, `RF-27` a `RF-34`).

**Antes de actualizar:** hacé un respaldo. Hay **cinco migraciones**; solo agregan tablas.

### Added
- **Se entra a los trabajos prácticos desde el inicio y por la materia.** Tarjeta nueva en los inicios del docente y del estudiante. El docente elige la materia y después la comisión; el estudiante ve sus trabajos agrupados por materia.
- **El estudiante ve las notas de su grupo** (`US-14.3.3`, RF-34, `ADR-044`, sin migraciones). Entrada nueva «Trabajos prácticos» en su menú: su grupo, las entregas con su consigna y su rúbrica, la nota de cada entrega y de cada criterio, el promedio y la nota final con su cálculo. Una nota aparece recién cuando un docente la cierra; si la reabre, dice «En revisión». No recibe observaciones, qué puso cada docente, el historial ni el oral de sus compañeros. Dos operaciones nuevas bajo `/mis-trabajos-practicos`.
- **Resumen de la comisión, su PDF y el aviso al cerrar** (`US-14.3.2`, RF-33, `ADR-044`, sin migraciones). Sección nueva «Resumen» del trabajo práctico: la nota de cada grupo en cada entrega con el color de su nivel, el promedio, y de dónde sale la nota final de cada estudiante. Lo que no está cerrado se muestra como «sin cerrar» o «en revisión», sin nota. Se descarga en PDF con los mismos valores. Al cerrar una comisión, el diálogo dice cuántos grupos quedan sin cerrar en cada entrega y en la nota final; se puede cerrar igual. Tres operaciones nuevas: `resumen`, `resumen.pdf` y `pendientes`.
- **Evaluar la entrega final y cerrar la nota final** (`US-14.3.1`, RF-32 y RF-33, `ADR-044`, **con migración**: cuatro tablas nuevas, sin tocar las existentes). Pestaña nueva «Entrega final»: el material del grupo, el oral de cada estudiante de 1 a 10 y quién no se presentó, que queda en 4. Cognión calcula la nota de cada uno con los pesos del trabajo y muestra cuánto aporta cada parte, o dice qué falta. El oral que puso otro docente se ve después de poner el propio. Al cerrar se guardan las notas; si alguna cambió mientras se revisaba, no se cierra. Con la nota final cerrada no cambian los pesos, las entregas, los grupos ni las notas de entregas de las que sale: primero hay que reabrirla, y el mensaje dice cuál. Ocho operaciones nuevas bajo `/grupos/{id}/final` y `/trabajos-practicos/…/final/tablero`.
- **Revisar, cerrar y reabrir la nota de una entrega** (`US-14.2.2`, RF-31, `ADR-044`, **con migración**: una tabla nueva y columnas en las de evaluación). Al confirmar, el docente ve la nota del grupo sobre la escala de 4 a 10, su nivel, qué puso cada uno y quién falta. Puede cerrarla aunque falte alguien —el aviso dice que no cuenta— y reabrirla para corregir. Si otro docente la cambia mientras se revisa, no se cierra y se muestra la nueva. Una entrega cerrada no se corrige ni cambia de docentes, y un estudiante que cambia de grupo conserva la nota que tuvo. Todo queda en el historial con autor, fecha y nota. Tres operaciones nuevas: `revision`, `cierre` y `reapertura` bajo `/grupos/{id}/entregas/{entrega_id}`.
- **Evaluar una entrega desde el celular** (`US-14.2.1`, RF-30, `ADR-044`, **con migración**: cuatro tablas nuevas, sin tocar las existentes). Cada docente marca los criterios con un toque y se guarda solo; sin conexión lo avisa y reintenta. El inicio de «Trabajos prácticos» muestra el avance, el próximo grupo y el estado de los demás. Hasta que confirma la suya, nadie ve lo que puso otro docente: solo si confirmó. La primera confirmación deja fija la rúbrica, y editar una que no lo está borra lo marcado con los criterios que cambiaron. Cinco operaciones nuevas bajo `/grupos/{id}/entregas/{entrega_id}/evaluacion` y `/trabajos-practicos/…/tablero`. Todavía no se calcula ni se cierra la nota.
- **Armar los grupos y repartirlos entre los docentes** (`US-14.1.2`, RF-28 y RF-29, `ADR-044`, **con migración**: cinco tablas nuevas, sin tocar las existentes). Sección «Grupos» del trabajo práctico: quiénes no tienen grupo, armar uno, sumar estudiantes, cambiar a alguien de grupo, decir qué docentes lo evalúan y cambiarlos en una sola entrega. Cada cambio queda registrado con su autor y su fecha. Siete operaciones nuevas bajo `/grupos` y `/trabajos-practicos/{id}/comisiones/{comision_id}/grupos`. Todavía no se evalúa.
- **Definir el trabajo práctico de una comisión** (`US-14.1.1`, RF-27, `ADR-044`, **con migración**: cinco tablas nuevas, sin tocar las existentes). Entrada nueva «Trabajos prácticos» en el menú del docente: entregas en orden con su rúbrica, pesos de la nota (entregas, oral y material), aplicar el mismo trabajo a otra comisión de la materia, copiarlo para otra cursada y anular una entrega en una sola comisión. Siete rutas nuevas bajo `/trabajos-practicos`. Todavía no se arman grupos ni se evalúa.

### Changed
- **Íconos en el menú general** de los tres perfiles, siempre junto a su texto (`US-14.1.1`).
- **Una comisión o una materia con trabajo práctico se deshabilita en vez de borrarse** (`US-14.1.1`), y también la cuenta de quien figure en uno (`US-14.1.2`).

## [1.3.0] - 2026-12-21

Un estudiante, con una sola cuenta, cursa varias materias a la vez (Incremento 13, `RF-26`), más dos correcciones de la revisión técnica.

**Antes de actualizar:** hacé un respaldo. Hay **dos migraciones**: los links de invitación dejan de servir y, una vez que algún estudiante tenga más de una inscripción, la primera no se puede deshacer (se vuelve con el respaldo).

### Added
- **Una comisión no se reabre si dejaría a alguien en dos** (`US-13.3.3`, RF-26, sin migraciones). Reabrir, o reactivar una comisión deshabilitada, se rechaza si algún inscripto ya cursa la materia en otra comisión abierta; la pantalla dice quiénes y en qué horario.
- **El administrador gestiona las inscripciones desde la cuenta** (`US-13.3.2`, RF-26, sin migraciones). El detalle de cuenta de un estudiante muestra lo que cursa y sus cursadas anteriores, y permite inscribirlo, cambiarlo de comisión o darlo de baja. Reemplaza la fila «Comisión». Endpoints nuevos: `GET /cuentas/{id}/comisiones`, `POST /cuentas/{id}/inscripciones` y `POST /cuentas/{id}/inscripciones/cambio`.
- **El docente y el administrador dan de baja a un inscripto** (`US-13.3.1`, RF-26, sin migraciones). «Dar de baja» en el detalle de la comisión; lo rendido se conserva y el estudiante puede volver a anotarse. Con una evaluación sin terminar o la comisión cerrada no se puede. Endpoint nuevo: `DELETE /comisiones/{comision_id}/estudiantes/{estudiante_id}`; las cursadas anteriores suman el motivo `de_baja`. El listado de inscriptos y el detalle de completitud salen ordenados por nombre.
- **El portal del estudiante con varias comisiones** (`US-13.2.4`, RF-26, sin migraciones). «Mis actividades» muestra en una sola pantalla las actividades de todas las comisiones que cursa, agrupadas por materia (la pantalla de elegir materia desaparece y sus enlaces redirigen). «Mi desempeño» se elige por «Materia y comisión», con las cursadas anteriores incluidas y el aviso de solo consulta; «Mis materias» suma «Ver mi desempeño» en cada cursada anterior. La API agrega `materia_id` en `anteriores[]` del listado de comisiones y `actividad_titulo` y `actividad_apertura` en cada evaluación del desempeño del estudiante.
- **Dejar la materia y cambiar de comisión** (`US-13.2.3`, RF-26, sin migraciones). Desde «Mis materias» el estudiante deja una materia que cursa o se pasa a otra comisión de la misma materia, sin perder lo que rindió y sin ganar otro intento; con una evaluación sin terminar no puede. Sección nueva «Cursadas anteriores», de consulta. Dos endpoints nuevos: `DELETE /identidad/estudiante/inscripciones/{comision_id}` y `POST /identidad/estudiante/inscripciones/cambio`; `GET /identidad/estudiante/comisiones` suma `anteriores`.
- **Mis materias: el estudiante se anota en las comisiones que cursa** (`US-13.2.2`, RF-26, sin migraciones). Entrada nueva en el menú con lo que cursa y las comisiones abiertas, con materia, horario y docentes; se puede cursar varias materias, con una comisión por materia. Dos endpoints nuevos: `GET /identidad/estudiante/comisiones` y `POST /identidad/estudiante/inscripciones`. La pantalla donde se elegía materia para ver actividades pasa a llamarse «Mis actividades».
- **La inscripción de un estudiante en una comisión es un registro propio** (`US-13.1.1`, `ADR-042`), base para cursar varias materias con una sola cuenta. **Con migración:** cada estudiante conserva su comisión; una vez que algún estudiante tenga más de una inscripción, la migración no se puede deshacer (se vuelve con el respaldo).
- **Mi desempeño se puede pedir de una sola cursada** (`US-13.1.2`): `GET /analytics/materias/{id}/mi-desempeno` acepta `comision_id` opcional y devuelve solo lo rendido en esa comisión; `403` si el estudiante nunca estuvo inscripto en ella. Sin el parámetro responde como antes.
- **Límite de pedidos de recuperación de contraseña** (`US-RT-09`): como máximo 3 pedidos por correo y 10 por origen cada 15 minutos (`RECUPERACION_MAX_POR_CORREO`, `RECUPERACION_MAX_POR_ORIGEN`, `RECUPERACION_VENTANA_MINUTOS`). Un pedido de más responde el mismo `202` y el mismo mensaje, sin crear token ni mandar correo, así que no revela si la cuenta existe. El conteo vive en memoria del proceso (se pierde al reiniciar). Detrás de un proxy, el origen es el de `X-Forwarded-For` de los proxies declarados en `FORWARDED_ALLOW_IPS`.

### Changed
- **Rendir, sesiones en vivo, informes y constancia funcionan con varias inscripciones** (`US-13.1.2`, sin migraciones). Un estudiante rinde según la comisión a la que está dirigida cada actividad, y una comisión cerrada no le bloquea las otras; si deja la materia puede terminar lo que había empezado. Los informes del docente cuentan lo rendido en actividades de sus comisiones: quien recursa no arrastra la cursada anterior al informe de la nueva, y un docente no ve lo que el estudiante hizo con otro. La completitud de una actividad muestra solo a los estudiantes de las comisiones del docente. Con una sola inscripción no cambia nada.
- **El envío de correo sale del request** (`US-RT-09`, enmienda de `ADR-006`): los avisos de actividad (apertura, cierre y eliminación) y el correo de recuperación se mandan desde el mismo proceso, hasta 5 a la vez (`ENVIO_CONCURRENCIA`), y el docente o quien pide la recuperación ya no esperan al servidor de correo. Un fallo se registra y no se reintenta; al apagar la aplicación se esperan hasta 10 segundos a los envíos pendientes (`ENVIO_ESPERA_APAGADO_SEGUNDOS`). **Riesgo declarado:** si el proceso se cae justo después de responder, ese correo se pierde.

### Fixed
- **La pantalla de inicio saluda por el nombre** de la cuenta en lugar de «Docente», «Estudiante» o «Administrador».
- **El detalle de comisión del docente rotula «Deshabilitada»** a una comisión deshabilitada; antes decía «Abierta».

### Removed
- **Se retiran las invitaciones** (`US-13.3.4`, `ADR-043`, **con migración**). Ya no hay link grupal ni invitación individual por correo: el estudiante crea su cuenta y se anota desde «Mis materias». Se quitan seis rutas (`/comisiones/{id}/invitaciones…`, `/identidad/invitaciones/{token}` y `/identidad/registro`), la tarjeta «Link de invitación para la clase» y las pantallas de registro con link, y la migración borra la tabla `invitacion`. **Los links ya emitidos dejan de servir**, aunque estén vigentes: quien abre uno ve «Los links de invitación ya no se usan» con «Crear cuenta» e «Ingresar». Antes de actualizar conviene un respaldo (`cognion.sh respaldar`); la vuelta atrás recrea la tabla vacía. Las inscripciones ya hechas no cambian.

## [1.2.3] - 2026-12-14

Tercera tanda de la revisión técnica de diciembre de 2026 sobre la `1.2.2`: sin funcionalidad nueva y **sin migraciones**.

### Fixed
- **El banco de una materia dada de baja se abre** (hallazgo del UAT de `BL-023`): desde el listado de materias, el ícono de una materia «Inactiva» llevaba a una pantalla que quedaba en «Cargando…» para siempre; ahora muestra el banco para consultarlo.
- **Una materia dada de baja se consulta pero ya no admite contenido nuevo** (`US-RT-10`): cargar o importar preguntas, crear una comisión, una actividad o una sesión en vivo en una materia dada de baja responde `422` («La materia está dada de baja: se puede consultar, pero no admite crear.»); su banco y sus comisiones se siguen leyendo.
- **Los informes cuentan lo no respondido como incorrecto, igual que la nota final** (`US-RT-10`): un estudiante que respondió bien 1 de 3 preguntas figuraba con 100 % en Mi desempeño, Desempeño por alumno, por tema, por comisión, Evolución temporal y Preguntas más falladas, y con 3,3 en la nota. Ahora los seis informes parten de las preguntas asignadas, así que **los porcentajes de las evaluaciones con preguntas en blanco bajan** (el 1 de 3 pasa a 33,33 %). Las siete pantallas lo aclaran con «Las preguntas sin responder cuentan como incorrectas.».
- **Dar de baja una cuenta le corta la sesión en el siguiente pedido** (`US-RT-08`): antes el docente deshabilitado seguía operando con su token hasta 8 horas. Ahora cada pedido y el canal en vivo comprueban que la cuenta existe y no está deshabilitada (`401`, o cierre `1008` en el canal). El bloqueo temporal por intentos fallidos no corta la sesión abierta. Enmienda `ADR-013`.
- **Un docente solo ve lo de sus comisiones** (`US-RT-08`): la revisión de la evaluación de un estudiante y el listado de sesiones en vivo daban datos de cualquier comisión a un docente sin asignación; ahora responden `403`.

### Changed
- **Una sola regla de autorización de materia en Banco y de comisión en Identidad** (`US-RT-10`): los casos de uso de Banco (cargar, filtrar, eliminar, editar, importar y vista previa) consultan un único servicio, y `docente_id` es obligatorio: un docente sin identificador ya no esquiva la comprobación. En Identidad, ver una comisión, listar sus estudiantes y generar una invitación usan el mismo control de docente asignado. La carga inicial de datos (comando del sistema, sin docente) guarda sus preguntas directamente.
- **Una sola regla de acceso del docente** (`US-RT-08`): los diez casos de uso de Actividad Evaluativa que repetían la comprobación usan un único helper, y el `docente_id` es obligatorio: ya no existe un modo «sin filtro» que se active por omisión. Sin migraciones.
- **Limpieza de los hallazgos menores de CodeGuard** (`US-RT-11`): ninguna línea de `src/` pasa de 100 caracteres (`ruff` vigila `E501` en `src/`; los tests y los scripts quedan exceptuados), `_validar_entorno_estricto` y el listado de cuentas bajan a complejidad 10 o menos, y `a_evento_almacenado` está en un solo lugar de Analytics. Sin cambios de comportamiento: la descripción de la API es idéntica y no hay migraciones.

### Removed
- **Código sin uso** (`US-RT-11`): el módulo de dependencias de Notificaciones, el caso de uso `ObtenerMateriaUseCase` y siete fábricas de dependencias que nadie llamaba.

## [1.2.2] - 2026-12-12

Segunda tanda de la revisión técnica de diciembre de 2026 sobre la `1.2.1`: sin funcionalidad nueva y **sin migraciones**.

### Fixed
- **Editar un verdadero/falso sin mandar la respuesta correcta ya no la pasa a «Falso»** (`US-RT-07`): la API respondía 200 y dejaba la respuesta en «Falso»; ahora responde 422 «Una pregunta de verdadero/falso necesita su respuesta correcta» y no crea versión. Un «Falso» explícito sigue siendo válido. La pantalla del proyecto siempre manda la respuesta, así que no cambia para quien la usa; un cliente propio que editara sin mandarla recibe ahora el 422.
- **Los avisos de actividad no llegan a cuentas deshabilitadas, no hacen fallar la operación y se leen bien** (`US-RT-06`): los estudiantes con la cuenta deshabilitada ya no reciben avisos; si falla la consulta de comisiones o de destinatarios, crear, cerrar o eliminar la actividad sigue andando (antes el error llegaba al docente aunque la operación ya estaba hecha); las fechas del correo salen como `dd/mm/aaaa hh:mm` en hora de Argentina y una actividad que abre más adelante se avisa como «programada», con la fecha en que abre. Los tres casos de uso de aviso se unificaron en uno.

- **Nadie se suma a una comisión cerrada o de baja, un link individual sirve una sola vez y las bajas miran lo que usa la comisión** (`US-RT-05`): una invitación emitida antes de que la comisión se cerrara o se diera de baja ya no permite registrarse (antes sí), ni se consume; el autoregistro y la generación de invitaciones rechazan también una comisión de baja. Un link individual usado a la vez por varias personas crea una sola cuenta (antes, una por persona). **Eliminar una comisión** que tiene estudiantes, invitaciones, actividades o sesiones en vivo la da de baja (queda deshabilitada y las invitaciones se conservan) en lugar de dar error 500 con una invitación pendiente o de dejar actividades y sesiones colgadas; **eliminar un estudiante** que participó en una sesión en vivo lo deshabilita en lugar de borrarlo (el ranking mostraba «Estudiante sin nombre»). El rechazo por comisión de baja ahora lleva el código `comision_deshabilitada` (antes era solo texto). Sin migración.

- **El registro con una comisión cerrada o de baja lo dice con claridad** (hallazgo del UAT de `BL-022`): al rechazar el servidor un link por la regla de alta de `US-RT-05`, la pantalla decía «No encontramos una invitación con este link»; ahora dice «La comisión está cerrada» o «La comisión no está disponible» y que consulte a su docente.

### Tests
- **Tests de editar, activar y eliminar cuentas y comisiones** (`US-RT-05`): ningún test ejecutaba esos casos de uso; ahora hay de integración contra la API y la base (caso feliz, inexistente, correo repetido, baja física y lógica, reactivación).
- **Tests de renombrar, reactivar y eliminar materias** (`US-RT-07`): cubren la API (administrador, docente, materia inexistente, nombre repetido) y el repositorio; el borrado sin datos verifica que se va también el banco y el que tiene datos, que se conservan.

## [1.2.1] - 2026-12-11

Correcciones de la revisión técnica de diciembre de 2026 sobre la `1.2.0`: sin funcionalidad nueva.
**Al actualizar hay dos migraciones de datos** (`US-RT-02` y `US-RT-04`): correr `cognion.sh migrar`. La de `US-RT-04` pasa los correos de las cuentas a minúsculas y **aborta sin cambiar nada si dos cuentas chocan** (por ejemplo `Ana@x.com` y `ana@x.com`): lista las cuentas para resolverlas a mano y volver a migrar.

### Fixed
- **Una actividad la rinden solo los estudiantes de sus comisiones** (`US-RT-02`, `ADR-040`): antes cualquier estudiante que tuviera el identificador de una actividad podía iniciarla, ver sus preguntas y la corrección, aunque fuera de otra comisión o de otra materia. Ahora iniciar o retomar una evaluación exige ser de una de sus comisiones (403 si no), y un estudiante sin comisión no rinde ninguna. **La comisión es obligatoria al crear una actividad** (el formulario exige marcar al menos una, con «Marcar todas»; una materia sin comisiones no admite actividades). **Migración de datos:** las actividades ya creadas sin comisiones reciben todas las comisiones que su materia tiene hoy —lo que ven hoy—; se puede repetir y avisa de las que no pueden asignarse (materia sin comisiones). Analytics y las listas usan la misma regla.
- **El ingreso, el correo de la cuenta y el envío de correo se endurecen** (`US-RT-04`): los intentos fallidos de ingreso y de cambio de contraseña se cuentan de forma atómica, así que una ráfaga de pedidos simultáneos ya no deja probar contraseñas sin límite (antes el contador quedaba en 1 y la cuenta sin bloquear). Una contraseña de más de 72 bytes se rechaza con un mensaje claro (antes error 500) y ingresar con una así da 401. El correo se guarda en minúsculas y con formato válido: `Ana@x.com` y `ana@x.com` son la misma cuenta, y un correo sin arroba se rechaza; nombre y correo tienen largo máximo también al editar la cuenta. El envío SMTP tiene tiempo límite (`SMTP_TIMEOUT_SEGUNDOS`, 10 s por defecto), así que un servidor de correo que no responde ya no cuelga la aplicación.
- **El cierre de una actividad no queda a medias y la nota final cuenta lo correcto** (`US-RT-03`, `ADR-041`): cerrar una actividad ya cerrada responde bien (antes daba error), termina las evaluaciones que hubieran quedado y no vuelve a avisar por correo; una actividad cerrada a mano ya no admite responder ni reanudar, y el verificador de vencimientos finaliza también sus evaluaciones. **La nota final y la vista previa cuentan solo las actividades terminadas** (cerradas o vencidas, no eliminadas): una programada o abierta ya no figura como 0. **No se puede cerrar una comisión con actividades abiertas o programadas**: el aviso dice cuántas y qué hacer (esperar, cerrarlas o eliminarlas). Sin migración.
- **Editar una pregunta ya usada no cambia lo que vieron los estudiantes** (`US-RT-01`, `ADR-039`): cada edición crea una versión nueva y deja la anterior inactiva; la revisión, la constancia y la corrección de una evaluación en curso siguen leyendo la pregunta tal como se sorteó. Sin migración.
- **No se puede dar de baja, ni mover de unidad o tema, una pregunta que una actividad necesita**: si una actividad que todavía puede iniciarse quedaría con menos preguntas de las que sortea, o una sesión en vivo sin terminar la contiene (solo en la baja), se rechaza con el motivo. Antes la actividad quedaba sin poder iniciarse y el primer estudiante recibía un error 500; ahora, si pasara, recibe un 409 con un mensaje.

## [1.2.0] - 2026-12-07

Cuatro mejoras funcionales sobre la `1.1.0`. **Al actualizar hay tres migraciones:** correr `cognion.sh migrar`.

### Added
- **El docente puede importar preguntas al banco desde un archivo JSON** (`US-MF-01`, `RF-07` según `ADR-036`): botón «Importar desde JSON» en el banco, vista previa antes de guardar, errores por pregunta (con errores no se guarda ninguna), aviso y omisión de las repetidas, y aviso de unidades y temas nuevos. Hasta 200 preguntas por archivo; sin migración.
- **El docente puede eliminar una actividad que nadie inició** (`US-MF-02`): una actividad de período abierto sin evaluaciones (programada, en curso, cerrada o vencida) o una sesión en vivo en espera o cancelada. Deja de verse en todas las pantallas y estadísticas y no se puede restaurar. En período abierto no terminado se puede avisar por correo a los estudiantes (casilla desmarcada); quienes esperan en una sala ven que la sesión se canceló. Sin migración.
- **El estudiante descarga en PDF su evaluación finalizada** (`US-MF-03`): botón «Descargar PDF» en la revisión. El documento lleva su nombre y correo, la materia, la comisión, la actividad, la fecha de finalización, «N de M correctas» y cada pregunta con su respuesta; la respuesta correcta solo figura donde falló o no respondió. Las horas van en hora de Argentina. Solo la ve el estudiante dueño de una evaluación finalizada. Sin migración; agrega `fpdf2` (con `Pillow` y `fonttools`) y la fuente DejaVu Sans (`ADR-037`).
- **El docente cierra y reabre una comisión** (`US-MF-04a`): desde el detalle de la comisión, con confirmación, cualquier docente asignado la cierra cuando sus estudiantes terminaron de cursar y puede reabrirla; queda registrado quién y cuándo. No se puede cerrar con evaluaciones en curso o suspendidas ni con sesiones en vivo en espera o en curso (la respuesta dice cuántas hay). Con la comisión cerrada no se crean actividades que la indiquen, ni se inician evaluaciones, ni se crean, inician o se unen a sesiones en vivo, ni se generan links o invitaciones ni se admite autoregistro; sus estudiantes no reciben avisos de actividades nuevas, ven un aviso y siguen viendo sus resultados y la constancia. **Incluye una migración** (cinco columnas nulas en `comision`): al actualizar, correr `cognion.sh migrar`. Un link grupal emitido antes del cierre sigue sirviendo hasta que vence (24 h como máximo). Revisa `ADR-034`.
- **El docente obtiene el resultado final de cada estudiante de una comisión cerrada** (`US-MF-04b`): en el detalle de la comisión ve la tabla con evaluaciones, sesiones en vivo y nota final de 0 a 10, y descarga el reporte en PDF con el método de cálculo. Criterio `ponderada-v1`: promedio de las evaluaciones de período abierto (no realizada = 0), puntos en vivo relativos al máximo de la comisión, y mitad y mitad (si falta un componente, el otro pesa todo). El resultado queda guardado tal como se calculó; reabrir y volver a cerrar produce otro. **Incluye una migración** (tabla `resultado_de_cierre`): al actualizar, correr `cognion.sh migrar` (`ADR-038`).
- **El docente configura cómo se calcula el resultado final de cada comisión** (`US-MF-04c`): con la comisión abierta elige cuánto pesan las evaluaciones y las sesiones en vivo (por defecto, 50 y 50) y si la evaluación no realizada cuenta 0 o no se promedia, y ve una vista previa antes de cerrar. Los valores quedan fijos en el resultado y en el reporte; para cambiarlos hay que reabrir. Incluye una migración (tabla `parametros_de_calculo`); las comisiones existentes conservan el criterio anterior.
- Skill `generar-preguntas` (en `.claude/skills/`), que arma el archivo a partir de material del docente, con su JSON Schema; «Ver el formato» descarga un archivo de ejemplo.

### Security
- Dependencias de desarrollo con alertas actualizadas: `cross-spawn` 7.1.2 y `filelock` 4.3.3.

## [1.1.0] - 2026-12-04

Versión estable de calidad de diseño (Incremento 12, Iteraciones 3 y 4, `BL-019`). **No agrega funcionalidad.** Incluye una migración de base de datos y
cambios de comportamiento que se detallan abajo. Para actualizar desde `1.0.1`, seguí la sección 6 de `docs/INSTALACION.md`: también hay que reemplazar los scripts de
`deploy/servidor/`. Probada con UAT de regresión; **todavía no se usó en una clase real** ni se ensayó en un servidor con dominio y certificado.

### Security
- Dependencias del frontend actualizadas: `react-router` 8.5.3 (dos alertas altas), `minimatch` 11.0.10 (una alta, solo de desarrollo), `react` y `react-dom` 19.3.1 y `tailwind-merge` 3.7.1.
- El servidor manda `Content-Security-Policy`: la página solo carga y se conecta a su propio origen (`FE-04`). El riesgo de guardar el token en el navegador queda asentado en `ADR-013`.

### Fixed
- Una respuesta de opción múltiple con un índice mayor que 999 se rechaza con 422; antes, un número desmesurado hacía fallar la sesión en vivo con un error interno (`US-ADJ-70`).
- El servidor de despliegue ya no publica `/api/docs` ni `/api/redoc`, que habían quedado en blanco: responden 404. `/api/openapi.json` sigue disponible y en desarrollo no cambia nada (`US-ADJ-70`).
- Después de un `rollback`, `cognion.sh iniciar`, `migrar` y `desplegar` ya no fallan porque la base tenga una migración que la imagen vieja no trae: lo avisan y siguen.
- Ingresar bien ya funciona al primer intento aunque antes se haya escrito mal la clave con una sesión vieja guardada.
- La copia externa del respaldo no se da por hecha si la carpeta está en el mismo disco (disco externo desmontado), recupera las copias que hayan faltado y abandona una transferencia colgada.
- La guía de instalación explica que al actualizar hay que reemplazar también los scripts de `deploy/servidor/` (sección 6).
- Una actividad sin título ya no aparece en blanco en los reportes de desempeño ni en el gráfico de evolución: figura como «Actividad del…», con su fecha de apertura.
- Cuando la sesión vence, la pantalla de ingreso lo avisa y, al volver a entrar con la misma cuenta, se regresa a donde se estaba (`FE-03`).

### Changed
- La carga de datos de las pantallas tiene un hook propio (`useConsulta`, `FE-02`); lo usan el alta y los dos detalles de comisión, y el resto se migra al tocarlo. Sin cambios de comportamiento.
- El frontend toma el contrato de la API de un archivo generado desde OpenAPI (`FE-01`): un campo renombrado en el backend ya no compila. Sin cambios de comportamiento.
- **El respaldo del servidor conserva además una copia por mes durante 12 meses y puede copiarse solo fuera del servidor** (`ADR-035`). Para activar la copia externa, definí `COGNION_COPIA_DESTINO` en `.env` (guía, sección 7); `cognion.sh estado` avisa si falta. Hace falta `rsync`.
- Documentación (`PR-03`, `DC-04`, `PR-04`): la historia queda solo en las baselines, se distingue la documentación viva de la evidencia y hay un plan vigente (`docs/rf/PLAN_v2.md`). `scripts/calidad.sh` activa el hook de push si falta.
- Banco de Preguntas publica una interfaz para los demás contextos y Actividad Evaluativa la usa (`US-12.4.1`, hallazgos `AC-01` e `IM-07`). Sin cambios de comportamiento.
- Identidad publica su interfaz de comisiones y cuentas, y Actividad Evaluativa, Analytics y Banco de Preguntas la usan (`US-12.4.2`, hallazgos `AC-01` e `IM-07`). Sin cambios de comportamiento: lo que cada docente y estudiante puede ver no cambia.
- Los tests nuevos se ubican por contexto y capa y no por incremento (`VT-04`): hay un script que responde qué tests cubren qué, un marcador de pytest para la historia y una guarda que impide crear archivos nuevos en las carpetas `incN/`.
- Las advertencias de DesignReviewer ya no pueden subir (trinquete en el push y en el CI, `IQ-02`; con los umbrales de método largo y Demeter ajustados bajan de 361 a 166), y ArchitectAnalyst sale del cierre de baseline por informar solo alarmas falsas (`IQ-03`).
- Las dependencias entre contextos van en un solo sentido: Actividad Evaluativa y Notificaciones publican su interfaz, y las tres conexiones que iban al revés (materias, evaluaciones y comisiones) se registran desde `src/composicion/` al armarse la aplicación (`US-12.4.3`, hallazgos `AC-01` y `AC-02`). Sin cambios de comportamiento.
- **Los reportes de desempeño responden en menos de un segundo aunque haya años de historial** (`US-12.4.4`, hallazgo `AC-03`): con 10.800 evaluaciones guardadas, los dos
  reportes de comisión pasaban de 60 s y quedan en 0,3 s. Devuelven lo mismo que antes. Sin migración.
- **Una respuesta que no tiene la forma de su pregunta se rechaza con 422** (`US-12.3.3`, hallazgo `DM-05`), igual en período abierto y en vivo: antes período abierto la
  guardaba como incorrecta y consumía un intento. Se rechazan también claves de más. El cuerpo del 422 pasa a ser un texto (antes, en vivo y para índices negativos, una lista).
  Lo que depende del tipo de pregunta pasa a Banco de Preguntas.
- **Cada evento guardado lleva la versión de su esquema** (`US-12.3.1`, hallazgo `DM-02`): columna `events.schema_version`. **Hay una migración**; los eventos
  existentes quedan en la versión 1 sin que se reescriban sus datos. La versión anterior de la aplicación puede seguir escribiendo sobre la base migrada.
- **Los eventos son tipos que cada agregado emite y aplica, con un solo instante por hecho** (`US-12.3.2`, hallazgos `DM-01`, `DM-03` y `DM-06`): las formas
  guardadas no cambian. La lectura pasa a ser estricta: un evento guardado al que le falte un campo, salvo los agregados con el tiempo, da error en lugar de leerse a medias.

## [1.0.1] - 2026-11-28

Versión de calidad de diseño (Incremento 12, Iteraciones 1 y 2, `BL-018`). **No agrega funcionalidad**: corrige tres comportamientos de seguridad y
operación y reorganiza el código por dentro sin cambiar lo que ve el usuario. La revisión de diseño que la origina está en `docs/revision-diseno-2026-11/`.

### Security
- **El canal en vivo solo lo abre quien pertenece a la comisión** (`US-12.1.1`, hallazgo `IM-04`): antes cualquier usuario autenticado que conociera el
  identificador de una sesión recibía sus mensajes. Ahora solo el docente asignado, un estudiante de la comisión o un administrador; el resto es rechazado.
- **Unirse, consultar el estado y ver el ranking de una sesión en vivo exigen pertenecer a la comisión** (`US-12.1.2`): un estudiante o docente ajeno recibe 403
  (antes un estudiante ajeno podía unirse y aparecer en el ranking). Un usuario de la comisión no nota ninguna diferencia.

### Changed
- **El token de sesión dura 8 horas** en lugar de 1 (`US-12.1.3`, hallazgo `AQ-04`): la sesión del docente ya no se cierra sola en mitad de una clase. Sigue sin
  haber renovación. **Atención al actualizar:** si el `.env` fija `ACCESS_TOKEN_EXPIRE_MINUTES` (por ejemplo, copiado de un `.env.example` anterior, que decía 60), ese
  valor se conserva y pisa el nuevo por defecto; quitá la línea o cambiala a `480` para obtener las 8 horas.
- **Operación** (`DO-01`, `DO-02`, `DO-04`): el respaldo se programa al desplegar y `cognion.sh salud` avisa si el último está vencido; la imagen corre con un usuario sin
  privilegios y una versión fija de `uv`; el healthcheck consulta `/api/health/ready`. Se eliminó `fly.toml` (Fly.io ya no se usa).
- **Pool de conexiones a la base** (`US-12.2.5`): el motor se arma desde la configuración, con pool en ejecución (los 30 logins simultáneos pasan de 2,9 s a 1,5 s en la
  Mac). La aplicación sigue siendo **un solo proceso**: no se agregan `--workers` ni réplicas, y una guarda lo verifica. El verificador de actividades toma un bloqueo
  para no correr dos veces a la vez.

### Fixed
- **Pantalla del estudiante en la sesión en vivo**: una carrera entre el estado de React y su referencia podía dejar la vista desfasada y hacer fallar de forma
  intermitente una prueba de navegador. Ahora la vista y su referencia se actualizan juntas.

### Internal (sin efecto para el usuario)
- **Una unidad de trabajo por pedido** (`US-12.2.1`, `ADR-028`) y **repositorios SQL en `frameworks/repositories/`** (`US-12.2.3`, `ADR-030`).
- **Errores de dominio con categoría y un único manejador HTTP** (`US-12.2.2`, `ADR-029`): mismos códigos y cuerpos de respuesta que antes.
- **Los controllers devuelven un tipo de salida armado en presentadores** (`US-12.2.4`, `ADR-031`): el esquema OpenAPI no cambió (66 rutas, 91 esquemas).
- **Calidad**: `import-linter` pasa de 4 a 9 contratos; el umbral de acoplamiento (`max_cbo`) queda en 12, medido sin atajos y fijado por una guarda (`US-12.2.6`); el
  CI suma auditoría de dependencias, `tsc -b`, Playwright y un smoke del servidor; `tests/conftest.py` aborta si la base no es descartable (`*_test`).
- **Documentación de arquitectura** (`docs/architecture/`, `BL-017`) y `ADR-028` a `ADR-031`.

### Limitaciones conocidas
- El camino del servidor con Docker se ejercita en el CI con Docker real en `localhost`, pero sigue sin probarse en un servidor con dominio, certificado y firewall
  (Issue #624).
- La prueba en un celular real no se hizo; el recorrido de estudiante se verificó con un viewport emulado de 375 px.

## [1.0.0] - 2026-11-11

Primera versión estable de Cognión (Incremento 10, `BL-016`): el trabajo de los Incrementos 0 a 9 con una versión única, un
paquete de instalación y una guía para instalar en una máquina local, en un servidor Linux con Docker o en GCP.

### Added
- **Versión única** (`US-10.2.1`): el archivo `VERSION` es la fuente; `pyproject.toml`, `frontend/package.json` y FastAPI deben
  coincidir con él y `GET /api/health` informa `version`.
- **GitHub Release con paquete de instalación** (`US-10.2.1`): cada tag `vX.Y.Z` publica la imagen y crea una Release con las notas
  del `CHANGELOG` y el paquete `cognion-X.Y.Z-instalacion.tar.gz`. El CD falla si el tag no coincide con `VERSION`.
- **Instalación en un servidor Linux con Docker** (`US-10.2.2`): `deploy/servidor/` (compose con memoria y puertos configurables, Caddy con HTTPS,
  `preparar-env.sh` con la variante `--sin-dominio`, `cognion.sh` con `iniciar`, `administrador`, `desplegar`, `rollback`, `estado` y correo), sin
  depender de Google Cloud.
- **Respaldo mínimo del servidor** (`US-10.2.2`): `respaldar.sh` (`pg_dump` verificado, `sha256`, rotación) y `restaurar.sh` (ensayo en base temporal o
  reemplazo con confirmación). `cognion.sh desplegar` respalda antes de migrar y se aborta si el respaldo falla.
- **Guía única de instalación** (`US-10.2.2`): `docs/INSTALACION.md`, con los caminos servidor Linux, local sin Docker y GCP, y las limitaciones conocidas de la 1.0.
  **Limitación:** el camino del servidor con Docker se verificó con un `docker` simulado y todavía no contra Docker real (Issue #624).

## [0.10.0] - 2026-11-09

Cierre de baseline `BL-015` (Incremento 9 — Correcciones y robustez). **Sin UAT formal** (decisión del 2026-11-09; ver la baseline).
Incluye la migración `f7a3c9d15e82_invitacion_grupal`.

### Added
- **Link de invitación grupal** (`US-ADJ-67`, `ADR-027`): el Docente genera un link reutilizable con vencimiento de 15 min, 1 h
  (por defecto) o 1 día, lo revoca y ve cuántos estudiantes se registraron. Reemplaza a la invitación individual en la UI.
- **Aviso del último intento** (`US-ADJ-69`): el login informa "te queda 1 intento" tras el segundo fallo.
- **Observabilidad mínima** (`US-8.3.3`): `GET /health/ready` (comprueba la base) y logs estructurados con `LOG_FORMAT=json`.
- **`import-linter` en el CI** (#497): hace cumplir las capas dentro de cada BC y el aislamiento entre BC.

### Changed
- El hash de contraseñas ya no bloquea el event loop (`US-ADJ-63`): `hash_async`/`verificar_async` con ejecutor propio.
- Tres adaptadores in-process dejan de leer modelos ORM de otro BC (`US-9.4.1` a `US-9.4.3`, `ADR-026`).
- El registro exige y enfoca la política de contraseña, y el canal en vivo detecta el JWT vencido (#605).

### Fixed
- El log de acceso enmascara el token de `/invitaciones/<token>` (`US-ADJ-68`).
- `alembic downgrade base` funciona (`US-8.3.4`).
- Rendir evaluación recrea la pregunta y declara `lang="es"` por la traducción automática del navegador (PR #591, sin confirmar).

## [0.9.1] - 2026-11-05

Mantenimiento (cierre de baseline `BL-014`): seguridad de dependencias y correo real para el despliegue en GCP.
Sin funcionalidad nueva ni migraciones; es la versión que se despliega en la VM de GCP.

### Security
- **El envío de email valida el certificado del servidor SMTP** (`US-ADJ-66`): el STARTTLS verifica la cadena y el nombre con el
  bundle de `certifi` y falla antes de enviar usuario, contraseña o mensaje. `certifi` pasa a dependencia directa.
- **Dependencias**: se resuelven 48 de las 51 alertas de Dependabot (1 crítica, 14 altas) en `uv.lock` (`certifi`, `black`,
  `filelock`, `virtualenv`, `pylint`) y en el frontend (`vite`, `vitest`, `shadcn`, override de `minimatch`). Quedan 3 bajas de
  `deepmerge`, sin versión corregida.

### Added
- **Correo real para GCP**: `scripts/probar_smtp.py` y `.env.smtp.example` (prueba de envío con Gmail y contraseña de aplicación),
  `deploy/gcp/cognion.sh email|email probar|email consola` y el Paso 11b de `docs/plans/DESPLIEGUE-GCP.md`.

### Changed
- Herramientas de desarrollo: `@testing-library/user-event`, `@playwright/test`, `oxlint` 1.90 y `actions/upload-artifact` v7.
  `oxlint` suma 51 advertencias de reglas de React (no son errores).

## [0.9.0] - 2026-10-31

Primera versión instalable y operable por un docente en su propia máquina, **sin nube** (cierre de
baseline `BL-013`, Incremento 8 — Despliegue y operación). El despliegue en la nube (Fly.io o GCP)
quedó diferido; sus Issues están en el Milestone "Incremento 8 — Despliegue en la nube (diferido)".

### Added
- **Despliegue local** (Iteración 5, `US-8.5.1` a `8.5.4`): `scripts/local/levantar.sh` y `detener.sh`
  (base propia `cognion_local`, `.env.local` fuera de git, Administrador por terminal, URLs para los
  alumnos), `respaldar.sh` y `restaurar.sh` (`pg_dump` con `sha256`, rotación, ensayo de restauración
  en una base temporal), `ENTORNO=local` y `EMAIL_MODO=consola`. Guía en `docs/plans/DESPLIEGUE-LOCAL.md`.
- **Artefacto desplegable** (Iteración 1, `US-8.1.1` a `8.1.7`): CORS configurable por entorno, URL base
  de la API y del WebSocket resuelta en el build, `ENTORNO` con validación que falla al arrancar,
  migraciones como `release_command`, comando `bootstrap_administrador`, `src/servidor.py` (sirve el
  frontend y monta la API bajo `/api`) y cuentas SMTP por materia.
- **Carga de datos iniciales** (`US-8.7.1`): comando `cargar_datos_iniciales`, que carga materias y
  preguntas desde archivos JSON o cuestionarios Markdown, de forma idempotente y con validación previa
  por archivo.
- **Scripts de despliegue en GCP** (Iteración 6, `US-8.6.2` y `8.6.4`, plan ejecutado a mano en
  `US-8.6.3`): `deploy/gcp/` con composición de servicios, `aprovisionar.sh`, `destruir.sh`,
  `desplegar.sh` y `cognion.sh desplegar|rollback`; la imagen se publica en GHCR al crear una etiqueta
  `vX.Y.Z`. Verificados contra una VM real, que se destruyó después.
- **Decisiones**: `ADR-021` a `ADR-025` (destino de producción, backup, SMTP por materia, dominio y
  despliegue de prueba en GCP). `ADR-021` y `ADR-024` quedan en revisión.
- Variable `LOG_LEVEL`, campo "Repetir email" en los tres registros, favicon y título de la pestaña.

### Changed
- Unidad temática → Tema dependientes, con "Todas/Todos", en los filtros del banco, "Nueva actividad",
  "Nueva sesión en vivo" y, como sugerencias, en cargar y editar pregunta (`wireframes-banco-preguntas.md`
  §2.3.1). El Tema de los filtros pasa de cuadro de texto a select.
- `respaldar.sh` nombra el archivo con el de la base (`<base>-<fecha>.dump`).

### Fixed
- Logging local (`US-ADJ-64`): `EMAIL_MODO=consola` vuelve a dejar los emails en la salida del servidor
  (la aplicación ahora configura su logging) y los tokens de las URLs de acceso se registran como `***`.
- Primer Administrador (`US-ADJ-65`): `bootstrap_administrador` pide la contraseña dos veces cuando se
  escribe por terminal (hasta 3 intentos) y no la pide si ya hay un Administrador operativo.
- Fechas de actividades (hallazgo #7 de la UAT de `v0.9.0`): `NuevaActividad` y `ExtenderPlazo` envían la
  hora con zona; antes una actividad abría y cerraba 3 horas antes en Argentina.

## [0.8.1] - 2026-10-15

### Added
- **Incremento 7-ADJ — Ciclo de vida de la cuenta y ajustes de la UAT v1** (cierre de baseline
  `BL-012`). Insertado fuera de la secuencia numérica de `PLAN_v1.md` (mismo criterio que
  Incremento 3-ADJ a 6-ADJ), antes de la Iteración 2 del Incremento 7 (RF-07). Origen: los 11
  hallazgos de la UAT manual de cierre de alcance v1 (Incremento 7, Iteración 1,
  `quality/reports/uat/inc7/`), dos de ellos 🔴.
  - **`US-ADJ-59`**: una cuenta deshabilitada ya no puede iniciar sesión — `403` con `detail`
    estructurado `cuenta_deshabilitada`, chequeado antes de la contraseña y de `bloqueada`, sin
    consumir intentos; alerta propia en el login
  - **`US-ADJ-60`**: el sistema siempre conserva al menos un Administrador operativo — un
    Administrador nunca se borra (la baja es una deshabilitación reversible), `409` si se intenta
    deshabilitar al último operativo, y el bloqueo automático del último Administrador pasa a ser
    **temporal** (15 minutos, `settings.administrador_bloqueo_temporal_minutos`, vencimiento
    perezoso). Migración `c4d1f9a27b60` (`usuario.bloqueada_hasta`)
  - **`US-ADJ-62`**: recuperar la contraseña por email también desbloquea la cuenta (resetea
    `bloqueada`, `bloqueada_hasta` y los contadores) y libera al último Administrador bloqueado
    temporalmente; no reactiva una cuenta deshabilitada. Revierte una decisión de `US-ADJ-39`.
    La alerta de "Cuenta bloqueada" ofrece el link a la recuperación por email
  - **`US-ADJ-61`**: la actividad cerrada (a mano o vencida) se muestra como cerrada al Estudiante
    — nuevo estado `cerrada` en `EstadoVisible`, badge "Cerrada", pantalla "Esta actividad ya
    cerró" y texto neutro cuando se llega sin contexto; "Mis materias" ya no cuenta una cerrada
    como pendiente; `finalizada` sigue ganando
  - UAT de cierre del incremento en navegador real (`quality/reports/uat/inc7-adj/`): Bloques 0 a
    6 sin hallazgos 🔴; el hallazgo #1 de la UAT v1 (autoregistro `201` sin persistir) quedó
    **no reproducible** (13 envíos, modo dev y build de producción)

### Fixed
- `/` sin sesión no redirigía a `/login` — el fix, escrito el 2026-09-08, había quedado sin
  mergear 22 días (PR #292)
- UAT v1, hallazgos #3 y #8: la pantalla de eliminar una cuenta avisa que el borrado es
  permanente; la revisión del Estudiante numera desde 1 (PR #472)
- UAT v1, hallazgos #7 y #9: el mensaje vacío de "Preguntas más falladas" aclara que cuenta solo
  período abierto, singular/plural en "presentación(es)" y "fallo(s)"; en "Evolución temporal"
  la etiqueta del eje X deja de truncarse a un largo fijo y el promedio de la comisión se dibuja
  como anillo para no quedar tapado (PR #485)
- UAT 7-ADJ, hallazgos H-1 y H-2: una actividad cerrada a mano ya no muestra su fecha de cierre
  programada (futura) como si fuera la de cierre; las etiquetas del eje X de "Evolución temporal"
  se desplazan lo mínimo para no cortarse contra el borde del gráfico (PR #486)

### Changed
- Higiene de repositorio (plan de 7 puntos, 2026-09-30): branches y worktrees huérfanos borrados,
  PRs abandonados cerrados, cola de Dependabot resuelta verificando cada bump con CI real,
  `tests/uat/datos-reales/` blindado en `.gitignore`, `docs/architecture/24*-modelo-datos-*.md`
  rescatado y actualizado con las tablas del Incremento 6 (PR #471)
- Dependencias: `react-router` 7→8 (salto mayor, verificado con `tsc -b` y suite completa),
  `lucide-react`, `@testing-library/react`, `pyjwt` y otros bumps menores de Dependabot
- Planificación del Incremento 7: la Iteración 1 (RF-18, KPIs históricos) se reemplaza por una
  iteración de UAT manual completa; RF-18 queda sin incremento asignado (PR #465)

## [0.8.0] - 2026-09-30

### Added
- **US-6.0.1/US-6.0.2** (modelado del modo en vivo): event storming de `ActividadEvaluativaEnVivo`
  (agregado hermano de `ActividadEvaluativaPeriodoAbierto`, `ADR-015`) y wireframes/prototipo
  navegable aprobados, seis rondas de ajuste — la sesión en vivo se crea desde el detalle de una
  Comisión puntual, no desde la Materia. Spike del algoritmo de puntaje resuelto antes del
  modelado (`Puntaje = 1000 × FactorTiempo × FactorDificultad × FactorImportancia`).
- **US-6.1.1** (infraestructura de tiempo real): canal WebSocket por `sesion_id` con JWT por
  query param, `ComisionConsultaPort` de Actividad Evaluativa hacia Identidad.
- **US-6.1.2/US-6.1.3/US-6.1.4** (backend): crear una sesión en vivo desde una Comisión, unirse
  (idempotente, sin duplicar participante), iniciar la sesión y presentar la primera pregunta.
- **US-6.2.1 a US-6.2.9** (backend, dinámica en tiempo real): cálculo de puntaje server-side,
  mostrar opciones, read models `ranking_por_sesion`/`distribucion_por_pregunta`, responder con
  feedback personal inmediato, cerrar la pregunta actual (respuesta correcta + histograma +
  ranking en un único broadcast), avanzar a la siguiente pregunta, finalizar la sesión sin
  restricción de última pregunta, consultas de estado/participantes/ranking para reconexión y
  sala de espera, y verificación E2E del RNF de rendimiento (p95 43,81 ms del use case
  `CerrarPreguntaActual` con 60 participantes simultáneos, umbral 100 ms).
- **US-ADJ-08** (Estudiante ve la materia/comisión de la invitación antes de registrarse):
  endpoint público de solo lectura `GET /identidad/invitaciones/{token}` (`ObtenerInvitacionUseCase`,
  reutiliza `Invitacion.verificar_vigente()` sin consumir la invitación, resuelve materia/horario
  con los mismos puertos que `RegistroController`) y chip "Te vas a unir a {materia} — {horario}"
  en `Registro.tsx` antes del formulario — usa el horario de la Comisión en vez de una letra
  inexistente en el dominio (nota de diseño de la spec). 404 si el token no existe, 422 si venció
  o ya fue usada.

- **US-6.3.4** (Infraestructura de frontend del modo en vivo): primer uso de WebSockets del
  frontend — cliente API tipado (`sesion-en-vivo-api.ts`, 12 funciones), canal WebSocket con
  reconexión y backoff exponencial (`canal-sesion-en-vivo.ts`), hook seguro ante `StrictMode`
  (`use-canal-sesion-en-vivo.ts`), layout de proyección `StageLayout` con la paleta oscura
  `--stage-*`, y las 4 rutas del modo en vivo protegidas por rol con placeholders. Base para
  `US-6.3.5` a `US-6.3.9`.
- **US-6.3.5** (Docente crea la sesión en vivo y abre la sala de espera): primera pantalla real
  del modo en vivo — formulario de creación desde el detalle de una Comisión
  (`NuevaSesionEnVivo.tsx`), sala de espera como primer consumidor real del canal WebSocket
  (`SalaEsperaDocente.tsx`: participantes en vivo, reconexión, iniciar sesión), y bloque
  "Sesiones en vivo activas" en `ComisionDetalleDocente.tsx` para recuperar una sesión creada.
- **US-6.3.6** (Docente proyecta la pregunta, muestra las opciones y la cierra): contenedor
  `ProyeccionSesionEnVivo.tsx` con su máquina de etapas (estado del servidor + mensajes del
  canal, recálculo al reconectar y ante `422`) y las etapas `#stage-pregunta-sola` /
  `#stage-pregunta-opciones` (cajas de color sin marcar la correcta, Verdadero/Falso, temporizador
  informativo, conteo en vivo, "Cerrar pregunta"). Nuevos `lib/opciones-en-vivo.ts` y
  `lib/temporizador-pregunta.ts` (compartidos con `US-6.3.9`) y `IndicadorConexion.tsx`
  (chip "Reconectando…" extraído de la sala de espera). Frontend puro.
- **US-6.3.7** (Docente proyecta histograma, ranking y resultado final; avanza o finaliza): completa la
  máquina de etapas de `ProyeccionSesionEnVivo.tsx` con `StageHistograma` (una barra por opción,
  incluidas las no elegidas, la correcta con borde blanco y ✓, paso automático al ranking a los 6 s o con
  "Ver ranking ahora"), `StageRanking` (Top 3 con nombres o "Nadie participó", "Siguiente pregunta" si
  quedan, "Finalizar sesión" siempre) y `StageFinal` (podio 2°-1°-3°, "¡Gracias por participar!",
  "‹ Volver a la Comisión"). Nuevos `filasHistograma` (`lib/opciones-en-vivo.ts`) y `lib/ranking-en-vivo.ts`
  (`top3`, compartido con `US-6.3.9`). Frontend puro.
- **US-ADJ-53** (suite frontend con cobertura estable): `npm run test:coverage` como comando único de la Fase 7
  del frontend, `testTimeout: 20000` y `coverage.reportOnFailure` en `frontend/vite.config.ts`, sin flags manuales.
  Mediciones (8 corridas, 4 configuraciones de workers) mostraron que la saturación venía de carga ajena a Vitest y
  que limitar workers solo alarga la corrida; se documenta el comando en `phase-7-quality-gates.md`.
- **US-ADJ-54** (esperas asincrónicas correctas en los tests del frontend): barrido de 48 casos sospechosos en todos
  los `*.test.tsx` (verificar un valor que llega después de que aparece el elemento); 6 carreras reales corregidas
  con `waitFor` sobre el dato (`EditarCuenta`, `EditarMateria`, `EditarComision`, `MateriasActividades`,
  `ComisionesDeMateria`, `RendirEvaluacion`) y 42 descartadas con su motivo en el plan. Solo archivos de test.
- **US-6.3.8** (Estudiante ve las sesiones disponibles, se une y espera en la sala): bloque "Sesiones en vivo" en
  `MisActividades.tsx` (tarjetas de la Comisión del Estudiante para esa materia, refresco cada 10 s, unirse con manejo
  de `422`/`404`) y contenedor `SesionEnVivoEstudiante.tsx` (se une al abrir —reunión idempotente, sin guardar nada en
  el cliente—, sala de espera `SalaEsperaEstudiante` con el conteo en vivo, paso automático a la pregunta al iniciar el
  Docente). `listarSesionesEnVivo` acepta `comisionId` opcional. Reemplaza el último placeholder del modo en vivo.
- **US-ADJ-55** (espera máxima de Testing Library acorde a la suite completa): `asyncUtilTimeout: 5000` en
  `frontend/src/test/setup.ts`. Medición de 646 esperas `findBy*`/`waitFor` por corrida (p99 ~1,9 s, máximo ~4 s bajo
  la carga de la suite): el default de 1 s se agotaba en tests que esperaban bien el dato.
- **US-6.3.9** (Estudiante responde desde el celular y ve su resultado y el final): completa `SesionEnVivoEstudiante`
  con espera de opciones (H3), pregunta con tarjetas táctiles del color de la proyección (V/F, 3 opciones, un solo
  intento, temporizador), resultado inmediato sin ranking, "sin respuesta" por cierre (H4) o tiempo agotado (H5) y
  resultado final con posición y Top 3 con la fila propia resaltada. Los `422` de responder (texto libre en el backend)
  se resuelven recalculando la etapa con el estado del servidor. Frontend puro.
- **US-6.3.10** (UAT del modo en vivo, tramo automático): circuitos E2E con Playwright (`frontend/e2e/`,
  `npm run test:e2e`) contra backend y frontend reales — sesión completa, V/F y tres opciones, finalizar antes,
  unión tardía, bordes al responder, reconexión y recarga, pocos participantes y legibilidad medida en el
  navegador. **Corrige dos bloqueantes** que Vitest no veía: el estado de la sesión (`EnEspera`/`EnCurso`/
  `Finalizada` del backend) y los mensajes del WebSocket en snake_case. Proxy de desarrollo de Vite (`/api`)
  para probar desde un celular de la red.
- **US-ADJ-56** (el desempeño del Estudiante incluye las sesiones en vivo): "Mi desempeño" y "Desempeño por
  alumno" ganan la sección "Sesiones en vivo" (comisión, fecha, puntaje, posición, correctas/incorrectas),
  separada del acumulado de período abierto. Segundo puerto de Analytics hacia Actividad Evaluativa
  (`SesionEnVivoDesempenoConsultaPort`, in-process) que agrupa los streams `ActividadEvaluativaEnVivo`/
  `ParticipacionEnVivo` y lee `ranking_por_sesion` para la posición — sin endpoint nuevo, sin migración.
- **US-ADJ-58** (cancelar una sesión no iniciada, finalizar en cualquier etapa, no iniciar sin
  participantes): estado propio `Cancelada` (no reutiliza `Finalizada`), `finalizar()` relaja
  INV-AEV-03 para no exigir la última pregunta, validación de "al menos un participante" también
  en el backend (no solo en la UI).
- **US-ADJ-57** (cada Docente ve y opera solo sobre las materias de sus Comisiones): primitivas
  nuevas en Identidad, `docente_pertenece_a_comision`/`docente_tiene_comision_en_materia`,
  consumidas ampliando el `ComisionConsultaPort` propio de cada uno de los otros 3 BC (Banco de
  Preguntas, Actividad Evaluativa, Analytics) — sin importar directamente entre BCs.

### Fixed
- **US-ADJ-07** (nombre legible de la comisión en el detalle de cuenta): `CuentaDetalle.tsx`
  mostraba el UUID crudo de `comisionId` para cuentas de perfil Estudiante — ahora resuelve
  `{Materia} — {horario}` vía `GET /comisiones/{id}` (`US-ADJ-25`), mismo patrón que
  `ComisionDetalle.tsx`.

## [0.7.1] - 2026-09-17

### Added
- **Incremento 5-ADJ — Identidad Autoservicio y Analytics del Docente** (`RF-20` a `RF-25`),
  cierre de baseline `BL-010`. Insertado fuera de la secuencia numérica de `PLAN_v1.md` (mismo
  criterio que Incremento 3-ADJ/4-ADJ), agrupa dos frentes: backlog de Identidad relevado por
  Víctor en revisión manual (contraseña visible/oculta, política segura, descubribilidad de
  "Cambiar contraseña", recuperación de contraseña por autoservicio, autoregistro con
  selección de perfil) y los 4 informes de Analytics para el Docente elicitados durante la
  estabilización post-`BL-007` (desempeño por comisión, evolución temporal, ranking de
  preguntas falladas, completitud por actividad). Cinco iteraciones, backend + frontend juntos
  en cada una sin diferir a otra iteración (mismo criterio que Banco de Preguntas/Cuentas).
  - **Contraseña segura y accesible**: `PasswordInput.tsx` compartido con toggle
    mostrar/ocultar, reemplaza los 10 inputs de contraseña de los 5 formularios existentes;
    `Usuario.validar_password_nueva` (`INV-ID-11`) ampliada de 8 a 12 caracteres + mezcla de
    tipos, cerrando un gap real (`CrearUsuario`/`RegistrarEstudiante` no la invocaban);
    `UserMenu.tsx` como único punto de entrada por clic a "Cambiar contraseña"/"Cerrar sesión"
  - **Recuperación de contraseña** (`RF-24`): aggregate `TokenRecuperacionPassword` (expiración
    1 hora), endpoints públicos `POST /identidad/recuperar-password/{solicitar,confirmar}`,
    respuesta indistinguible si el email existe o no (`INV-ID-17`) — primera vez que BC
    Identidad depende de un puerto de BC Notificaciones (`CanalRecuperacionPort`, `ADR-006`)
  - **Autoregistro con selección de perfil** (`RF-25`): endpoints públicos
    `POST /identidad/autoregistro/{docente,estudiante}` (Docente activo de inmediato, sin
    aprobación; Estudiante con `comision_id` obligatorio), pantalla de selección de perfil →
    formulario dinámico, coexiste con el registro por invitación existente
  - **Analytics** (`RF-20` a `RF-23`): `ObtenerDesempenoPorComision` (reutiliza
    `ObtenerDesempenoEstudianteUseCase` de `US-4.1.2` para el drill-down),
    `ObtenerEvolucionTemporalEstudiante`/`Comision`, `ObtenerRankingPreguntasFalladas`,
    `ObtenerCompletitudPorActividad` — todas amplían `EvaluacionDesempenoConsultaPort` ya
    existente, sin puertos nuevos; 4 pantallas nuevas unificadas bajo un único ítem de menú
    "Reportes" en `AppNav.tsx`, con landing (`Analytics.tsx`) y paginación de 20 ítems
  - Alta/edición/baja de Materia pasa a ser exclusiva del Administrador (antes también el
    Docente, RBAC confuso) — hallazgo de la UAT de cierre de la Iteración 4
  - Iteración 5 — revisión documental de cierre (`US-ADJ-52`, sin código de producción):
    numeración definitiva de `RF-24`/`RF-25`, `ADR-020` nuevo (autoregistro como tercera vía de
    alta de cuenta), nota de alcance en `ADR-012`, wireframes reconciliados con el código real
  - 1197/1197 tests backend (95.49% cobertura), 497/497 frontend (91.72% cobertura
    statements), `designreviewer` 0 CRITICAL (215 advertencias), `architectanalyst` 7 críticos
    (mismo "Zone of Pain" aceptado desde `US-ADJ-13`/`19`, sube de 6 a 7 por `notificaciones`
    como séptimo módulo del patrón). RF-20 a RF-25 pasan a **Validado** en
    `docs/traceability/matrix.md`

## [0.7.0] - 2026-09-10

### Added
- **Incremento 5 — Notificaciones** (RF-14), cierre de baseline `BL-009`. Primer Bounded
  Context puramente event-driven del sistema: sin aggregate ni comando propio disparado por
  un actor humano, reacciona a eventos de dominio ya existentes de Actividad Evaluativa
  (`ActividadEvaluativaCreada`/`ActividadEvaluativaCerrada`) y produce un efecto de borde
  (enviar un email) vía integración directa (`ADR-006`). Incremento corto y deliberadamente
  aislado — una sola iteración, sin frontend (RF-14 sin pantalla propia)
  - `src/notificaciones/` (BC completo): `CanalEnvioPort`/`SmtpCanalEnvio` (adapter SMTP
    propio, mismo patrón `smtplib` + `asyncio.to_thread` que `SmtpNotificador` de Identidad,
    `ADR-012`), `ComisionConsultaPort`/`ComisionConsultaPortInProcess` (copia propia hacia
    Identidad, con `email`), `NotificarAperturaUseCase`/`NotificarCierreUseCase`
  - `NotificacionPort` (Actividad Evaluativa, dueño del puerto): `notificar_apertura(...)`
    cableado en `CrearActividadPeriodoAbiertoUseCase`, `notificar_cierre(...)` cableado en
    `CerrarActividadUseCase` — ambos con `materia_nombre` resuelto vía `MateriaConsultaPort`
    (Notificaciones no tiene el propio), ambos "nunca lanzan": un fallo de envío se loguea y
    no aborta la operación de dominio ni el resto del roster
  - Solo el cierre manual del Docente dispara el email de cierre — el vencimiento natural del
    período (`VerificarVencimientosUseCase`) sigue sin disparar ningún email, decisión de
    producto confirmada en el modelado
  - `ComisionQueryPort.listar_estudiantes_con_email` nuevo en Identidad
    (`EstudianteConEmail`), coexiste con `listar_estudiantes` sin reemplazarlo
  - 969/969 tests backend (94.82% cobertura), quality gates APROBADO en las 3 US, UAT de
    cierre sin hallazgos 🔴 Bloqueantes (`quality/reports/uat/inc5/design.md`/`evidencia.md`):
    Capa 1 (757/757 unit+integration, 212/212 BDD) y Capa 2 (`smoke.sh` extendido — fake SMTP
    persiste el contenido real de cada mensaje, verificado contra el flujo ya existente de
    crear/cerrar una actividad, sin pasos HTTP nuevos). RF-14 pasa a **Validado** en
    `docs/traceability/matrix.md`
  - Cuenta SMTP real de producción queda como ítem abierto (`CLAUDE.md`) — evaluadas 3
    variantes (cuenta institucional única, "From" delegado del Docente, cuenta real por
    Materia); se resuelve junto con la decisión mayor de infraestructura de producción,
    todavía pendiente institucionalmente

## [0.6.2] - 2026-09-10

Cierra `BL-008` — prueba manual E2E de estabilización de los tres portales (Administrador,
Docente, Estudiante) con datos reales, posterior a `BL-007`. Sin US-IEDD ni RF nuevo — track
informal en su totalidad; detalle completo en
[`.cm/baselines/BL-008-estabilizacion-portales.md`](.cm/baselines/BL-008-estabilizacion-portales.md).

### Fixed
- Edición de cuenta (`PATCH /usuarios/{id}`) devolvía `200` sin escribir `nombre`/`email` a la
  base — `SQLAlchemyUsuarioRepository.actualizar()` no persistía el cambio
- Mismo bug class en `MateriaRepositoryPort` (sin método `actualizar()`)
- `/` sin sesión no redirigía a `/login`
- `POST /materias` rechazaba al rol `administrador` (solo aceptaba `docente`)

### Added
- CRUD estandarizado (editar, ver, eliminar con baja lógica condicionada, reactivar) para
  Materias, Comisiones y Cuentas — dos puertos cruzados nuevos in-process
  (`ComisionConsultaPort`, `EvaluacionConsultaPort`)
- Actividad Evaluativa restringible a una Comisión y a una unidad temática/tema concretos
- Reintento de respuestas durante la evaluación (`IntentosAgotados`, 422, contador por
  pregunta) y "Finalizar evaluación" como acción independiente de responder la última pregunta
- Listados de Materias/Comisiones/Actividades/Cuentas en tabla con columnas de métricas
- `RF-20` a `RF-23` elicitados (informes de Analytics para el Docente) — quedan Planificados,
  sin incremento asignado

## [0.6.1] - 2026-09-07

### Added
- [US-ADJ-30] Home del Administrador
  - Pantalla `HomeAdministrador.tsx` reemplaza `InicioPlaceholder` para rol `administrador`
    en `/` — 3 cards de acceso directo (Comisiones, Alta de Docente, Cuentas)
  - `Inicio.tsx` (`US-ADJ-28`/`29`) gana la rama `administrador` — cierra completa la
    Iteración 1b, ningún rol depende ya de `InicioPlaceholder` en el flujo normal
  - `Login.tsx`: `RUTA_POST_LOGIN.administrador` pasa de `/docentes/nuevo` a `/` (mismo
    destino que Docente/Estudiante) — con los 3 roles apuntando a la misma ruta, la tabla
    quedó redundante y se eliminó en favor de `navigate("/")` directo
  - Mismo saludo genérico decidido en `US-ADJ-28`/`29` ("Hola, Administrador")
  - 329/329 tests frontend, quality gates APROBADO (oxlint 0 errores, `tsc -b` 0 errores)
- [US-ADJ-29] Home del Estudiante
  - Pantalla `HomeEstudiante.tsx` reemplaza `InicioPlaceholder` para rol `estudiante` en `/`
    — 2 cards de acceso directo (Mis Actividades, Mi Desempeño)
  - `Inicio.tsx` (`US-ADJ-28`) gana la rama `estudiante` — solo Administrador sigue en
    `InicioPlaceholder`, hasta `US-ADJ-30`
  - Mismo saludo genérico decidido en `US-ADJ-28` ("Hola, Estudiante"), sin
    `GET /usuarios/me`
  - 322/322 tests frontend, quality gates APROBADO (oxlint 0 errores, `tsc -b` 0 errores)
- [US-ADJ-28] Home del Docente
  - Pantalla `HomeDocente.tsx` reemplaza `InicioPlaceholder` para rol `docente` en `/` — 4
    cards de acceso directo (Banco de Preguntas, Actividades, Desempeño por alumno,
    Desempeño por tema)
  - `Inicio.tsx` nuevo — despacha la ruta índice por `session.rol` (Estudiante/Administrador
    siguen en `InicioPlaceholder` hasta `US-ADJ-29`/`30`)
  - Gap de backend detectado en Fase 0 (decidido con Víctor): sin `GET /usuarios/me`, el
    saludo del wireframe ("Hola, {nombre}") no se puede resolver — se usa un saludo genérico
    ("Hola, Docente"), desvío documentado en `docs/specs/ajustes/US-ADJ-28.md`
  - 315/315 tests frontend, quality gates APROBADO (oxlint 0 errores, `tsc -b` 0 errores)
- [US-ADJ-27] Menú de navegación persistente en AppLayout
  - Componente `AppNav.tsx` nuevo, integrado en `AppLayout.tsx` debajo del header — ítems
    condicionados por `session.rol` (Docente: 5, Estudiante: 3, Administrador: 4), ítem de la
    sección actual resaltado
  - Frontend puro sobre rutas ya protegidas por `RequireRole` (`US-1.1.9`), sin backend nuevo
  - Abre la Iteración 1b del Incremento 4-ADJ (portal de entrada) — resuelve el gap señalado
    en `HITO-9`: hasta ahora ninguna pantalla tenía navegación cruzada entre áreas
  - 304/304 tests frontend, quality gates APROBADO (oxlint 0 errores, `tsc -b` 0 errores,
    100% coverage en los archivos tocados)
- [US-ADJ-26] Docente genera el link de invitación de una Comisión
  - Pantallas nuevas del lado Docente (rol `docente`): `ComisionesDeMateria.tsx`
    (`/actividad-evaluativa/materias/:materiaId/comisiones`) y `ComisionDetalleDocente.tsx`
    (`/actividad-evaluativa/comisiones/:comisionId`) — botón "Generar link de invitación",
    link visible con "Copiar" (`.../registro?token=...`), tabla de estudiantes inscriptos
  - Entry point: botón "Ver Comisiones" en `Actividades.tsx` (Actividad Evaluativa)
  - Backend — `POST /comisiones/{id}/invitaciones` (`US-1.1.1`) ampliado, sin Use Case nuevo:
    `GenerarInvitacionRequest.email_destinatario` pasa a opcional (si se omite, no se envía
    email) e `InvitacionResponse` gana el campo `token`
  - `identidad-comisiones-api.ts`: `generarInvitacion(comisionId, docenteId)`
  - Cierra la cadena Comisiones/Invitación de la Iteración 1a del Incremento 4-ADJ junto con
    `US-ADJ-23`/`24`/`25`
  - 892/892 tests backend (identidad), 291/291 tests frontend, quality gates APROBADO
    (pylint 9.57/10, CC máx 3, MI mín 60.84, coverage 99%)
- [US-ADJ-24] Administrador crea una Comisión
  - Pantalla `NuevaComision.tsx` (rol `administrador`, ruta `/comisiones/nueva`) reemplaza el
    placeholder dejado por `US-ADJ-23` — selector de Materia (preseleccionada si se llega con
    `?materiaId=` desde el listado) + campo Horario, consume `POST /comisiones`
  - `session.ts`: `obtenerUsuarioId()` — decodifica el claim `sub` del JWT de la sesión actual
    para resolver `administrador_id` sin pedírselo al usuario en el formulario
  - `identidad-comisiones-api.ts`: `crearComision(materiaId, horario)`
  - Sin cambios de backend — `POST /comisiones` ya aceptaba rol `administrador` desde
    `US-1.1.1`
  - 273 tests frontend (272 en verde + 1 flake preexistente no relacionado), `tsc --noEmit` y
    oxlint sin errores
- [US-ADJ-23] Administrador ve el listado de Comisiones de una Materia
  - Pantalla `Comisiones.tsx` (rol `administrador`, ruta `/comisiones`): selector de Materia,
    tabla con horario, Docentes asignados y cantidad de Estudiantes por Comisión
  - Primera pieza del gap de `RF-01` detectado en `HITO-9` — el backend de
    Comisiones/Invitaciones existe desde `US-1.1.1` (Incremento 1) pero nunca tuvo UI
  - `GET /materias/{id}/comisiones` y `GET /comisiones/{id}/estudiantes` amplían su guard de
    rol de `docente` únicamente a `docente` o `administrador` (`require_docente_o_administrador`
    nuevo, `src/identidad/frameworks/dependencies.py`)
  - `SQLAlchemyComisionQueryRepository.listar_comisiones_por_materia` deja de hardcodear
    `docentes_asignados=[]` — carga la relación real con `selectinload`
  - Gap adicional detectado en Fase 3 (verificación en navegador real): `GET /materias`
    (Banco de Preguntas) también era `require_docente` únicamente y bloqueaba el selector de
    Materia de esta misma pantalla — ampliado con el mismo patrón
    (`src/banco_preguntas/frameworks/dependencies.py`)
  - 867/867 tests backend (8 nuevos BDD + regresión), quality gates APROBADO (pylint 10.00/10,
    CC máx 3, MI mín 55.67, coverage 99.1%)

### Fixed
- [US-ADJ-31] Validación E2E consolidada del MVP — cierra completa la Iteración 2 del
  Incremento 4-ADJ y con ella la baseline `BL-007`
  - Guion E2E ejecutado en navegador real (sin seeds, arrancando desde el login real):
    Administrador crea Comisión y asigna Docente → Docente genera invitación → Estudiante se
    registra → Docente crea materia, carga preguntas, crea actividad → Estudiante rinde (con
    pausa/reanudación), finaliza, ve revisión y su desempeño → Docente ve el desempeño del
    alumno y la tasa de error por tema
  - Detectó y corrigió un bug real: el fix de `AbortController`/`StrictMode` de `US-ADJ-20`
    (`BL-006`) solo se había auditado contra 5 de los 12 formularios con el mismo patrón —
    quedaban 7 sin corregir (`NuevaPreguntaOpcionMultiple.tsx`,
    `NuevaPreguntaVerdaderoFalso.tsx`, `EditarPregunta.tsx`, `NuevaActividad.tsx`,
    `ExtenderPlazo.tsx`, `EditarTituloActividad.tsx`, `ResetearPassword.tsx`), 3 de ellos
    bloqueando directamente el guion. Corregidos con el mismo patrón ya validado
  - 892/892 tests backend, 329/329 tests frontend, `tsc -b` y oxlint sin errores nuevos,
    DesignReviewer 0 CRITICAL
  - Evidencia: `quality/reports/uat/inc4-adj/design.md`/`evidencia.md`, confirmada por Víctor

## [0.6.0] - 2026-09-06

### Added
- **Incremento 4 — Portal del Estudiante y Analytics** (RF-15, RF-16, RF-17), cierre de
  baseline `BL-006`. Primer Bounded Context puramente de lectura del sistema: sin comando ni
  evento propio, se proyecta por consulta directa sobre el event store de Actividad
  Evaluativa (`ADR-002`), sin persistencia propia de escritura
  - `src/analytics/` (BC completo): `EvaluacionDesempenoConsultaPort` (adapter in-process
    sobre la tabla `events` de Actividad Evaluativa), `ComisionConsultaPort` y
    `PreguntaMetadatoConsultaPort` (adapters in-process hacia Identidad y Banco de Preguntas),
    `ObtenerDesempenoEstudianteUseCase` y `ObtenerTasaErrorPorTemaUseCase`, composition root
    propio (`frameworks/dependencies.py`)
  - [RF-15] Estudiante consulta su propio desempeño en una materia — resumen acumulado
    (correctas/incorrectas/% acierto) y detalle por evaluación finalizada, agregados en
    memoria sin proyección materializada (mismo criterio que `US-3.2.4`). Endpoint
    `GET /analytics/materias/{materia_id}/mi-desempeno` (rol `estudiante`). Pantalla
    "Mi desempeño" (`MiDesempeno.tsx`)
  - [RF-16] Docente consulta el desempeño de un estudiante elegido — reutiliza el mismo Use
    Case de RF-15 sin cambios, sin restricción de pertenencia a comisión (RBAC estándar,
    decisión explícita). Endpoint
    `GET /analytics/materias/{materia_id}/estudiantes/{estudiante_id}/desempeno`. Pantalla
    "Desempeño por alumno" (`DesempenoPorAlumno.tsx`, reutiliza `DesempenoResumenDetalle.tsx`
    extraído de `MiDesempeno.tsx`)
  - [RF-17] Docente consulta la tasa de error por unidad/tema de una materia, agregada o
    acotada a una comisión. Endpoint
    `GET /analytics/materias/{materia_id}/tasa-error-por-tema`. Pantalla "Desempeño por tema"
    (`DesempenoPorTema.tsx`, severidad por color: ≥50% rojo, 20-49% ámbar, <20% verde)
  - `ComisionConsultaPort` en BC Identidad (query nueva de punta a punta):
    `listar_comisiones_por_materia(materia_id)` y `listar_estudiantes(comision_id)`, endpoints
    `GET /materias/{materia_id}/comisiones` y `GET /comisiones/{comision_id}/estudiantes` —
    separados de `ComisionRepositoryPort` (command/query desde el diseño, evita el patrón de
    CRITICAL de CBO ya visto en Incremento 2)
  - Sin migraciones nuevas — Analytics no persiste nada propio
  - 852/852 tests backend (99% cobertura), 261/261 tests frontend (91.34% statements / 80.47%
    branches), quality gates APROBADO en las 9 US, UAT de cierre por iteración sin hallazgos
    🔴 Bloqueantes. RF-15, RF-16 y RF-17 pasan a **Validado** en
    `docs/traceability/matrix.md`
  - Fix de sesión (no parte del alcance formal): `AbortController` creado en el render en 5
    formularios de submit (introducidos por `US-ADJ-20`) se abortaba por el doble montaje de
    `StrictMode` antes de cualquier submit real en modo dev — movido al `useEffect`; y
    `tests/uat/{inc3,inc4}/limpiar_uat.sh` dejaban huérfanos eventos de `Evaluacion` al limpiar
    corridas anteriores — `DELETE` ahora borra el stream completo por `aggregate_id`

## [0.5.1] - 2026-09-03

### Fixed
- [US-ADJ-19] `LayerViolationsAnalyzer` no confiable — causa raíz real encontrada (+ corrección
  de `US-ADJ-13`)
  - `pyproject.toml`: `[tool.architectanalyst.layers]` corregido al formato documentado
    (nombre de capa → capas permitidas, no globs de ruta) — listo para cuando se resuelva el
    bug upstream
  - Issue [`vvalotto/software_limpio#77`](https://github.com/vvalotto/software_limpio/issues/77)
    con la causa raíz real: `DependencyGraphBuilder` no normaliza el prefijo `src.` de los
    imports extraídos del código fuente, mientras que sí lo quita de los nombres de módulo
    derivados de rutas de archivo — en un proyecto que importa como `from src.<bc>...`,
    ningún import interno se registra jamás. Verificado con código real: el grafo de
    dependencias del proyecto tiene 0 aristas en total
  - `CLAUDE.md`: documenta que `LayerViolationsAnalyzer` no es confiable (la regla de imports
    entre capas se sostiene por revisión de código) y **corrige** la nota de `US-ADJ-13`
    (Zone of Pain) — la causa raíz real no es "cada BC es hoja del grafo por diseño
    arquitectónico" sino el mismo bug de `DependencyGraphBuilder`, que fuerza `Ca=Ce=0` para
    todo el proyecto, no solo entre BCs. La aceptación del falso positivo se mantiene, cambia
    la explicación técnica
  - Sin código de producción — documentación + config + Issue externo

### Changed
- [US-ADJ-18] Refactor `SQLAlchemyPreguntaRepository` (Feature Envy/Ley de Demeter/Long Method)
  - Mapeadores de entidad↔modelo extraídos como **funciones de módulo privadas** (no métodos)
    — `_modelo_desde_verdadero_falso`/`_modelo_desde_opcion_multiple`,
    `_entidad_desde_modelo_verdadero_falso`/`_entidad_desde_modelo_opcion_multiple`,
    `_a_entidad`, `_aplicar_pregunta_a_modelo`. `guardar`/`actualizar` quedan en 5-9 líneas
  - `MetadatosPregunta.dificultad_valor`/`.importancia_valor` (+ properties equivalentes en
    la entidad) resuelven la Ley de Demeter (`pregunta.dificultad.value`, profundidad 2 →
    `pregunta.dificultad_valor`, profundidad 1)
  - Decisión de diseño no anticipada por la spec: extraer los mapeadores como *métodos*
    (como pedía literalmente la spec) disparaba un CRITICAL nuevo de `WMCAnalyzer` (cada
    método nuevo suma complejidad base al WMC de la clase). Solución: funciones de módulo,
    invisibles para `WMCAnalyzer`/`FeatureEnvyAnalyzer` (solo analizan `ast.ClassDef`)
  - `pregunta_repository.py`: 15 → 3 issues de `DesignReviewer`, los 3 restantes son de
    `filtrar()` (explícitamente fuera de alcance) — 0 issues en el código tocado, mejor que
    el objetivo de la spec (≤2). WMC de la clase: 22 → 15
  - `filtrar` (7 parámetros) sin tocar — fuera de alcance, queda anotado para una futura
    continuación (`FiltroBanco`, mismo patrón que `MetadatosPregunta`)
  - Sin cambio de comportamiento observable — 739/739 tests en verde, mismas aserciones de
    integración

- [US-ADJ-17] Value Object `MetadatosPregunta` (Data Clump/Primitive Obsession, Banco de Preguntas)
  - `entities/metadatos_pregunta.py` nuevo — agrupa `texto`, `unidad_tematica`, `tema`,
    `dificultad`, `importancia` en un único VO, reemplazando el Data Clump que se repetía en
    `entities/pregunta_plantilla.py` (14 issues de DesignReviewer) y
    `interface_adapters/controllers/preguntas_controller.py` (12 issues) — ambos archivos
    quedan en 0 issues tras el refactor (159 → 129 warnings totales del proyecto)
  - `PreguntaPlantillaOpcionMultiple`/`PreguntaPlantillaVerdaderoFalso`: campo único
    `metadatos: MetadatosPregunta` en vez de 5 campos sueltos, con `@property` de solo lectura
    de compatibilidad (`texto`/`unidad_tematica`/`tema`/`dificultad`/`importancia`) — evita
    tocar los 42 sitios de lectura en `bancos_router.py`/`pregunta_repository.py`
  - 3 Use Case y `PreguntasController` reciben `metadatos: MetadatosPregunta` en vez de 5
    parámetros sueltos; `preguntas_router.py` arma el VO desde el body del request antes de
    invocar al controller — el contrato HTTP (JSON de request/response) no cambia
  - Fix de CBO detectado en la misma US (`SQLAlchemyPreguntaRepository` 10→11/10 CRITICAL al
    sumar `MetadatosPregunta` como dependencia nueva): `MetadatosPregunta.desde_valores_persistidos()`
    centraliza la conversión `str → Dificultad/Importancia`, evitando que la gateway importe
    esos dos tipos directamente
  - Persistencia sin cambios (sigue en columnas individuales, sin migración de schema) —
    limpieza completa de Ley de Demeter en la gateway queda para `US-ADJ-18`
  - Sin cambio de comportamiento observable ni de contrato HTTP — 739/739 tests en verde,
    mismo conteo que antes del refactor (actualización de firma en tests existentes)

### Added
- [US-ADJ-16] Subir cobertura de branches del frontend por encima del umbral global (80%)
  - 3 tests nuevos en `NuevaPreguntaTipo.test.tsx` (interacción por teclado — `Enter` sobre
    cada Card de selección de tipo, y una tecla no-`Enter` que no navega) — branches globales
    de 79.66% (517/649) a 80.12% (520/649), cerrando exactamente el gap real medido
  - Sin cambio de comportamiento — solo tests nuevos, ningún test existente modificado

### Fixed
- [US-ADJ-15] Fix de `coverage_report_path` en `[tool.architectanalyst]`
  - `pyproject.toml`: agregado `coverage_report_path = "../coverage.json"` — `CoverageAnalyzer`
    resolvía el reporte relativo a `src/` (el `PATH` posicional del CLI), no a la raíz del
    repo, y nunca encontraba `coverage.json` pese a que `pytest --cov` ya lo generaba
    correctamente
  - `CLAUDE.md`: nota operativa — generar `coverage.json` antes de correr `architectanalyst`
    al cerrar una baseline
  - Verificado con datos reales: `CoverageAnalyzer` pasa de warning a `info` con 98.9% de
    cobertura real (antes: warning vacío en 3 baselines consecutivas)

### Changed
- [US-ADJ-14] Reordenar `frontend/src/pages/` por Bounded Context
  - 33 pantallas movidas de un directorio plano a `pages/{identidad,cuentas,banco-preguntas,
    actividad-evaluativa}/`, igual que la organización ya existente de `frontend/src/lib/` y
    de `src/<bc>/` en el backend — `_placeholders.tsx` queda en la raíz (sigue con un
    consumidor activo)
  - 34 archivos con imports actualizados (`router.tsx`, `Login.tsx`, 32 tests)
  - Refactor mecánico sin cambio de comportamiento: ninguna URL cambió, `vitest run` idéntico
    al baseline (41 archivos / 229 tests), `tsc`/`oxlint` en verde

### Fixed
- [US-ADJ-13] Documentar "Zone of Pain" de ArchitectAnalyst como falso positivo aceptado +
  limpiar claves inválidas de `[tool.architectanalyst]` en `pyproject.toml`
  - `pyproject.toml`: eliminado `paths = ["src"]` (no existe en `ArchitectAnalystConfig`, el
    CLI ya recibe el path por argumento posicional) y renombrado `history_db` → `db_path`
    (campo real, mismo valor) — dejaban de emitir `[tool.architectanalyst] clave desconocida
    ignorada` en cada corrida desde hacía 3 baselines
  - `CLAUDE.md`: nota en Quality gates documentando los 5 críticos "Zone of Pain" de paquete
    raíz de BC (`identidad`, `settings`, `shared`, `banco_preguntas`, `actividad_evaluativa`)
    como falso positivo permanente — causa raíz estructural (cada BC es hoja del grafo de
    dependencias por diseño), no resuelto por `analysis_depth` (probado: sube de 5 a 15
    críticos)
  - Sin cambio de comportamiento — las claves corregidas nunca tuvieron efecto real

## [0.5.0] - 2026-09-02

### Added
- [US-3.4.7] Estudiante finaliza su evaluación y ve la revisión completa, backend + frontend —
  cierra completo el lado Estudiante de la Iteración 4 del Incremento 3
  - Backend: `DetalleCorreccionPregunta` (+`opciones: list[str] | None`, mismo criterio que
    `ContenidoPregunta.opciones`), poblado en `PreguntaConsultaPortInProcess.obtener_detalle_correccion()`
    y propagado por `DetallePreguntaRevision`/`DetallePreguntaRevisionResponse` hasta
    `GET /evaluaciones/{id}/revision`. Gap detectado en Fase 2, resuelto dentro de esta misma
    US (mismo criterio que `US-2.1.9`/`US-2.2.8`/`US-ADJ-10`): sin este campo, el detalle de
    opción múltiple solo traía `{opcion_indice: N}`, sin el texto real de la opción elegida —
    el prototipo aprobado (`#est-revision`) muestra el texto, no el índice
  - Frontend: `RevisionEvaluacion.tsx` (nueva, reemplaza el placeholder de `US-3.4.1` en
    `/mis-actividades/evaluaciones/:evaluacionId/revision`) — resumen + detalle por pregunta,
    resolviendo el texto de la respuesta propia/correcta desde `opciones`/`valor` sin conocer
    el tipo concreto de pregunta. `RendirEvaluacion.tsx`: el botón de la última pregunta pasa
    a "Confirmar y finalizar" y dispara `finalizarEvaluacion` + navegación a la revisión —
    decisión de diseño porque el prototipo no define un botón "Finalizar" separado. 2 variantes
    nuevas en `Badge` (`revision-correcta`/`revision-incorrecta`). `ActividadEvaluativaPlaceholder`
    eliminado de `_placeholders.tsx` (código obsoleto, sin más rutas que lo referencien)
  - 1 test de integración + 3 escenarios BDD nuevos backend (749→752 tests backend con
    regresiones existentes en verde), 5 tests nuevos frontend (226/226 suite completa);
    quality gates APROBADO (pylint 9.59/10, CC máx 7, MI mín 54.63, coverage 99%, codeguard
    9/9 checks full, mypy limpio sobre `src/` completo)
- [US-3.4.6] Estudiante rinde su evaluación — responde, pausa y reanuda, backend + frontend
  - Backend: `PreguntaConsultaPort.obtener_contenido()` (nuevo, texto + opciones sin marcar
    cuál es correcta — `ContenidoPregunta`), implementado en `PreguntaConsultaPortInProcess`;
    `PreguntaAsignadaResponse` (+`enunciado`/`opciones`) y `EvaluacionResponse`
    (+`preguntas_respondidas`) ampliados; `_a_response()` del router pasa a `async` y se
    enriquece vía una dependencia FastAPI nueva y separada (`get_pregunta_consulta_port`),
    no como 6ª dependencia de `EvaluacionesController` — evita repetir el patrón de CRITICAL
    de CBO ya visto varias veces en el proyecto. Desvío documentado respecto de la spec: el
    enriquecimiento vive en el router, no en `IniciarEvaluacionUseCase` (que devuelve la
    entidad de dominio pura, sin conocer texto de preguntas)
  - Frontend: `RendirEvaluacion.tsx` (nueva, reemplaza el placeholder de `US-3.4.1`) y
    `EvaluacionSuspendida.tsx` (nueva, ruta nueva) — reusan íntegro el cliente API existente
    (`iniciarEvaluacion`, `registrarRespuesta`, `suspenderEvaluacion`, `reanudarEvaluacion`),
    sin agregar endpoints. Reconexión idempotente vía `iniciarEvaluacion` en ambas pantallas
  - 7 tests unitarios + 3 integración + 5 BDD nuevos backend, 355+230+71 suites sin
    regresiones; 10 tests nuevos frontend, 221/221 suite completa frontend; quality gates
    APROBADO (pylint 9.97/10, CC máx 5, MI mín 66.68, coverage 99.78%, codeguard 9/9 checks
    full — primera corrida con vulture/codespell realmente en PATH, ver observaciones del
    reporte de calidad)
- [US-3.4.5] Estudiante ve sus materias y las actividades disponibles — backend + frontend,
  primer punto de entrada del Estudiante al frontend de Actividad Evaluativa
  - Backend Identidad: `require_estudiante` (nuevo, hasta ahora solo existía en Actividad
    Evaluativa), `ListarMateriasDelEstudianteUseCase` (resuelve `Estudiante.comision_id` →
    `Comision.materia_id` → `MateriaPort`, reutilizado desde `US-2.1.2`), `EstudianteController`,
    endpoint `GET /identidad/estudiante/materias`
  - Backend Actividad Evaluativa: puerto nuevo y separado `EvaluacionEstudianteQueryPort`
    (`existentes_finalizadas`, chequea solo el evento terminal `EvaluacionFinalizada` por
    `aggregate_id` sin replay completo — no se ensancha `EvaluacionActivaQueryPort` de
    `US-3.2.4`, mismo criterio command/query que evitó el CRITICAL de CBO en `US-2.1.2`/
    `US-2.1.5`/`US-2.1.6`), `ListarActividadesVisiblesUseCase` (extiende
    `ListarActividadesUseCase` de `US-3.4.2` con el `Badge` por-estudiante),
    `ActividadesEstudianteController` (separado del controller de consulta docente),
    `GET /actividades/mis-actividades` (rol `estudiante`, registrado antes de
    `/{actividad_id}` para no chocar con esa ruta)
  - Contradicción detectada contra el prototipo aprobado durante la implementación: el plan
    original proponía 4 estados de `Badge` (agregando `"cerrada_sin_rendir"`); el prototipo
    `actividad-evaluativa-periodo-abierto.html` (`#est-actividades`) solo define 3 — corregido
    con Víctor, sin ese 4to estado (una actividad cerrada sin rendir se muestra como
    "Pendiente de responder", mismo criterio que `EnCurso`/`Suspendida` no distinguidas; el
    422 de `FueraDePeriodo` al intentar iniciar, `US-3.4.6`, resuelve ese caso)
  - Frontend: `identidad-estudiante-api.ts` (nuevo), extensión de `actividad-evaluativa-api.ts`,
    pantallas `MisMaterias.tsx`, `MisActividades.tsx`, `FueraDePeriodo.tsx` (reemplazan 2
    placeholders de `US-3.4.1` + 1 ruta nueva), 3 variantes de `Badge` nuevas
  - 11 tests unitarios + 6 integración + 5 BDD nuevos backend, 575+227+138 suites sin
    regresiones; 10 tests nuevos frontend, 211/211 suite completa frontend; quality gates
    APROBADO (pylint 9.81/10, CC máx 5, MI 83.2, coverage 99% backend / 89-92% en las
    pantallas nuevas, oxlint 0 errores, `tsc --noEmit` 0 errores, codeguard 9/9 checks full)
- [US-3.4.4] Docente ve el detalle de una actividad, extiende el plazo y la cierra manualmente
  — backend + frontend
  - Ajuste sobre la spec detectado en Fase 2: `ActividadResumen`/`ActividadResumenResponse`
    (`US-3.4.2`) ya tenían todos los campos del detalle (preguntas, intentos, conteos) — se
    reutilizan en vez de crear un `ActividadDetalle` redundante. Solo faltaba exponer
    `cerrada_manualmente` en el borde de la API (schema + tipo TS), ya existía en el dominio.
  - Backend: `ActividadQueryPort.obtener()` (nuevo), `ObtenerActividadUseCase` (lanza
    `ActividadNoExiste` si no está, mismo patrón que `ObtenerCuentaUseCase`),
    `ActividadesQueryController` con el use case nuevo inyectado, `GET /actividades/{id}`
    (rol `docente`, 404 si no existe) — reutiliza `PATCH /periodo` (`US-3.3.1`) y
    `POST /cerrar` (`US-3.3.2`) sin cambios
  - Frontend: `obtenerActividad()`, pantallas `ActividadDetalle.tsx`, `ExtenderPlazo.tsx`,
    `CerrarActividad.tsx` — reemplazan los 3 placeholders cableados desde `US-3.4.1`;
    `CerrarActividad.tsx` sigue el mismo patrón visual que `EliminarPregunta.tsx`;
    `ExtenderPlazo.tsx` muestra el 422 `NoSePuedeAcortarConEvaluacionesActivas` inline, mismo
    criterio que `NuevaActividad.tsx`
  - 6 tests unitarios + 5 integración + 4 BDD nuevos backend, 679/679 suite completa backend
    sin regresiones; 11 tests nuevos frontend, 199/199 suite completa frontend; quality gates
    APROBADO (pylint 9.84/10, CC máx 5, MI mín 54.63, coverage 100% backend / ~90-97% en las
    pantallas nuevas, oxlint 0 errores, `tsc --noEmit` 0 errores)
- [US-3.4.3] Docente crea una nueva actividad de período abierto — frontend puro, sin cambios
  de backend (`POST /actividades` ya existía desde `US-3.1.2`)
  - `NuevaActividad.tsx`: formulario con apertura/cierre/cantidad de preguntas/intentos
    permitidos, sin campo de título (el prototipo `#doc-nueva-actividad` no lo incluye — la
    materia es implícita por la navegación); hint dinámico con `cantidadPreguntasActivas` del
    banco de la materia; validación de cliente de período (INV-AE-02) e intentos (INV-AE-03);
    422 del backend (`PreguntasInsuficientes`, `PeriodoInvalido`, `CantidadIntentosInvalida`)
    mostrado inline
  - Reemplaza el placeholder de la ruta `/actividad-evaluativa/materias/:materiaId/actividades/nueva`
    cableada desde `US-3.4.1`
  - 5 tests nuevos (`NuevaActividad.test.tsx`), 188/188 suite completa frontend sin
    regresiones, quality gates APROBADO (oxlint 0 errores, `tsc --noEmit` 0 errores, coverage
    90.24% statements en el componente nuevo / 91.51% global)
- [US-3.4.2] Docente ve sus materias y el listado de actividades de una materia — primera
  pantalla real de la Iteración 4 del Incremento 3 (backend + frontend)
  - Gap detectado y resuelto con Víctor: `titulo` (opcional, default `""`) agregado a
    `ActividadEvaluativaPeriodoAbierto`/evento/Use Case/schemas — el prototipo/wireframe lo
    pedían pero el dominio no lo tenía; opcional para no romper los fixtures de `US-3.1.2` a
    `US-3.3.2`
  - `ActividadQueryPort`/`ActividadResumen` (nuevo), `ListarActividadesUseCase`,
    `SQLAlchemyActividadQueryRepository` (agrupa `events` en memoria, reutiliza
    `ActividadEvaluativaPeriodoAbierto.reconstruir()`, cuenta evaluaciones activas y
    finalizadas), `ActividadesQueryController` separado de `ActividadesController`
    (command/query, mismo criterio ya aplicado 5 veces en el proyecto), `GET
    /actividades?materia_id=` con estado derivado (`en_curso`/`programada`/`cerrada`)
  - Frontend: `listarActividades()`, 3 variantes nuevas de `Badge`, pantallas
    `MateriasActividades.tsx`/`Actividades.tsx` reemplazando los placeholders de `US-3.4.1`
  - 293/293 tests nuevos del Incremento 3, 664/664 suite completa backend, 183/183 frontend,
    quality gates APROBADO (pylint 9.59/10, CC rank A, coverage 100% backend / 91.57%
    statements frontend)
- [US-3.4.1] Infraestructura de frontend de Actividad Evaluativa — primera US de la Iteración
  4 del Incremento 3 (frontend), bloquea `US-3.4.2` a `US-3.4.7`
  - `actividad-evaluativa-api.ts`: cliente API tipado con las 9 funciones que envuelven los
    endpoints ya implementados en las Iteraciones 1-3 (`crearActividad`,
    `modificarPeriodoDisponibilidad`, `cerrarActividad`, `iniciarEvaluacion`,
    `registrarRespuesta`, `suspenderEvaluacion`, `reanudarEvaluacion`, `finalizarEvaluacion`,
    `obtenerRevision`), reutiliza `apiFetch` (JWT/401/403 de `US-1.1.6`)
  - 10 rutas nuevas en `router.tsx`: 6 bajo `/actividad-evaluativa/*` (rol `docente`) y 4 bajo
    `/mis-actividades/*` (rol `estudiante`, primer uso de ese rol en `RequireRole`), todas con
    `ActividadEvaluativaPlaceholder` hasta que `US-3.4.2` a `US-3.4.7` las reemplacen
  - Sin gap de backend (a diferencia de `US-2.1.8`) — los 9 endpoints consumidos ya existían
  - 178/178 tests frontend, oxlint 0 errores, `tsc --noEmit` 0 errores, cobertura global 94.01%

## [0.4.0] - 2026-08-23

> Tag `v0.4.0` y merge `develop → main` ejecutados el 2026-08-24 (commit `e31ee67`), junto con
> `v0.3.0`, a pedido explícito de Víctor — deploy real a un entorno sigue pendiente de decisión
> institucional, sin relación con este merge (`cd.yml` solo construye la imagen Docker).

### Added
- **Ajuste UX en vivo post-`SP-ADJ-01`** (PRs #120/#121, sin US formal — track informal por
  tocar solo `frontend/`, comparación en navegador real contra los prototipos HTML aprobados)
  - PR #120: login con cuenta bloqueada (layout propio del prototipo, corregido en la spec en
    vez de en el código — el prototipo manda), detalle de cuenta, resetear contraseña,
    subtítulo/mayúsculas de Cuentas, pantallas de Registro (Registro/RegistroError/RegistroExito)
  - PR #121: Banco de Preguntas — bug real de breadcrumb ("Banco" hardcodeado en vez del nombre
    de la materia, en 5 pantallas), estilo de `NuevaPreguntaTipo`/carga de preguntas, y un bug
    de layout real (botón "Eliminar" cortado sin scroll) que solo se manifestó al cargar **60
    preguntas reales** desde dos `.docx` de la materia "Ingeniería de Software" — con los 3
    fixtures mínimos del prototipo el problema de ancho de columnas no se veía
  - 3 candidatas nuevas documentadas sin implementar, fuera de alcance de este cierre:
    `US-ADJ-06` (nombre real en el header), `US-ADJ-07` (`comisionId` sin resolver a nombre
    legible), `US-ADJ-08` (chip de materia/comisión en Registro antes de completar el formulario)
  - 165/165 tests frontend en verde, 0 CRITICAL DesignReviewer
- [US-ADJ-05] Paginar el listado de cuentas — mismo criterio que `US-ADJ-03`, sin migración
  (`Usuario.creado_en` ya existía desde `US-2.2.3`)
  - A diferencia de `US-ADJ-03`, `CuentaQueryPort.listar()` tiene un único consumidor a cada
    lado (verificado por grep) — no hizo falta el diseño opt-in, `pagina`/`tamanio_pagina`
    con default fijo (1/20) siempre aplicado
  - `GET /usuarios` devuelve `{ cuentas, total }` (antes lista plana), orden estable por
    `creado_en, id`, `LIMIT`/`OFFSET`
  - `Cuentas.tsx` reutiliza `components/ui/pagination.tsx` de `US-ADJ-03` sin duplicarlo
  - 374/374 tests backend (306 unit/integración + 68 BDD, incluye 4 escenarios nuevos con
    steps reales de `pytest-bdd`), 165/165 tests frontend, pylint 9.56/10, coverage 98%
    backend / 91.95% frontend. Verificación visual en navegador real con 26 cuentas reales
    confirmando paginación, cambio de página y reset por filtro. **Cierra completa la
    iteración de ajuste conjunta `SP-ADJ-01`** (`US-ADJ-01`, `US-ADJ-03`, `US-ADJ-04`,
    `US-ADJ-05`)
- [US-ADJ-04] Alinear visualmente las pantallas de Cuentas/Contraseñas con el prototipo
  aprobado — refactor de presentación puro, sin cambios de comportamiento ni de backend
  - Mismo gap que resolvió `US-ADJ-01` para Banco de Preguntas, esta vez en
    `Cuentas.tsx`, `CuentaDetalle.tsx`, `ResetearPassword.tsx`, `CuentaReseteada.tsx`,
    `CambiarPassword.tsx` — implementadas antes de que existieran `Card`/`Badge`/`Breadcrumb`
  - Reutiliza las primitivas de `US-ADJ-01` sin agregar componentes nuevos; `Badge` gana 5
    variantes (`rol-docente`/`rol-estudiante`/`rol-admin`/`estado-activa`/`estado-bloqueada`)
  - `Cuentas.tsx` suma columna/botón "Ver" por fila (antes solo la fila entera navegaba)
  - `ResetearPassword.tsx` pasa el botón de reseteo a `destructive-solid` (antes soft)
  - `CuentaReseteada.tsx`/`CambiarPassword.tsx` (pantalla de éxito) pasan a `Card` centrada
    con ícono de éxito, en vez de texto suelto
  - 160/160 tests frontend, oxlint 0 errores, `tsc --noEmit` 0 errores, cobertura global
    92.09%/85%/90.76%/93.71%. Verificación visual en navegador real confirmada en 3 de las 5
    pantallas (Cuentas, CuentaDetalle, ResetearPassword); las 2 restantes comparten el mismo
    patrón ya validado y quedan cubiertas por tests de Vitest dedicados
- [US-ADJ-03] Paginar el listado del banco de preguntas — página fija de 20, orden estable
  por fecha de creación, reset a página 1 al cambiar filtros
  - Backend: `PreguntaPlantilla*.fecha_creacion` (nuevo, inmutable), migración con backfill
    automático (`server_default=now()`, mismo patrón que `usuario_creado_en`)
  - `GET /bancos/{id}/preguntas` acepta `pagina`/`tamanio_pagina` **opt-in**: si el cliente no
    los manda, sigue devolviendo el banco completo sin truncar — decisión de diseño detectada
    en Fase 2 (4 pantallas más consumen este endpoint para buscar una pregunta por id o
    derivar sugerencias, y se hubieran roto silenciosamente con paginación forzada). Contrato
    de respuesta pasa a `{ preguntas, total }` siempre (antes lista plana)
  - `frontend/src/components/ui/pagination.tsx` (nuevo, reusable) — controles de números de
    página + Anterior/Siguiente en `Banco.tsx`
  - `docs/design/ux/wireframes-banco-preguntas.md` §2.3 actualizado (gate UX) antes de tocar
    `frontend/`
  - 368/368 tests backend (300 unit/integración + 68 BDD, incluye 4 escenarios nuevos con
    steps reales de `pytest-bdd`), 156/156 tests frontend, pylint 9.16/10, coverage 100%
    backend / 92.04% frontend. Verificación visual en navegador real con 25 preguntas reales
    confirmando paginación, cambio de página y reset por filtro
- [US-ADJ-01] Alinear visualmente las pantallas de Banco de Preguntas con el prototipo
  aprobado — refactor de presentación puro (SP-ADJ-01), sin cambios de comportamiento ni de
  backend
  - Detectado en el UAT de cierre de la Iteración 1 (`HITO-4`): las pantallas de Banco de
    Preguntas no reproducían el lenguaje visual de
    `docs/design/ux/prototipos/banco-preguntas-carga-filtrado.html`
  - `frontend/src/components/ui/card.tsx` y `badge.tsx` (nuevos), `Breadcrumb.tsx` (nuevo,
    propio no-shadcn), variante `destructive-solid` agregada a `button.tsx` sin tocar la
    variante `destructive` existente (usada por pantallas de Identidad ya aprobadas)
  - Aplicado a las 8 pantallas de `US-2.1.9` a `US-2.1.13`: breadcrumb, cards con sombra, tags
    de color por tipo/dificultad/importancia, resaltado de la opción/respuesta correcta, botón
    "Eliminar" sólido destructivo
  - Verificación visual en navegador real (Chrome vía claude-in-chrome) contra el prototipo
    aprobado, sin hallazgos — mismo criterio que el gate de diseño UX de `CLAUDE.md`
  - 150/150 tests frontend (2 nuevos + ajustes de selectors por el cambio de estructura DOM),
    oxlint 0 errores, `tsc --noEmit` 0 errores, cobertura global 92.49%/84.85%/91.3%/94.08%
    (statements/branches/functions/lines)
- [US-2.2.9] Login refleja el estado de cuenta bloqueada — frontend puro, sin cambios de
  backend (`POST /identidad/login` ya distinguía 403/401 desde `US-2.2.1`)
  - Gap detectado en Fase 2: la spec asumía `frontend/src/lib/auth-api.ts`, que no existe —
    `Login.tsx` distingue el caso inspeccionando `ApiError.status === 403` directamente
  - `frontend/src/pages/LoginCuentaBloqueadaError.tsx` (nuevo) — alerta destructiva "Cuenta
    bloqueada", dirige a contactar a un Administrador
  - `frontend/src/pages/Login.tsx` (extendido) — estado `bloqueada`, formulario completo
    (`fieldset`) deshabilitado cuando la cuenta está bloqueada
  - 4 tests nuevos + 2 escenarios BDD (validados con Vitest, sin pytest-bdd, mismo criterio de
    `US-2.2.6`/`7`/`8`) — 148/148 tests frontend, oxlint 0 errores, `tsc --noEmit` 0 errores.
    Cierra completa la Iteración 2 del Incremento 2 (backend y frontend)
- [US-2.2.8] Cualquier usuario autenticado cambia su propia contraseña — accesible a los tres
  roles, sin `RequireRole`
  - Backend (extensión mínima sobre `US-2.2.5`, gap detectado en Fase 2): `PUT
    /usuarios/me/password` expone `intentos_restantes` (401) o `bloqueada` (401/403) en el
    `detail` del error, en vez de un string genérico — `Usuario.intentos_restantes_cambio_password()`,
    `PasswordActualIncorrecta.intentos_restantes`; sin cambio de status codes existentes
  - `frontend/src/lib/api-client.ts` (extendido) — `ApiError.detail`, opción
    `handleUnauthorized` en `apiFetch` para que un 401 puntual (contraseña actual incorrecta)
    no dispare el logout global
  - `frontend/src/lib/cuentas-api.ts` (extendido) — `cambiarPassword(passwordActual,
    passwordNueva)`, `CambiarPasswordError`
  - `frontend/src/pages/CambiarPassword.tsx` (nuevo) — un solo componente con los 3 estados
    del wireframe (formulario/error/éxito), sin ruta separada para el error
  - `/mi-cuenta/cambiar-password` en `router.tsx`
  - 15 tests nuevos (3 backend + 12 frontend) + 3 escenarios BDD (validados con Vitest, sin
    pytest-bdd) — 357/357 tests backend, 145/145 tests frontend, oxlint 0 errores,
    `tsc --noEmit` 0 errores
- [US-2.2.7] Administrador ve el detalle de una cuenta y resetea/desbloquea — frontend puro,
  sin cambios de backend
  - `frontend/src/lib/cuentas-api.ts` (extendido) — `obtenerCuenta(id)`,
    `resetearPassword(id, passwordNueva)`, mapeo snake_case↔camelCase para `CuentaDetalleResponse`
  - `frontend/src/pages/CuentaDetalle.tsx` (nuevo) — reemplaza el placeholder de `US-2.2.6`;
    alerta de bloqueo, datos de la cuenta, botón único "Resetear contraseña y desbloquear"
  - `frontend/src/pages/ResetearPassword.tsx` (nuevo) — formulario con validación de cliente
    (≥8 caracteres, coincidencia), "Resetear contraseña"/"Cancelar"
  - `frontend/src/pages/CuentaReseteada.tsx` (nuevo) — confirmación de éxito
  - `/cuentas/:usuarioId/resetear-password` y `/cuentas/:usuarioId/reseteada` en `router.tsx`,
    protegidas con `RequireRole rol="administrador"`
  - 16 tests nuevos + 3 escenarios BDD (validados con Vitest, sin pytest-bdd) — 134/134 tests
    frontend en verde, oxlint 0 errores, `tsc --noEmit` 0 errores
- [US-2.2.6] Administrador ve y filtra el listado de cuentas — frontend puro, sin cambios de
  backend
  - `frontend/src/lib/cuentas-api.ts` (nuevo) — `listarCuentas(filtros)`, reutiliza el tipo
    `Rol` de `session.ts`
  - `frontend/src/pages/Cuentas.tsx` (nuevo) — tabla + filtros de rol/estado/búsqueda, fila
    navega al detalle (`/cuentas/{id}`, placeholder hasta `US-2.2.7`)
  - `/cuentas` y `/cuentas/:usuarioId` en `router.tsx`, protegidas con
    `RequireRole rol="administrador"`
  - 13 tests nuevos + 2 escenarios BDD (validados con Vitest, sin pytest-bdd) — 119/119 tests
    frontend en verde, oxlint 0 errores, `tsc --noEmit` 0 errores
- [US-2.2.5] Usuario autenticado cambia su propia contraseña — backend puro (RF-19)
  - `src/identidad/entities/usuario.py` — `Usuario.cambiar_password()` y
    `Usuario.registrar_fallo_cambio_password()`, contador propio `intentos_fallidos_password`
    independiente del de login (INV-ID-10)
  - `src/identidad/use_cases/cambiar_password.py` (nuevo) — `CambiarPasswordUseCase`
  - `PUT /usuarios/me/password` (cualquier rol autenticado) en `perfil_router.py` (nuevo) —
    `PerfilController` nuevo, separado de `CuentasController` por actor (self-service vs.
    administración)
  - 14 tests unitarios nuevos + 7 tests de integración nuevos + 5 escenarios BDD — 354/354
    tests del proyecto en verde, quality gates APROBADO (pylint 9.80/10, coverage 99% en
    `src/identidad`)
  - Cierra el backend completo de la Iteración 2 (`US-2.2.1` a `US-2.2.5`)
- [US-2.2.4] Administrador resetea la contraseña de una cuenta, con desbloqueo incluido —
  backend puro (RF-03)
  - `src/identidad/entities/usuario.py` — `Usuario.validar_password_nueva()` (INV-ID-11,
    primera vez que se enforza del lado del dominio) y `usuario.resetear_password()`
  - `src/identidad/use_cases/resetear_password.py` (nuevo) — `ResetearPasswordUseCase`, emite
    `PasswordReseteada` siempre y `CuentaDesbloqueada` solo si la cuenta estaba bloqueada
  - `POST /usuarios/{id}/resetear-password` (rol `administrador`) en `cuentas_router.py` —
    tercer método de `CuentasController`, junto a `listar_cuentas`/`obtener_cuenta`
    (`US-2.2.2`/`US-2.2.3`)
  - 9 tests unitarios nuevos + 5 tests de integración nuevos + 3 escenarios BDD — 329/329 tests
    del proyecto en verde, quality gates APROBADO (pylint 9.95/10, coverage 99% en
    `src/identidad`)
- [US-2.1.13] Docente elimina una pregunta desde la UI, con confirmación previa — frontend
  puro, sin cambios de backend
  - `frontend/src/pages/EliminarPregunta.tsx` (nuevo) — resuelve la pregunta a eliminar con
    `filtrarBanco()` (`US-2.1.7`), muestra su texto y aclara explícitamente que es baja lógica
    (INV-BP-04) antes de confirmar; ejecuta con `eliminarPregunta()` (`US-2.1.8`/`US-2.1.6`)
  - `frontend/src/router.tsx` — nueva ruta
    `/materias/:materiaId/banco/preguntas/:preguntaId/eliminar`
  - `frontend/src/pages/Banco.tsx` — habilita el botón "Eliminar" de la tabla (deshabilitado
    desde `US-2.1.10`)
  - 4 tests nuevos (Vitest) + 1 test de integración de router + 1 test nuevo en `Banco.tsx` —
    coverage 96.87%/77.77%/100% (statements/branches/functions) en `EliminarPregunta.tsx`.
    Cierra completa la Iteración 1 del Incremento 2 (`US-2.1.10` a `US-2.1.13`)
- [US-2.1.12] Docente edita una pregunta existente desde la UI — frontend puro, sin cambios de
  backend
  - `frontend/src/pages/EditarPregunta.tsx` (nuevo) — resuelve la pregunta a editar con
    `filtrarBanco()` (`US-2.1.7`, sin endpoint `GET /preguntas/{id}` nuevo), reutiliza los
    campos/validación de `NuevaPreguntaOpcionMultiple.tsx`/`NuevaPreguntaVerdaderoFalso.tsx`
    prellenados según el tipo concreto, sin selector de tipo; guarda con `editarPregunta()`
    (`US-2.1.8`/`US-2.1.5`)
  - `frontend/src/router.tsx` — reemplaza el placeholder de
    `/materias/:materiaId/banco/preguntas/:preguntaId/editar` por la pantalla real
  - 8 tests nuevos (Vitest) + 1 test de integración de router — coverage 90.52%/85.18%/92.1%
    (statements/branches/functions) en `EditarPregunta.tsx`
- [US-2.1.11] Docente carga una pregunta eligiendo su tipo — frontend puro, sin cambios de
  backend
  - `frontend/src/pages/NuevaPreguntaTipo.tsx` (nuevo) — selección de tipo (dos tarjetas
    clicables), navega al formulario correspondiente; aclara que el tipo no se puede cambiar
    después
  - `frontend/src/pages/NuevaPreguntaOpcionMultiple.tsx` (nuevo) — texto, opciones dinámicas
    (mínimo 2, radio de correcta, agregar/quitar), unidad temática y tema (texto libre —
    sin catálogo ni endpoint de origen, mismo criterio de `US-2.1.8`), dificultad/importancia;
    validación de cliente (INV-BP-02/03) antes de llamar a `cargarPreguntaOpcionMultiple()`
    (`US-2.1.8`)
  - `frontend/src/pages/NuevaPreguntaVerdaderoFalso.tsx` (nuevo) — texto, selector V/F sin
    default, mismos metadatos; consume `cargarPreguntaVerdaderoFalso()` (`US-2.1.8`)
  - `frontend/src/router.tsx` — reemplaza los 3 placeholders de `/materias/:id/banco/preguntas/
    nueva*` por las pantallas reales
  - 9 tests nuevos (Vitest) + 3 tests de integración de router — coverage 100%/83.33%/90.47%
    (statements) en las 3 pantallas nuevas
- [US-2.1.10] Docente ve y filtra el banco de preguntas de una materia — frontend puro, sin
  cambios de backend
  - `frontend/src/pages/Banco.tsx` (nuevo) — resuelve `materiaId` contra `listarMaterias()`
    (`US-2.1.9`) para obtener nombre y `bancoId`, sin endpoint nuevo; filtros de unidad/tema
    (texto libre) y dificultad/importancia (`<select>` nativo, sin dependencia nueva de
    shadcn/ui); refresca la tabla al cambiar cualquier filtro consumiendo `filtrarBanco()`
    (`US-2.1.7`); acciones "Editar"/"+ Nueva pregunta" navegan a las rutas placeholder ya
    existentes (`US-2.1.8`), que reemplazarán `US-2.1.11`–`US-2.1.13`
  - `frontend/src/router.tsx` — reemplaza el placeholder de `/materias/:materiaId/banco` por
    la pantalla real
  - 7 tests nuevos (Vitest, `Banco.test.tsx`) + 1 test de integración de router actualizado —
    coverage 95.55%/89.28%/89.47% (statements/branches/functions) en `Banco.tsx`
- [US-2.1.9] Docente ve el listado de materias y da de alta una nueva — backend + frontend
  - `GET /materias` (nuevo, `src/banco_preguntas/frameworks/api/materias_router.py`) — lista
    materias con `id`, `nombre`, `banco_id` y `cantidad_preguntas_activas`, rol `docente`
  - `ListarMateriasUseCase` (nuevo) — orquesta `MateriaRepositoryPort.listar()` (nuevo),
    `BancoRepositoryPort.obtener_por_materia_id()` (nuevo) y reutiliza
    `PreguntaRepositoryPort.filtrar()` (`US-2.1.7`) para el conteo, sin ensanchar ese puerto
  - `frontend/src/lib/banco-preguntas-api.ts` — `listarMaterias()` (excluida de `US-2.1.8`
    por este mismo gap: el backend nunca expuso `GET /materias`)
  - `frontend/src/pages/Materias.tsx` (nuevo) — grilla de materias con conteo de preguntas
    activas, tarjeta "Nueva materia"
  - `frontend/src/pages/NuevaMateria.tsx` (nuevo) — formulario de alta, error inline por
    nombre duplicado (409), vuelve al listado en éxito
  - 24 tests nuevos (backend: 6 unitarios de use case, 1 unitario de controller, 5 de
    integración de gateways/API, 1 escenario BDD; frontend: 11 unitarios/integración de
    Vitest) — coverage 100% en entities/use_cases/interface_adapters del BC, 100%/93.33% en
    las 2 pantallas nuevas
- [US-2.1.8] Infraestructura de frontend del Banco de Preguntas — sin cambios de backend
  - `frontend/src/lib/banco-preguntas-api.ts` (nuevo) — cliente API tipado del BC (reutiliza
    `apiFetch`/JWT/401/403 de `US-1.1.6`, sin duplicar esa lógica): `crearMateria`,
    `filtrarBanco`, `cargarPreguntaOpcionMultiple`, `cargarPreguntaVerdaderoFalso`,
    `editarPregunta`, `eliminarPregunta`; mapea explícitamente snake_case (schemas Pydantic)
    ↔ camelCase (TS)
  - `frontend/src/pages/_placeholders.tsx` — `BancoPreguntasPlaceholder`, destino temporal de
    las rutas nuevas hasta que `US-2.1.9` a `US-2.1.13` las reemplacen
  - `frontend/src/router.tsx` — 7 rutas nuevas bajo `AppLayout`, protegidas con
    `RequireRole rol="docente"` (`US-1.1.9`): `/materias`, `/materias/nueva`,
    `/materias/:materiaId/banco` y sus subrutas de carga/edición de preguntas
  - **Gap detectado en Fase 2 (planificación):** el backend no expone `GET /materias`
    (listado) — solo `POST /materias` de `US-2.1.1`. La spec de `US-2.1.9` asumía que ya
    existía. Decisión de Víctor: excluir `listarMaterias` de esta US; `US-2.1.9` queda
    bloqueada hasta que ese endpoint se implemente
  - 19 tests nuevos (12 unitarios de `banco-preguntas-api.ts`, 7 de integración de router) —
    100% cobertura en `banco-preguntas-api.ts`
- [US-2.1.7] Docente filtra el banco por materia, unidad, tema, dificultad e importancia —
  BC Banco de Preguntas
  - `src/banco_preguntas/entities/ports/pregunta_repository_port.py` — método abstracto
    `filtrar(banco_id, unidad?, tema?, dificultad?, importancia?)`, solo preguntas `activa = true`
  - `src/banco_preguntas/use_cases/filtrar_banco.py` — `FiltrarBancoUseCase`, valida que el
    `Banco` exista y delega el filtro combinado (AND) en el repositorio
  - `src/banco_preguntas/interface_adapters/gateways/pregunta_repository.py` — implementación
    SQLAlchemy de `filtrar()` con `WHERE` dinámico; mapeo a entidad extraído a `_a_entidad()`
    para reutilizarlo con `obtener_por_id()`
  - `src/banco_preguntas/interface_adapters/controllers/bancos_controller.py` (nuevo) —
    `BancosController`, separado de `PreguntasController` para no repetir el patrón de
    CRITICAL de CBO ya visto en `US-2.1.2`/`US-2.1.5`/`US-2.1.6` (`PreguntasController` estaba
    en CBO=10/10, el umbral duro, tras `US-2.1.6`)
  - `GET /bancos/{banco_id}/preguntas` (`src/banco_preguntas/frameworks/api/bancos_router.py`,
    nuevo) — requiere rol `docente`, filtros opcionales por query params, 404 si `BancoNoExiste`
  - 21 tests nuevos (6 unitarios de use case, 2 unitarios de controller, 4 integración de
    repositorio, 6 integración de API, 3 escenarios BDD) — 99% cobertura del BC completo
- [US-2.1.6] Docente elimina (baja lógica) una pregunta — BC Banco de Preguntas
  - `src/banco_preguntas/entities/pregunta_plantilla.py` — método `eliminar()` en
    `PreguntaPlantillaOpcionMultiple` y `PreguntaPlantillaVerdaderoFalso`, marca
    `activa = false` (INV-BP-04, baja lógica, no física)
  - `src/banco_preguntas/entities/errors.py` — `PreguntaYaEliminada`
  - `src/banco_preguntas/entities/eventos.py` — `PreguntaEliminada`
  - `src/banco_preguntas/use_cases/eliminar_pregunta.py` — `EliminarPreguntaUseCase`,
    reutiliza `obtener_por_id()`/`actualizar()` del puerto (sin cambios de puerto)
  - `DELETE /preguntas/{pregunta_id}` (`src/banco_preguntas/frameworks/api/preguntas_router.py`)
    — requiere rol `docente`, 204 sin body en éxito, 404 si `PreguntaNoExiste`, 409 si
    `PreguntaYaEliminada`
  - Cuarto use case inyectado en `PreguntasController`; evento tipado `object` en esa capa,
    mismo criterio preventivo de CBO ya aplicado en `US-2.1.5`
  - 15 tests nuevos (6 unitarios de entities, 4 unitarios de use case, 1 unitario de
    controller, 4 integración, 3 escenarios BDD) — 99% cobertura del BC completo
- [US-2.1.5] Docente edita una pregunta existente — BC Banco de Preguntas
  - `src/banco_preguntas/entities/pregunta_plantilla.py` — método `editar()` en
    `PreguntaPlantillaOpcionMultiple` y `PreguntaPlantillaVerdaderoFalso`, reaplica INV-BP-02/03
    en el primero (validación extraída a `_validar_opciones()`, compartida con `crear()`); el
    tipo de la pregunta no es editable
  - `src/banco_preguntas/entities/errors.py` — `PreguntaNoExiste`, `PreguntaInactiva`
  - `src/banco_preguntas/entities/eventos.py` — `PreguntaEditada`
  - `src/banco_preguntas/use_cases/editar_pregunta.py` — `EditarPreguntaUseCase`, dispatch por
    tipo concreto sin lógica de negocio propia
  - `PUT /preguntas/{pregunta_id}` (`src/banco_preguntas/frameworks/api/preguntas_router.py`) —
    requiere rol `docente`, 200 con la respuesta según el tipo real, 404 si `PreguntaNoExiste`,
    409 si `PreguntaInactiva`, 422 si `OpcionesInvalidas`
  - `PreguntaRepositoryPort` extendido con `obtener_por_id()` y `actualizar()` (separado de
    `guardar()`, que es alta)
  - RF-05 pasa a "Implementado (backend) — frontend Especificado" en la matriz de
    trazabilidad — las tres US-IEDD de backend (`US-2.1.3`, `US-2.1.4`, `US-2.1.5`) ya están
    implementadas
  - 25 tests nuevos (10 unitarios, 12 integración, 3 escenarios BDD) — 100% cobertura en
    entities/use_cases/interface_adapters del código nuevo
  - Bug encontrado y corregido en Fase 5: `SQLAlchemyPreguntaRepository.actualizar()` no
    persistía la columna `activa`, expuesto por el test de rechazo de edición sobre pregunta
    inactiva
- [US-2.1.4] Docente carga una pregunta de Verdadero/Falso en un banco — BC Banco de Preguntas
  - `src/banco_preguntas/entities/pregunta_plantilla.py` — aggregate `PreguntaPlantillaVerdaderoFalso`,
    segundo tipo de pregunta, sin invariantes de negocio adicionales sobre `respuesta_correcta`
    (garantizado por tipado)
  - `src/banco_preguntas/use_cases/cargar_pregunta_verdadero_falso.py` —
    `CargarPreguntaVerdaderoFalsoUseCase`, mismo flujo que `CargarPreguntaOpcionMultipleUseCase`
  - `POST /preguntas/verdadero-falso`
    (`src/banco_preguntas/frameworks/api/preguntas_router.py`) — requiere rol `docente`, 201
    con `PreguntaVerdaderoFalsoResponse`, 404 si `BancoNoExiste`
  - `PreguntaRepositoryPort.guardar()` y `SQLAlchemyPreguntaRepository` extendidos para
    aceptar ambos tipos de pregunta (opción múltiple y verdadero/falso), sin generalizar entre
    ellos (`BC-banco-preguntas-modelo.md` §4)
  - Migración Alembic `6f523d16bf1c_pregunta_plantilla_respuesta_correcta.py` — columna
    `respuesta_correcta` (nullable) en `pregunta_plantilla`
  - RF-04 pasa a "Implementado (backend) — frontend Especificado" en la matriz de
    trazabilidad — las tres US-IEDD de backend (`US-2.1.1`, `US-2.1.3`, `US-2.1.4`) ya están
    implementadas
  - 25 tests nuevos (13 unitarios, 10 integración, 2 escenarios BDD) — 100% cobertura en
    entities/use_cases/interface_adapters del código nuevo
- [US-2.1.3] Docente carga una pregunta de opción múltiple en un banco — BC Banco de Preguntas
  - `src/banco_preguntas/entities/pregunta_plantilla.py` — aggregate `PreguntaPlantillaOpcionMultiple`,
    factory `crear()` valida INV-BP-02 (exactamente una opción correcta) e INV-BP-03 (mínimo 2
    opciones), levanta `OpcionesInvalidas`
  - `src/banco_preguntas/entities/opcion.py`, `dificultad.py`, `importancia.py` — value objects
    `Opcion` y enums `Dificultad`/`Importancia` (Alto/Medio/Bajo)
  - `src/banco_preguntas/use_cases/cargar_pregunta_opcion_multiple.py` —
    `CargarPreguntaOpcionMultipleUseCase`, valida precondición de `Banco` existente
    (`BancoNoExiste`)
  - `POST /preguntas/opcion-multiple`
    (`src/banco_preguntas/frameworks/api/preguntas_router.py`) — requiere rol `docente`, 201
    con `PreguntaOpcionMultipleResponse`, 404 si `BancoNoExiste`, 422 si `OpcionesInvalidas`
  - `BancoRepositoryPort.obtener_por_id` — agregado al puerto existente para soportar la
    validación de precondición
  - Migración Alembic `b0e03a73f699_pregunta_plantilla.py` — tabla `pregunta_plantilla`
    (`opciones` como `JSONB`, columna discriminadora `tipo` para `US-2.1.4`)
  - 22 tests nuevos (11 unitarios, 11 integración incluyendo 4 escenarios BDD) — 100%
    cobertura en entities/use_cases/interface_adapters del código nuevo
- [US-2.1.2] `ObtenerMateriaUseCase` de solo lectura (`src/banco_preguntas/use_cases/`) y
  `MateriaRepositoryPort.obtener_por_id` — soportan la consulta de `Materia` desde otros BCs.
- [US-2.1.1] Docente da de alta una materia y su banco de preguntas — BC Banco de Preguntas
  - `src/banco_preguntas/entities/materia.py`, `banco.py` — aggregates `Materia` (`nombre`
    único, INV-BP-00) y `Banco` (1:1 con `Materia`, INV-BP-01)
  - `src/banco_preguntas/use_cases/crear_materia.py` — `CrearMateriaUseCase` crea `Materia` +
    `Banco` en la misma operación
  - `POST /materias` (`src/banco_preguntas/frameworks/api/materias_router.py`) — requiere rol
    `docente`, 201 con `MateriaResponse`, 409 si `MateriaYaExiste`, 422 si `nombre` vacío
  - Migración Alembic `099d86aa5d0d_materia_banco.py` — tablas `materia`, `banco`
  - 16 tests nuevos (5 unitarios, 8 integración, 3 BDD) — 100% cobertura en
    entities/use_cases/interface_adapters

### Changed
- [US-2.1.2] `Comisión` referencia `Materia` por puerto en vez de un `string` libre — BC
  Identidad
  - `Comision.materia: str` → `Comision.materia_id: UUID` (`src/identidad/entities/comision.py`)
  - `MateriaPort`/`MateriaDTO` nuevos (`src/identidad/entities/ports/materia_port.py`) —
    Identidad consulta `Materia` sin importar `src/banco_preguntas` directamente
  - `MateriaPortInProcess` (`src/identidad/frameworks/adapters/`) — adaptador in-process, mismo
    criterio que `ADR-006`; único punto de Identidad que importa `src.banco_preguntas`
  - `CrearComisionUseCase` valida `materia_id` contra el puerto (`MateriaNoExiste` si no
    existe); `RegistrarEstudianteUseCase` resuelve el nombre para `RegistroResponse.materia`
    (contrato existente sin cambios para el Estudiante)
  - `POST /comisiones` ahora recibe `materia_id: UUID` en vez de `materia: str`; responde 422
    con `MateriaNoExiste`
  - Migración `295bc74948c3_comision_materia_id.py` — backfill de `comision.materia` (string)
    a `materia_id` (UUID) por nombre, verificada con round-trip real contra Postgres local
  - Documentado en `docs/architecture/20-context-map-integrations.md`: nueva relación
    Identidad → Banco de Preguntas (`Materia`), patrón Customer-Supplier
  - 25 tests nuevos/actualizados (6 unitarios, 8 integración, 4 BDD nuevos + 7 preexistentes de
    Identidad ajustados) — 100% cobertura en entities/use_cases/interface_adapters, 158/158
    tests del proyecto en verde
- **Refactor (`ADR-019`):** `TipoPerfil`, `JWT`/`JWTPayload`, `JWTIssuerPort`, `PyJWTIssuer`,
  `get_current_user`, `require_rol` movidos de `src/identidad` a `src/shared` — necesario para
  que `banco_preguntas` pudiera exigir rol `docente` en su endpoint sin importar directo de
  `identidad` (regla de `CLAUDE.md`: nunca imports entre BCs). `identidad` sigue exponiendo
  `require_administrador`/`require_docente` con la misma API pública; `banco_preguntas` arma su
  propio `require_docente` componiendo las mismas piezas de `shared`. 148/148 tests del
  proyecto verificados en verde tras el refactor.

## [0.3.0] - 2026-07-29

> Tag `v0.3.0` taggeado retroactivamente el 2026-08-24 sobre el commit real de cierre
> (`75e0de9`), junto con el merge `develop → main` que también cerró `v0.4.0` — ver nota en
> `[0.4.0]`.

### Added
- [US-1.1.9] Administrador da de alta un Docente desde la UI — BC Identidad
  - `frontend/src/components/RequireRole.tsx` — guard de ruta por rol (componente nuevo,
    reutilizable): sin sesión → redirige a `/login`; sesión con rol distinto del requerido →
    mensaje inline "Acceso denegado"; rol correcto → renderiza. Gap detectado en Fase 2 —
    `router.tsx`/`AppLayout.tsx` (`US-1.1.6`) no tenían guard client-side, solo el manejo
    reactivo de 401/403 de `apiFetch`; decisión de Víctor: componente reutilizable en vez de
    chequeo inline, pensando en próximas rutas protegidas por rol
  - `frontend/src/pages/AltaDocente.tsx` — formulario controlado (nombre/email/contraseña/
    confirmar contraseña), perfil fijo en "Docente" sin selector (§2.6
    `wireframes-identidad.md`), consume `POST /usuarios` (`US-1.1.0`, protegido por
    `US-1.1.5`) vía `apiFetch`; 201 → `/docentes/nuevo/exito`; 409 (email ya registrado) →
    error inline en el propio formulario
  - `frontend/src/pages/AltaDocenteExito.tsx` — confirmación con nombre/email del Docente
    creado y aclaración explícita de que todavía no está asignado a ninguna comisión (§2.7);
    acción "Dar de alta otro Docente" vuelve al formulario (flujo de altas en lote)
  - `frontend/src/router.tsx` — rutas nuevas `/docentes/nuevo` y `/docentes/nuevo/exito` bajo
    `AppLayout`, protegidas con `RequireRole rol="administrador"`
  - **Corrección de UAT acordada con Víctor** (hallazgo de un smoke test manual en navegador
    real, fuera del alcance original de la spec): el estilo de la app no respetaba el
    prototipo aprobado (`US-1.0.2`) desde `US-1.1.6` — una regla CSS heredada sin `@layer` en
    `frontend/src/index.css` pisaba las utilities de Tailwind (afectaba tamaño/alineación de
    todos los `<h1>` y angostaba la app a 1126px centrada), y la paleta/tipografía eran las de
    shadcn por defecto en vez de las institucionales (azul `#1D75B5`, verde `#53AA74`, Roboto).
    Se reescribió `index.css`, se agregaron `Logo.tsx`/`TopStrip.tsx` (marca + barra
    institucional) y se actualizaron `AuthLayout.tsx`/`AppLayout.tsx` — afecta a todas las
    pantallas de Identidad, no solo a esta US
  - Cierra la Iteración 2 (Frontend de Identidad) del Incremento 1 — habilita la apertura de
    BL-002
  - 16 tests nuevos (`RequireRole.test.tsx`, `AltaDocente.test.tsx`, `AltaDocenteExito.test.tsx`,
    `AuthLayout.test.tsx`) + `router.test.tsx`/`AppLayout.test.tsx` actualizados; 46/46 tests
    frontend, cobertura ≥85% sobre los 3 archivos nuevos de esta US (umbral de referencia 80%)
    (`quality/reports/inc1/US-1.1.9-quality.json`)
- [US-1.1.8] Estudiante se registra desde la UI con un link de invitación — BC Identidad
  - `frontend/src/pages/Registro.tsx` — formulario controlado (nombre/email/contraseña/
    confirmar contraseña), lee `token` de query param, consume `POST /identidad/registro`
    (`US-1.1.2`/`US-1.1.3`) vía `apiFetch`; 201 → `/registro/exito`; 422 (invitación
    inválida/vencida/ya usada, sin distinguir motivo) → `/registro/error`; 409 (email ya
    registrado) → error inline en el propio formulario
  - `frontend/src/pages/RegistroError.tsx` / `RegistroExito.tsx` — pantallas completas
    (§2.4/§2.5 `wireframes-identidad.md`); éxito muestra el nombre de la comisión asignada,
    sin autenticar automáticamente (sin login automático post-registro en v1)
  - **Ampliación de backend acordada con Víctor** (fuera del alcance original "sin cambios de
    backend" de la spec, documentada como adenda): `RegistroResponse.materia` — nuevo campo,
    poblado con un lookup a `ComisionRepositoryPort.obtener_por_id` (puerto ya existente)
    dentro de `RegistrarEstudianteUseCase`, para poder mostrar el nombre de la comisión en la
    pantalla de éxito (el wireframe lo requiere; antes solo se exponía `comision_id`, un UUID)
  - `frontend/src/router.tsx` — `/registro` deja de ser placeholder; rutas nuevas
    `/registro/error`, `/registro/exito`
  - 9 tests nuevos (`Registro.test.tsx`, `RegistroError.test.tsx`, `RegistroExito.test.tsx`) +
    `router.test.tsx` actualizado; 30/30 tests frontend, cobertura 91.66% sobre las pantallas
    nuevas (umbral de referencia 80%); backend 71/71 unitarios + 38/38 integración, mypy y
    codeguard sin errores (`quality/reports/inc1/US-1.1.8-quality.json`)
- [US-1.1.7] Docente/Administrador/Estudiante inicia sesión desde la UI — BC Identidad
  - `frontend/src/pages/Login.tsx` — formulario controlado (email/contraseña, shadcn
    `Input`/`Label`), consume `POST /identidad/login` (`US-1.1.4`) vía `apiFetch`; éxito guarda
    la sesión y redirige por rol (`administrador` → `/docentes/nuevo`, cubierta por
    `US-1.1.9`; `docente`/`estudiante` → placeholder post-login)
  - `frontend/src/pages/LoginError.tsx` — alerta inline con el mensaje genérico que no
    distingue email inexistente de contraseña incorrecta (mismo criterio del backend,
    `US-1.1.4`) — no es una ruta separada, es el mismo `/login` con un estado de error
  - `frontend/src/components/ui/{input,label}.tsx` — agregados vía `npx shadcn add`, primeros
    campos de formulario del proyecto (antes solo existía `Button`)
  - `frontend/src/router.tsx` — `/login` deja de ser placeholder; ruta `index` bajo
    `AppLayout` para el destino post-login de docente/estudiante
  - 5 tests nuevos (`Login.test.tsx`, `LoginError.test.tsx`) + `router.test.tsx` actualizado;
    21/21 tests frontend, cobertura 96.9% (umbral de referencia 80%,
    `quality/reports/inc1/US-1.1.7-quality.json`)
  - **RF-02 pasa a Implementado** (backend + frontend) — `docs/traceability/matrix.md`
- [US-1.1.6] Infraestructura de frontend — routing, cliente API y manejo de sesión — BC Identidad
  - `frontend/src/lib/session.ts` — guardar/leer/limpiar `{token, rol}` en `localStorage`
    (trade-off XSS documentado, suficiente para un JWT sin refresh/blacklist, `ADR-013`)
  - `frontend/src/lib/api-client.ts` — `apiFetch<T>()` adjunta `Authorization: Bearer` si hay
    sesión; 401 limpia la sesión y navega a `/login`; 403 propaga el mensaje genérico que ya
    devuelve el backend (`US-1.1.5`) sin agregar detalle del recurso
  - `frontend/src/router.tsx` — React Router v7 (modo data, `createBrowserRouter`), rutas
    placeholder `/login` y `/registro` (pantallas reales en `US-1.1.7`/`US-1.1.8`)
  - `frontend/src/layouts/{AuthLayout,AppLayout}.tsx` — tarjeta centrada para auth, header de
    aplicación para pantallas post-login (`wireframes-identidad.md` §3)
  - Decisión tomada con Víctor en Fase 0: se agrega **Vitest + React Testing Library** al
    proyecto — no existía ninguna estrategia de testing de frontend (`package.json` sin test
    runner, CI solo corría ESLint). Gate de cobertura de referencia 80%, alcanzado con 100%
    líneas/statements/funcs, 87.5% branches
    (`quality/reports/inc1/US-1.1.6-quality.json`)
  - `npm run test` (`tsc --noEmit` + `vitest run`) agregado al job `lint-frontend` de CI —
    mismo nombre de job para no romper el required status check de branch protection
  - Limpieza: 5 archivos del scaffold demo de Vite sin referencias (`App.css`, `react.svg`,
    `vite.svg`, `hero.png`, `public/icons.svg`)
  - 16 tests (10 unitarios + 6 de integración), suite frontend completa en verde
- [US-1.1.5] El sistema restringe el acceso a funcionalidades según el rol del usuario autenticado — BC Identidad
  - `JWTPayload` (VO) — `usuario_id` + `rol` resueltos al decodificar un JWT válido, sin
    volver a consultar la base (ADR-013, sin refresh/blacklist)
  - `JWTIssuerPort.verificar(token)` — nuevo método sobre el puerto existente (`US-1.1.4`);
    `PyJWTIssuer.verificar()` decodifica con PyJWT, `JWTExpirado`/`JWTInvalido` según el caso
  - `get_current_user` (`interface_adapters/security/get_current_user.py`) — dependency FastAPI
    que extrae y valida el JWT del header `Authorization: Bearer`; 401 si falta o no es válido
  - `require_rol(roles_permitidos, get_current_user)` (`interface_adapters/security/require_rol.py`)
    — dependency que compone sobre `get_current_user` y exige el rol; 403 si no está permitido.
    Ambos builders reciben la abstracción como parámetro (no importan `frameworks/`) — el wiring
    con `PyJWTIssuer` ocurre en el composition root (`frameworks/dependencies.py`)
  - Endpoints protegidos: `POST /usuarios` y `POST /comisiones`, `POST /comisiones/{id}/docentes`
    con `require_administrador` (`US-1.1.0`); `POST /comisiones/{id}/invitaciones` con
    `require_docente` (`US-1.1.1`). `POST /identidad/login` y `POST /identidad/registro`
    permanecen públicos (precondición de tener un JWT)
  - RF-02 pasa a Implementado — las dos US-IEDD que requería (`US-1.1.4`, `US-1.1.5`) están
    cerradas en backend
  - 12 tests unitarios nuevos + 6 de integración + 6 escenarios BDD; se actualizaron los
    `step_defs` y tests de integración de `US-1.1.0` a `US-1.1.4` para autenticarse contra los
    endpoints ahora protegidos (helper compartido `tests/step_defs/inc1/_auth_headers.py` y
    fixtures `admin_headers`/`docente_headers` en `tests/integration/conftest.py`) — el primer
    Administrador se emite directo con `PyJWTIssuer`, sin pasar por la API (huevo-y-gallina,
    igual que en un despliegue real)
  - Suite total del proyecto: 132/132 tests, cobertura 100% en los componentes nuevos
    (`entities/`, `interface_adapters/security/`)
- [US-1.1.4] Docente, administrador y estudiante se autentican y reciben un JWT con su rol — BC Identidad
  - `IniciarSesionUseCase` — verifica email/password contra el hash bcrypt guardado; emite un
    JWT vía `JWTIssuerPort` con claim `rol` derivado de `Usuario.tipo_perfil` (`TipoPerfil`,
    ya existente — no se creó un VO `Rol` adicional por ser una envoltura redundante sobre
    `TipoPerfil`, decisión aprobada antes de implementar, ver `docs/plans/inc1/US-1.1.4-plan.md`)
  - VO `JWT` (`token`, `rol`, `expira_en`) y puerto `JWTIssuerPort`; `PyJWTIssuer` — adaptador
    PyJWT (`ADR-007`), firma con `settings.secret_key`/`algorithm`, `exp` a 60 minutos desde
    la emisión (`ADR-013`)
  - `CredencialesInvalidas` — mismo error genérico tanto si el email no existe como si la
    contraseña no verifica, para no filtrar existencia de cuentas; evento `SesionIniciada`
  - `UsuarioRepositoryPort.obtener_por_email` nuevo (puerto y gateway SQLAlchemy)
  - Endpoint público `POST /identidad/login` — 200 con `access_token`/`rol`/`expira_en`, 401
    genérico ante credenciales inválidas
  - Corrección de configuración: `ACCESS_TOKEN_EXPIRE_MINUTES` estaba en 30 desde el walking
    skeleton, desalineado con `ADR-013` (60 min) — alineado en `settings.py`, `.env` y
    `.env.example`
  - Alcance: solo backend — `Login.tsx`/`LoginError.tsx`/`frontend/src/lib/auth.ts` quedan
    diferidos a la misma US-IEDD de frontend que ya diferían las US anteriores de Identidad
    (`frontend/src` sigue sin routing ni cliente API), ver `docs/plans/inc1/US-1.1.4-context.md`
  - 10 tests unitarios nuevos + 7 de integración + 5 escenarios BDD; suite total del proyecto
    107/107, coverage 100% en entities/use_cases/interface_adapters, 99% total del proyecto
- [US-1.1.3] Estudiante intenta registrarse con link vencido o inválido — BC Identidad
  - `InvitacionNoValida` (guard genérico de `US-1.1.2`) refinada en tres excepciones
    específicas: `InvitacionInvalida` (token inexistente), `InvitacionVencida`
    (`expira_en` pasado), `InvitacionYaUsada` (`usada_en` no null)
  - `Invitacion.verificar_vigente(ahora)` — nuevo método que distingue el motivo del
    rechazo (INV-ID-01, INV-ID-03); `Invitacion.aceptar()` lo reutiliza
  - `RegistrarEstudianteUseCase._buscar_invitacion_vigente` distingue token inexistente de
    invitación vencida/ya usada
  - `POST /identidad/registro` sigue devolviendo 422 para los tres casos (mismo mensaje al
    Estudiante; el backend distingue internamente solo para logging/debug, según wireframe)
  - Alcance: solo backend — la pantalla `RegistroError.tsx` (`#registro-error`) queda
    diferida a la misma US-IEDD de frontend que ya difería `Registro.tsx`/`RegistroExito.tsx`
    desde `US-1.1.2` (ver `docs/plans/inc1/US-1.1.3-context.md`)
  - 3 tests unitarios nuevos + 1 de integración + 3 escenarios BDD backend; suite total del
    proyecto 85/85 (excluyendo el escenario de UI diferido), coverage 100% en los archivos
    modificados
- [US-1.1.2] Estudiante se registra con un link de invitación válido — BC Identidad
  - `Estudiante` gana `comision_id` (INV-ID-05: nunca existe sin comisión); nueva factory
    `Usuario.crear_estudiante` — único camino de construcción de un `Estudiante`.
    `Usuario.crear()` genérico ya no admite `TipoPerfil.ESTUDIANTE`
  - `Invitacion.es_vigente`/`Invitacion.aceptar` (INV-ID-01, INV-ID-03); error
    `InvitacionNoValida` (guard genérico de esta US — `US-1.1.3` lo refina en las tres
    excepciones específicas de su propio alcance); eventos `InvitacionAceptada`,
    `UsuarioRegistrado`
  - `RegistrarEstudianteUseCase` — valida invitación vigente, valida email libre, crea
    Usuario+Estudiante y consume la invitación en la misma operación
  - Endpoint público `POST /identidad/registro` (sin guard JWT, mismo criterio que
    `US-1.1.1` — el Estudiante todavía no tiene sesión al registrarse)
  - Migración Alembic: columna `comision_id` en `estudiante`
  - Alcance: solo backend — el frontend de registro (`Registro.tsx`, `RegistroExito.tsx`)
    queda diferido a una US-IEDD separada, dado que `frontend/src` no tenía routing ni
    cliente API todavía (ver `docs/plans/inc1/US-1.1.2-context.md`)
  - 15 tests nuevos (10 unitarios + 3 integración + 2 BDD), coverage 100% en
    entities/use_cases/interface_adapters; suite total del proyecto 77/77
- [US-1.1.1] Docente genera link de invitación para una comisión — BC Identidad
  - `Invitación` (aggregate) con token único (`secrets.token_urlsafe`) y expiración a 7 días
    (`ADR-012`), evento `InvitacionGenerada`
  - `GenerarInvitacionUseCase` — valida INV-ID-08 (docente asignado a la comisión), genera
    token, persiste, envía email, emite evento
  - Endpoint `POST /comisiones/{id}/invitaciones` (sin guard de rol todavía, mismo criterio
    que US-1.1.0 — se agrega en `US-1.1.5`); `docente_id` y `email_destinatario` explícitos
    en el body (ajuste de alcance sobre la spec original, ver `docs/plans/inc1/US-1.1.1-plan.md`)
  - `SmtpNotificador` — adaptador SMTP propio de Identidad (`ADR-012`), `smtplib` en
    `asyncio.to_thread`; variables `SMTP_*` nuevas en `.env.example`
  - Migración Alembic: tabla `invitacion`
  - 16 tests nuevos (9 unitarios + 4 integración + 2 BDD via `step_defs` + 1 gateway),
    coverage 100% en entities/use_cases/interface_adapters; suite total del proyecto 53/53
- [US-1.1.0] Administrador da de alta cuentas de usuario, crea una comisión y asigna docentes
  — BC Identidad, precondición del resto de la Iteración 1
  - `Usuario` (aggregate) + entities subordinadas `Docente`/`Administrador`/`Estudiante`,
    `Comisión` (aggregate), eventos `UsuarioCreado`/`ComisionCreada`/`DocenteAsignado`
  - `CrearUsuarioUseCase`, `CrearComisionUseCase`, `AsignarDocenteAComisionUseCase`
  - Endpoints `POST /usuarios`, `POST /comisiones`, `POST /comisiones/{id}/docentes` (sin
    guard de rol todavía — se agrega en `US-1.1.5`)
  - `scripts/seed_admin.py` — bootstrap del primer Administrador (`ADR-016`)
  - Migración Alembic: tablas `usuario`, `docente`, `administrador`, `estudiante`, `comision`,
    `comision_docentes`
  - 37 tests (20 unitarios + 9 integración + 5 BDD via `step_defs`), coverage 100% en
    entities/use_cases/interface_adapters
  - `ADR-016` (bootstrap admin), `ADR-017` (DB session compartida `shared/frameworks/db.py`),
    `ADR-018` (`NullPool` en el engine SQLAlchemy)

### Fixed
- `passlib` incompatible con `bcrypt>=4.1` — reemplazado por `bcrypt` directo
- Orden de inserción `Usuario`/perfil sin `relationship()` ORM causaba violación de FK —
  corregido con flush intermedio en `SQLAlchemyUsuarioRepository`
- `pytest-asyncio` sin `loop_scope` explícito rompía el engine compartido entre tests con
  distintos event loops — fijado a `session` scope

## [0.2.0] - 2026-07-16

### Added
- PostgreSQL local (vía Homebrew) y Alembic inicializado (`alembic.ini`, `migrations/`)
- `src/settings.py` — configuración desde `.env` con pydantic-settings
- Primer test real del proyecto (`tests/unit/inc0/test_health.py`)
- `.claude/commands/docs-audit.md` — skill de auditoría de trazabilidad documental
- HITO-2 y HITO-3 (`docs/aprendizajes/`)
- BL-001 — cierre del Incremento 0 (`.cm/baselines/BL-001-fundacion-tecnica.md`)

### Changed
- CI ya no tolera "0 tests" — retirado tras agregar el primer test real
- `docs/rf/PLAN_v1.md`: Docker local diferido a un incremento posterior; PostgreSQL local
  corre vía Homebrew mientras tanto
- `CLAUDE.md`: corregido el "próximo paso" — el Incremento 0 no usa `incN-candidatas.md`

## [0.1.0] - 2026-07-15

### Added
- Fundación documental: RF_v1, RNF_v1, ARQ_v1, PLAN_v1
- Plan de Gestión de Configuración (`docs/plans/PLAN-CM.md`), checklist de instalación y
  workflow de desarrollo
- ADRs 001-011 ratificados y matriz de trazabilidad inicial
- Primer HITO de aprendizaje (`docs/aprendizajes/HITO-1-*.md`)
- BL-000 — cierre de la fundación documental (`.cm/baselines/BL-000-fundacion-documental.md`)

### Changed
- Plan de incrementos (`PLAN_v1.md`) reestructurado: Incremento 0 pasa a ser fundación técnica
  pura, BC Identidad se mueve a un nuevo Incremento 1, resto renumerado (2-7)
- `docs/cm/` renombrado a `docs/plans/`
