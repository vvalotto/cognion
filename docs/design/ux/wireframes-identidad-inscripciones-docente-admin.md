# BC Identidad — Wireframes: inscripciones, Docente y Administrador

> Estado documental: **vigente — aprobado por Víctor el 2026-12-19** (prototipo y esta spec).
>
> Alcance: Iteración 3 del Incremento 13 — el Docente da de baja a un inscripto
> ([#813](https://github.com/vvalotto/cognion/issues/813)), el Administrador inscribe y da de baja
> ([#814](https://github.com/vvalotto/cognion/issues/814)), reapertura con conflicto
> ([#815](https://github.com/vvalotto/cognion/issues/815)) y retiro de las invitaciones
> ([#816](https://github.com/vvalotto/cognion/issues/816)). Las pantallas del Estudiante están en
> [`wireframes-identidad-mis-materias.md`](wireframes-identidad-mis-materias.md).
>
> Prototipo: [`identidad-inscripciones-docente-admin.html`](prototipos/identidad-inscripciones-docente-admin.html)
> (5 pantallas). Si el prototipo y este texto se contradicen, manda el prototipo.

## 1. Reglas de producto que la UI refleja

- La baja es de la **inscripción**, no de la cuenta. Lo rendido no se borra.
- Con una evaluación en curso o suspendida **no se puede** dar de baja (ni cambiar de comisión),
  igual que el Estudiante no puede dejar la materia.
- Quien fue dado de baja **puede volver a anotarse**: la inscripción es libre.
- **No se envía correo** al Estudiante cuando lo dan de baja o lo inscriben.
- Una comisión cerrada no tiene bajas: nadie la está cursando.
- El Docente da de baja solo en sus comisiones; el Administrador, en cualquiera.

## 2. Docente — detalle de comisión (`#docente`, #813)

`ComisionDetalleDocente`. Se quita la tarjeta «Link de invitación para la clase». El resto no cambia.

Tabla «Estudiantes inscriptos (N)», **ordenada por el nombre completo** de la cuenta (vale también para
el detalle de completitud). En una comisión abierta, cada fila tiene «Dar de baja» (borde rojo, sin
relleno; nombre accesible «Dar de baja a {nombre}»). Sin estudiantes: «Esta comisión todavía no tiene
estudiantes inscriptos.»

| Caso | Título del diálogo | Cuerpo | Acciones |
|---|---|---|---|
| Se puede | «¿Dar de baja a {nombre}?» | «Deja de ver las actividades de esta comisión y de recibir sus avisos.» / «**Lo que ya rindió no se borra**: sigue en sus cursadas anteriores y en los informes de la comisión.» / «Puede volver a anotarse, porque la inscripción es libre.» | «Cancelar» · «Dar de baja» (rojo) |
| Con evaluación a medias | «No se puede dar de baja a {nombre} todavía» | «Tiene una evaluación en curso o suspendida. Vas a poder cuando la finalice o venza la actividad.» | «Entendido» |

Al confirmar: la fila desaparece y se avisa «Diste de baja a {nombre}.»

## 3. Docente y Administrador — reapertura con conflicto (`#cerrada`, #815)

Sin pantalla nueva. La confirmación de reapertura no cambia; si el servidor rechaza, se muestra un aviso
rojo (`role="alert"`): «**No se puede reabrir la comisión.** Estos estudiantes ya cursan la materia en
otra comisión abierta:» y una lista «{nombre} — {horario de la otra comisión}».

La comisión cerrada lista a sus inscriptos sin «Dar de baja».

**Reactivar una comisión deshabilitada** (administrador, detalle de la materia; `US-13.3.3`, aprobado
2026-12-20): si hay conflicto, el mismo aviso con «**No se puede activar la comisión.**».

## 4. Administrador — cuenta de un estudiante (`#cuenta`, #814)

`CuentaDetalle` con perfil Estudiante. La fila «Comisión» de la tarjeta de datos se reemplaza por:

- **«Cursando»:** una tarjeta por materia con «{horario} · {docente}» y «Dar de baja». Sin ninguna:
  «No está cursando ninguna materia.»
- Botón **«Inscribir en una comisión»**.
- **«Cursadas anteriores»:** materia, horario, año y si está «Cerrada» o la dejó. Solo lectura.

Debajo siguen, sin cambios, «Editar», «Resetear contraseña» y «Eliminar cuenta». Una cuenta inactiva no
ofrece inscribir.

| Diálogo | Contenido | Acciones |
|---|---|---|
| Inscribir en una comisión | «Solo aparecen comisiones abiertas.» y un selector «{materia} · {horario}» | «Cancelar» · «Inscribir» |
| Si ya cursa esa materia | Se suma «Ya cursa {materia} en **{horario}**. Se la cambia de comisión; lo rendido no se borra.» | «Cancelar» · «Cambiar de comisión» |
| Dar de baja | «¿Dar de baja de {materia}?» / «Deja de ver sus actividades y avisos. **Lo que ya rindió no se borra.**» | «Cancelar» · «Dar de baja» (rojo) |

Con una evaluación a medias en esa comisión, la baja y el cambio muestran el aviso de §2.

## 5. Administrador — detalle de comisión (`#admin`, #813)

`ComisionDetalle`. Se quita el aviso «…no puede generar link de invitación para estudiantes». La tabla de
inscriptos es la de §2, con «Dar de baja» y los mismos diálogos.

## 6. Retiro de las invitaciones (`#link`, #816)

- Un link viejo (`/registro?token=…`, y también `/registro` y `/registro/error`) muestra: «**Los links de
  invitación ya no se usan**», «Creá tu cuenta y después anotate en tus materias desde «Mis materias». Si
  ya tenés cuenta, ingresá.», botones «Crear cuenta» e «Ingresar».
- Desaparecen las pantallas de registro por invitación, su error y su éxito.
- Textos a corregir: en «Comisiones de la materia», «Elegí una comisión para ver sus estudiantes.»; en
  «Alta de Docente», la nota sobre la contraseña temporal deja de mencionar invitaciones.

Decisiones aprobadas el 2026-12-20 (`US-13.3.4`): `/registro/exito` también muestra el aviso de link viejo; la
nota de «Alta de Docente» pasa a «La contraseña es temporal.»

## 7. Responsive y accesibilidad

Las confirmaciones son diálogos modales (`role="dialog"`, `aria-modal`), se cierran con `Esc` y devuelven el
foco al botón que los abrió. Los avisos usan `role="alert"` o `role="status"`. En celular, las filas de las
tarjetas se apilan.
