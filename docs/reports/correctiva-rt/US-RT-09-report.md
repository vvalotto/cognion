# US-RT-09 — Recuperación de contraseña y envío de correo fuera del request

Issue #774 · Revisión técnica · Rama `feature/US-RT-09-recuperacion-y-envio`

## Qué se hizo
- **Límite de pedidos de recuperación (`IDE-DI-11`).** Puerto `LimiteDeRecuperacionPort` en Identidad y una implementación en memoria de ventana deslizante: 3 pedidos por correo y 10 por origen cada 15 minutos. Un pedido de más responde el mismo `202`, sin token ni correo; uno rechazado no consume cupo. El origen es `request.client.host` (detrás de Caddy, el de `X-Forwarded-For`).
- **El envío sale del request (`NOT-DI-03`).** `DespachadorDeEnvios` en `shared` toma el correo y lo manda desde una tarea del proceso, hasta 5 a la vez; un fallo se registra y no corta a los demás. `SmtpCanalEnvio(fuera_del_request=True)` lo usan los tres avisos de actividad y el correo de recuperación. Al apagar se esperan hasta 10 segundos.
- **`ADR-006` enmendado** con la medición, el costo aceptado (un correo se puede perder si el proceso cae justo después de responder) y cuándo revisarlo.
- Configuración nueva (todas con valor por omisión): `ENVIO_CONCURRENCIA`, `ENVIO_ESPERA_APAGADO_SEGUNDOS`, `RECUPERACION_MAX_POR_CORREO`, `RECUPERACION_MAX_POR_ORIGEN`, `RECUPERACION_VENTANA_MINUTOS`.

## Evidencia
`quality/reports/correctiva-rt/US-RT-09-quality.json`. 8 escenarios BDD (`@US-RT-09`), 5 tests de integración, 14 unitarios nuevos. Suite completa: 3800 pasaron, cobertura 98,17 %.

**Medición (`NOT-PR-04`):** el aviso de apertura a 60 estudiantes con un canal de 200 ms por correo vuelve en menos de 1 s; esperando uno por uno serían 12 s. No se midió contra un servidor de correo real.

## Desviaciones del plan
- **Sin decorador del canal.** El plan proponía una clase `CanalEnSegundoPlano`; sumaba una advertencia de `DesignReviewer` (la firma del puerto lleva tres textos), así que es un modo del mismo adaptador, `SmtpCanalEnvio(fuera_del_request=True)`, sin subir el tope.
- **Tests existentes.** Se ajustaron las firmas de la recuperación (`origen`, el límite) y dos dobles de `SmtpCanalEnvio` en tests de `US-RT-06`. En la suite el despachador corre en el momento (`ENVIO_MODO=inmediato`).
- **Instantánea de OpenAPI** regenerada (cambia solo la descripción del endpoint) y `api-schema.d.ts` con `npm run tipos`.

## No verificado
Envío real de correo, un servidor de correo con latencia real y el origen detrás de Caddy con un dominio (Issue #624).

## Fuera de alcance
Cola persistente y reintentos, limitar otros endpoints públicos, las invitaciones individuales (siguen dentro del request).
