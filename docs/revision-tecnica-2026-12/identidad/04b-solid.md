# Identidad — Principios SOLID

> Commit `78b9179`, 2026-12-08. Un incumplimiento es **Mayor** solo si tiene un costo concreto.

## Conclusión

| Principio | Resultado |
|---|---|
| **S** — Responsabilidad única | Se cumple en general; dos casos menores |
| **O** — Abierto/cerrado | No se cumple para las reglas de alta, y ya causó defectos |
| **L** — Sustitución | Contratos poco precisos |
| **I** — Segregación de interfaces | Un puerto de consulta demasiado ancho |
| **D** — Inversión de dependencias | Se cumple |

## S — Responsabilidad única

La mayoría de los 32 casos de uso hace una sola cosa.

- **IDE-SO-01 · Menor.** `EliminarCuentaUseCase` contiene una política distinta para cada perfil
  (`eliminar_cuenta.py:50-68`).
- **IDE-SO-02 · Menor.** `Usuario` reúne perfil, política de contraseña, contadores y baja. El
  bloqueo ya se separó en `bloqueo_cuenta.py`.

## O — Abierto/cerrado

| Cambio probable | Archivos existentes que hay que modificar |
|---|---|
| Una regla nueva sobre quién puede sumarse a una comisión | `autoregistrar_estudiante`, `registrar_estudiante`, `generar_invitacion`, `generar_invitacion_grupal` y la entidad `Comision` |
| Un camino de alta nuevo | Un caso de uso que copia la secuencia de los otros cuatro |
| Un perfil nuevo (por ejemplo, ayudante) | `TipoPerfil`, `Usuario`, `usuario_repository`, `models`, `eliminar_cuenta` y los permisos de las rutas |

- **IDE-SO-03 · Mayor.** El primer cambio ya ocurrió con el cierre de comisión (`US-MF-04a`): se
  actualizaron tres de los caminos y faltó el registro por invitación (`IDE-DI-03`). Es
  `IDE-DI-09`.
- **IDE-SO-04 · Menor.** Perfil nuevo: no está pedido.

## L — Sustitución

- **IDE-SO-05 · Menor.** Dos repositorios resuelven distinto el mismo caso: actualizar algo que no
  existe no hace nada en `usuario_repository.py:78` y lanza `ValueError` en
  `invitacion_repository.py:44`. Ningún puerto dice qué corresponde.
- **IDE-SO-06 · Menor.** `UsuarioRepositoryPort.guardar` no declara que puede lanzar
  `EmailYaRegistrado`, y el repositorio real lo hace (`email_unico`).

## I — Segregación de interfaces

| Puerto | Métodos | Uso |
|---|---|---|
| `ComisionQueryPort` | 7 | Cada caso de uso consumidor usa 1 |
| `InvitacionRepositoryPort` | 8 | Entre 1 y 4 por consumidor |
| `UsuarioRepositoryPort` | 7 | Entre 1 y 4 por consumidor |

- **IDE-SO-07 · Menor.** `ComisionQueryPort` junta consultas sin relación; cada doble de test debe
  implementar las siete. Los repositorios de 7 u 8 métodos son razonables.

## D — Inversión de dependencias

Los casos de uso dependen de puertos y `import-linter` lo hace cumplir. Las dependencias hacia
contextos de nivel superior están invertidas y se registran en `src/composicion/`.

- **IDE-SO-08 · Menor.** `BootstrapAdministradorUseCase` crea por su cuenta
  `CrearUsuarioUseCase` (`bootstrap_administrador.py:19`) en vez de recibirlo.
