# Transversal — Plan de resolución

> Propuesta, sin aprobar. Cubre el hallazgo mayor. Los esfuerzos son estimaciones.
> Todos los pasos tocan `src/`: van por US-IEDD.

| Paso | Cambio | Resuelve | Esfuerzo | Riesgo |
|---|---|---|---|---|
| **TRA-PR-01** | Que cada request autenticado y la conexión del canal en vivo comprueben que la cuenta sigue activa (enmienda de `ADR-013`) | `DI-01` | 4 h | **Medio:** suma una consulta por request y toca la autenticación de todos los contextos |

La comprobación necesita un dato de Identidad y `shared` no importa de ningún contexto: va como una
`Conexion` que registra `composicion/`.

## Orden

Antes de publicar la aplicación fuera de la red local. Mientras tanto, ante una cuenta que haya que
cortar: cambiar `SECRET_KEY` y reiniciar.

## Decisiones que faltan

- ¿La baja de una cuenta tiene que cortar la sesión al instante, o se acepta que dure hasta 8 horas y se
  anota en `ADR-013`? Propuesta: cortarla.

## Menores, sin planificar

`TRA-DI-02` a `04`, `TRA-SO-01` a `04`, `TRA-DOC-02` y `03` (tocan `src/`), `TRA-DOC-01` y `04` (ya
corregidas), las de [`01-codeguard.md`](01-codeguard.md) y `TRA-DR-01`.
