# Identidad — Revisión de arquitectura y diseño detallado

> Commit `78b9179`, 2026-12-08. Leídos entidades, casos de uso, rutas, repositorios y seguridad;
> `schemas.py`, el presenter y `publico.py` solo en parte. «Reproducido» significa: ejecutado
> contra la API en proceso y una base descartable.

## Conclusión

**El diseño está ordenado; fallan las reglas cuando hay peticiones simultáneas o datos fuera de lo
esperado.** Capas, puertos y errores de dominio están bien resueltos. Hay **5 hallazgos
críticos**, todos reproducidos. El más serio: **el bloqueo por intentos fallidos se puede saltear**.

## Decisiones, una por una

| Tema | Evaluación |
|---|---|
| Límites del contexto | Claros: cuentas, comisiones, invitaciones y credenciales |
| Dominio | `Comision` e `Invitacion` protegen sus transiciones. `Usuario` deja parte de la regla de bloqueo en el caso de uso (`IDE-DI-10`). No hay objeto de valor para el correo |
| Casos de uso | Cortos y de una sola acción. Las reglas de alta de un estudiante están repartidas (`IDE-DI-09`) |
| Puertos y adaptadores | Correctos; dependencias hacia Banco y Actividad Evaluativa invertidas (`ADR-033`) |
| Transacciones | Unidad de trabajo por request (`ADR-028`). Las operaciones «leer, decidir, escribir» no protegen contra concurrencia |
| Seguridad | bcrypt fuera del event loop, tokens con `secrets`, TLS verificado, autorización por comisión |

## Críticas

### IDE-DI-01 — El bloqueo por intentos fallidos no resiste peticiones en paralelo

`use_cases/iniciar_sesion.py:70-83` lee el contador, lo incrementa en memoria y lo guarda. Las
peticiones simultáneas leen el mismo valor.

- **Reproducido:** 30 claves erróneas a la vez recibieron las 30 un `401` común; el contador quedó
  en **1** y la cuenta **sin bloquear**.
- **Reproducido:** con la clave correcta en el puesto 30 de la ráfaga, el ingreso fue exitoso.
- **Efecto:** se puede probar contraseñas sin límite (INV-ID-10). No hay otro límite de intentos.
- `cambiar_password.py:60-72` usa el mismo patrón (no reproducido; exige sesión iniciada).

### IDE-DI-02 — Una invitación individual admite varios registros

`use_cases/registrar_estudiante.py:42-57` verifica la vigencia, crea la cuenta y recién después
marca la invitación como usada.

- **Reproducido:** 8 registros simultáneos con el mismo link, **8 cuentas creadas** (INV-ID-01).
- **Efecto acotado:** el autoregistro ya permite entrar sin invitación (`ADR-020`).
- La invitación grupal no tiene el problema: suma sus usos en una sola sentencia.

### IDE-DI-03 — Se puede entrar a una comisión cerrada con una invitación anterior

`registrar_estudiante.py` no consulta la comisión. El autoregistro y la generación de invitaciones
sí llaman a `exigir_abierta()`.

- **Reproducido:** invitación emitida, comisión cerrada, registro aceptado (`201`).
- **Efecto:** contradice `US-MF-04a` («no se suman estudiantes a una comisión cerrada»). Un link
  individual vale 7 días.

### IDE-DI-04 — Una contraseña de más de 72 bytes produce un error 500

`frameworks/security/password_hasher.py:35` y `:40` pasan la clave a `bcrypt` 5.0, que rechaza más
de 72 bytes. Nada valida el largo máximo.

- **Reproducido:** alta con 84 caracteres `500`; ingreso con la misma clave `500`.
- **Efecto:** quien usa una frase larga o un generador de contraseñas no puede registrarse y no
  recibe explicación.

### IDE-DI-05 — Borrar una comisión con una invitación pendiente produce un error 500

`use_cases/eliminar_comision.py:35-41` borra físicamente si no hay estudiantes, sin mirar las
invitaciones que la referencian.

