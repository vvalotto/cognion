# Transversal — Principios SOLID

> Commit `78b9179`, 2026-12-08. Alcance: `src/shared/`, `src/composicion/`, `src/app.py`, `src/servidor.py`, `src/settings.py`.
> Un incumplimiento es **Mayor** solo si tiene un costo concreto.

## Conclusión

| Principio | Resultado |
|---|---|
| **S** — Responsabilidad única | Se cumple, salvo la configuración |
| **O** — Abierto/cerrado | Se cumple |
| **L** — Sustitución | Se cumple |
| **I** — Segregación de interfaces | Se cumple |
| **D** — Inversión de dependencias | Bien entre contextos; globales y un framework en una capa interna |

## S — Responsabilidad única

Un módulo por tema.

- **TRA-SO-01 · Menor.** `Settings` reúne base, tokens, correo, registros, verificador y la validación por
  entorno. Con su tamaño (140 líneas) todavía se lee bien.

## O — Abierto/cerrado

Un error de dominio nuevo se traduce a HTTP eligiendo su categoría, sin tocar el manejador. Una conexión
entre contextos nueva se registra en `composicion/` sin tocar al proveedor.

## L — Sustitución

`PyJWTIssuer`, `RelojDelSistema` y los adaptadores de `composicion/` respetan sus puertos.

## I — Segregación de interfaces

`JWTIssuerPort` y `Reloj` son mínimos.

## D — Inversión de dependencias

`Conexion` y `composicion/` resuelven bien las tres dependencias que iban al revés (`ADR-033`).

- **TRA-SO-02 · Menor.** `settings` y `engine` se crean al importar. Por eso un test que quiera otra
  configuración tiene que fijar variables de entorno antes de importar.
- **TRA-SO-03 · Menor.** `PyJWTIssuer` usa `datetime.now` en vez del puerto `Reloj`.
- **TRA-SO-04 · Menor.** `shared/interface_adapters/security/` importa FastAPI (`Depends`, `HTTPException`).
  Está ubicado ahí por `ADR-019`, pero es código de la capa de frameworks.
