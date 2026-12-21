# Plan de Implementación: US-RT-09 - Recuperación de contraseña y envío de correo fuera del request

**Patrón:** Clean Architecture por contexto (perfil `clean-architecture-bc`)
**Producto:** cognion
**Spec:** [`docs/specs/correctiva-rt/US-RT-09.md`](../../specs/correctiva-rt/US-RT-09.md) (aprobada, 2026-12-14)

## Diseño en una frase

El envío SMTP se saca del request con un modo del canal de envío (`SmtpCanalEnvio(fuera_del_request=True)`) que entrega el mensaje a un **despachador** del proceso (`shared`), y la recuperación gana un **límite de pedidos en memoria** detrás de un puerto de Identidad. Los casos de uso de Notificaciones no cambian: siguen resolviendo destinatarios dentro del request y llamando al mismo `CanalEnvioPort`; lo que cambia es que ese canal ya no espera al SMTP.

## Componentes a Implementar

### 1. Configuración (`shared` / `settings`)
- [ ] `src/settings.py`
  - `envio_modo` (`segundo_plano` | `inmediato`), `envio_concurrencia = 5`, `envio_espera_apagado_segundos = 10`
  - `recuperacion_max_por_correo = 3`, `recuperacion_max_por_origen = 10`, `recuperacion_ventana_minutos = 15`
  - Validación: topes y ventana positivos (mismo estilo que el resto de `Settings`)
- [ ] `.env.example` y `deploy/servidor/preparar-env.sh` solo si ya listan las variables de SMTP (se documentan las nuevas, sin valores obligatorios)

### 2. Despachador de envíos (`shared/frameworks`)
- [ ] `src/shared/frameworks/despachador_de_envios.py`
  - `DespachadorDeEnvios.despachar(envio, descripcion)`: en `segundo_plano` crea una tarea y devuelve al instante; en `inmediato` espera el envío en el momento
  - Semáforo de `envio_concurrencia`, creado al primer uso dentro del loop (la suite usa un loop por paso)
  - Envoltorio común: toda excepción se registra con `warning` y nunca sale; no hay reintentos
  - Conjunto de tareas pendientes (se descartan al terminar, para no retener referencias)
  - `esperar_pendientes(segundos)`: espera, cancela lo que no termine y lo registra
  - `obtener_despachador()` / `reiniciar_despachador()` (singleton del proceso; el reinicio lo usan los tests)

### 3. Canal fuera del request (`notificaciones/frameworks`)
- [ ] `src/notificaciones/frameworks/adapters/smtp_canal_envio.py`
  - `SmtpCanalEnvio(fuera_del_request=True)`: `enviar` entrega al despachador y vuelve (un decorador aparte sumaba una advertencia de `DesignReviewer`, por eso es un modo del mismo adaptador)
- [ ] `src/notificaciones/publico.py`
  - `AvisosDeNotificaciones` y `EmailsDeNotificaciones` usan `SmtpCanalEnvio(fuera_del_request=True)`
  - Se actualizan los docstrings: «nunca lanza» ahora incluye al envío

### 4. Límite de recuperación (`identidad`)
- [ ] `src/identidad/entities/ports/limite_de_recuperacion_port.py`
  - `LimiteDeRecuperacionPort.admitir(correo, origen) -> bool` (registra el pedido solo si lo admite)
- [ ] `src/identidad/frameworks/limite_de_recuperacion_en_memoria.py`
  - Ventana deslizante por correo (normalizado) y por origen, con reloj inyectable
  - Un pedido se admite solo si pasan **los dos** topes y entonces se registra en ambos; uno rechazado no consume cupo
  - Barrido de claves vencidas como máximo una vez por minuto, para que la memoria no crezca
  - Instancia única del proceso (`obtener_limite_de_recuperacion()`), con reinicio para tests
- [ ] `src/identidad/use_cases/solicitar_recuperacion_password.py`
  - `execute(email, origen)`: consulta el límite **antes** de buscar la cuenta; si no admite, registra `warning` (origen, sin el correo) y vuelve sin hacer nada
  - Mismo retorno y mismo tiempo de respuesta para cuenta existente o no
- [ ] `src/identidad/interface_adapters/controllers/recuperacion_password_controller.py`: `solicitar(email, origen)`
- [ ] `src/identidad/frameworks/api/recuperacion_password_router.py`: toma `request.client.host` (el origen que ve la aplicación; detrás de Caddy, el de `X-Forwarded-For`)
- [ ] `src/identidad/frameworks/dependencies.py`: arma el caso de uso con el límite

### 5. Integración
- [ ] `src/app.py`: el `lifespan` llama a `esperar_pendientes` al apagar
- [ ] `tests/conftest.py`: `ENVIO_MODO=inmediato` antes de importar `settings` (como `DB_POOL`) y una fixture automática que reinicia despachador y límite entre tests
- [ ] Revisar los usos de `SmtpCanalEnvio`/`enviar_email` ya existentes (`tests/unit/inc5`, `inc8`, steps de US-MF-04a, US-MF-02, US-RT-06): cada uno sigue ejercitando el envío real o su doble sin cambios
- [ ] `docs/INSTALACION.md`: una línea sobre `FORWARDED_ALLOW_IPS` (hoy solo lo fija `deploy/servidor/docker-compose.yml`) y el origen del límite

## Tests (se escriben en las fases 4 a 6, no se hacen en la fase 3)

| Nivel | Qué cubre |
|---|---|
| Unitario | límite (3 por correo, 10 por origen, ventana, rechazo sin consumir cupo, barrido, correo en minúsculas); despachador (no espera, concurrencia máxima 5, fallo registrado, apagado con espera y cancelación, modo inmediato); caso de uso con límite |
| Integración | `POST /recuperar-password/solicitar` cuarto pedido idéntico y sin token ni correo; origen distinto no comparte cupo; crear una actividad con 60 destinatarios y canal lento responde sin esperar (el test falla si el request vuelve a esperar al canal); la recuperación responde sin esperar |
| BDD | los 8 escenarios del `.feature`, en `tests/step_defs/transversal/` |
| Guarda | el despachador y el límite dependen de un solo proceso: lo cubre la guarda de `IM-05` que ya existe (`tests/unit/inc12/test_un_solo_proceso.py`, que impide `--workers` y réplicas); las listas de excepciones de `test_guardas_con_excepciones.py` no crecen |

## Fuera de este plan (fase 8, documentación)

- Enmienda de `ADR-006` (envío fuera del request, medición, pérdida posible de un correo si el proceso cae)
- `CHANGELOG` (`[Unreleased]`), matriz de trazabilidad (RF-14 y recuperación), `DOCUMENTATION-MAP`
- Medición de los 60 destinatarios con canal de 200 ms, en el reporte de calidad

## Riesgos de implementación

- **CBO de `publico.py`:** ya concentra tres avisos y el envío suelto; si el pre-push lo marca, se separa por responsabilidad (avisos / email suelto) y no se esquiva la métrica.
- **Loops de la suite:** el semáforo y las tareas viven en el loop donde se crean; por eso el modo `inmediato` es el de la suite y los tests del despachador crean su propia instancia.
- **Tests que esperaban el correo al terminar el request** quedan igual (modo `inmediato`); si alguno depende del orden de un log del caso de uso, se ajusta ahí.

**Estado:** 5/5 secciones completadas