- **Reproducido:** `500`; sin invitaciones, la misma operación responde `204`.
- **Efecto:** el administrador no puede borrar una comisión creada por error si alguien generó un
  link.

## Mayores

### IDE-DI-06 — Se puede entrar a una comisión dada de baja
Ni el autoregistro ni el registro por invitación miran `activa`. **Reproducido:** baja de la
comisión y autoregistro posterior aceptado (`201`).

### IDE-DI-07 — El correo distingue mayúsculas
Las búsquedas comparan el texto exacto (`usuario_repository.py:51` y `:132`). **Reproducido:** se
creó una segunda cuenta con el mismo correo en mayúsculas (INV-ID-04), y el ingreso con la inicial
en mayúscula fue rechazado.

### IDE-DI-08 — Los datos de entrada casi no se validan
Los esquemas piden solo largo mínimo. **Reproducido:** alta con un correo sin `@` (`201`) y edición
de cuenta con un nombre de 300 caracteres (`500`). Además la API acepta 8 caracteres de clave y el
dominio exige 12, así que el rechazo llega en dos formatos distintos.

### IDE-DI-09 — Las reglas de alta están repartidas en cuatro caminos
`crear_usuario`, `autoregistrar_docente`, `autoregistrar_estudiante` y `registrar_estudiante`
repiten correo único, validación de clave y hash; qué comisión admite un estudiante lo decide cada
uno a su manera. Es la causa de `DI-03` y `DI-06`.

### IDE-DI-10 — La regla de bloqueo está partida
El umbral de ingreso vive en el caso de uso (`iniciar_sesion.py:22`) y el de cambio de clave en la
entidad (`usuario.py:13`); el caso de uso modifica el contador directamente
(`iniciar_sesion.py:71`). Conviene resolverlo junto con `DI-01`.

### IDE-DI-11 — La recuperación de contraseña no tiene límite y envía dentro del request
No hay tope de pedidos por cuenta ni por origen, así que se puede llenar la casilla de otra persona.
El envío es sincrónico y sin tiempo límite (`NOT-DI-02`), y la demora distinta permitiría deducir si
un correo existe. **Visto en el código, no medido.**

### IDE-DI-12 — La autorización por comisión está copiada
Existe `exigir_docente_asignado`, pero `generar_invitacion.py:55`, `obtener_comision.py:35` y
`listar_estudiantes_de_comision.py:33` repiten la comprobación a mano.

## Menores

- **IDE-DI-13:** `obtener_invitacion.py:49-51` usa `assert` para datos inexistentes.
- **IDE-DI-14:** entidades y casos de uso llaman a `datetime.now` aunque existe el puerto `Reloj`.
- **IDE-DI-15:** los casos de uso devuelven eventos de dominio que los controllers descartan.
- **IDE-DI-16:** se puede asignar a una comisión un docente deshabilitado, y la recuperación envía
  correo a cuentas deshabilitadas. Visto en el código.
- **IDE-DI-20:** el listado de cuentas lee los usuarios de a uno (`cuenta_query_repository.py`, un
  `obtener_por_id` por fila de la página). Con 30 a 60 alumnos no se nota. Visto en el código.

## Descartadas (decisiones ya tomadas)

- **IDE-DI-17:** el ingreso revela que una cuenta está bloqueada o deshabilitada (`US-ADJ-59`).
- **IDE-DI-18:** la sesión de una cuenta deshabilitada sigue valiendo hasta vencer, 8 horas como
  máximo (INV-ID-18, `ADR-013`). Reproducido.
- **IDE-DI-19:** cualquiera puede autoregistrarse como Docente (`ADR-020`). Sin comisión asignada no
  accede a bancos de preguntas.

## Relacionado con otros contextos

`NOT-DI-10` se confirma del lado de Identidad: `listar_estudiantes_con_email` no excluye cuentas
deshabilitadas.

## Decisiones que conviene revisar

1. `ADR-020` pide revisarse si el sistema se expone a un contexto donde registrarse con un correo
   ajeno sea explotable. El destino previsto, un servidor de la Facultad, es ese momento.
2. Si se agrega un límite de intentos por origen, además de corregir el contador.
