# Identidad — DesignReviewer

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`designreviewer.json`](../corridas/2026-12-08-78b9179/designreviewer.json).

## Conclusión

**0 críticas y 45 advertencias.** Quedan 1 mayor, 23 menores y 21 descartadas. La herramienta
no vio ninguno de los defectos de comportamiento de [`04-diseno.md`](04-diseno.md).

## Hallazgos

| Id | Analizador | Módulo | Medido / umbral | Clase | Observación |
|---|---|---|---|---|---|
| IDE-DR-01 | LongMethod | `use_cases/iniciar_sesion.py` IniciarSesionUseCase | 45 / 40 | Mayor | La política de bloqueo está dentro del caso de uso; ver `IDE-DI-10` |
| IDE-DR-02 | DataClumps | `entities/usuario.py`  | 2 / 2 | Menor | Nombre, correo y clave viajan sueltos |
| IDE-DR-03 | DataClumps | `frameworks/cli/bootstrap_administrador.py`  | 2 / 2 | Menor | Nombre, correo y clave viajan sueltos |
| IDE-DR-04 | DataClumps | `interface_adapters/controllers/autoregistro_controller.py`  | 2 / 2 | Menor | Nombre, correo y clave viajan sueltos |
| IDE-DR-05 | FeatureEnvy | `use_cases/eliminar_cuenta.py` EliminarCuentaUseCase | 3 / 2 | Menor | La regla del administrador podría vivir con `bloqueo_cuenta` |
| IDE-DR-06 | LCOM | `entities/usuario.py` Usuario | 5 / 1 | Menor | Varias responsabilidades en la entidad; ver `IDE-SO-02` |
| IDE-DR-07 | LongMethod | `frameworks/repositories/cuenta_query_repository.py` SQLAlchemyCuentaQueryRepository | 58 / 40 | Menor | Consulta con filtros; legible |
| IDE-DR-08 | LongParameterList | `entities/ports/cuenta_query_port.py` CuentaQueryPort | 6 / 5 | Menor | Los filtros del listado de cuentas podrían ser un objeto |
| IDE-DR-09 | LongParameterList | `frameworks/repositories/cuenta_query_repository.py` SQLAlchemyCuentaQueryRepository | 6 / 5 | Menor | Los filtros del listado de cuentas podrían ser un objeto |
| IDE-DR-10 | LongParameterList | `interface_adapters/controllers/cuentas_controller.py` CuentasController | 6 / 5 | Menor | Controller con varios casos de uso |
| IDE-DR-11 | LongParameterList | `interface_adapters/controllers/cuentas_controller.py` CuentasController | 6 / 5 | Menor | Los filtros del listado de cuentas podrían ser un objeto |
| IDE-DR-12 | LongParameterList | `use_cases/listar_cuentas.py` ListarCuentasUseCase | 6 / 5 | Menor | Los filtros del listado de cuentas podrían ser un objeto |
| IDE-DR-13 | PrimitiveObsession | `entities/usuario.py` Usuario.crear | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-14 | PrimitiveObsession | `entities/usuario.py` Usuario.crear_estudiante | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-15 | PrimitiveObsession | `interface_adapters/controllers/autoregistro_controller.py` AutoregistroController.autoregistrar_docente | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-16 | PrimitiveObsession | `interface_adapters/controllers/autoregistro_controller.py` AutoregistroController.autoregistrar_estudiante | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-17 | PrimitiveObsession | `interface_adapters/controllers/registro_controller.py` RegistroController.registrar_estudiante | 4 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-18 | PrimitiveObsession | `interface_adapters/controllers/usuarios_controller.py` UsuariosController.crear_usuario | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-19 | PrimitiveObsession | `use_cases/autoregistrar_docente.py` AutoregistrarDocenteUseCase.execute | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-20 | PrimitiveObsession | `use_cases/autoregistrar_estudiante.py` AutoregistrarEstudianteUseCase.execute | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-21 | PrimitiveObsession | `use_cases/bootstrap_administrador.py` BootstrapAdministradorUseCase.execute | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-22 | PrimitiveObsession | `use_cases/crear_usuario.py` CrearUsuarioUseCase.execute | 3 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-23 | PrimitiveObsession | `use_cases/registrar_estudiante.py` RegistrarEstudianteUseCase.execute | 4 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-24 | PrimitiveObsession | `use_cases/registrar_estudiante_con_materia.py` RegistrarEstudianteConMateriaUseCase.execute | 4 / 3 | Menor | Sin objetos de valor para correo o credenciales; ver `IDE-DI-07` |
| IDE-DR-25 | DataClumps | `frameworks/api/comisiones_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| IDE-DR-26 | DataClumps | `frameworks/api/comisiones_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| IDE-DR-27 | DataClumps | `frameworks/api/cuentas_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| IDE-DR-28 | DataClumps | `frameworks/api/invitaciones_grupales_router.py`  | 3 / 2 | Descartada | Firmas que impone FastAPI |
| IDE-DR-29 | FeatureEnvy | `frameworks/repositories/comision_repository.py` SQLAlchemyComisionRepository | 4 / 2 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-30 | FeatureEnvy | `frameworks/repositories/comision_repository.py` SQLAlchemyComisionRepository | 10 / 3 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-31 | FeatureEnvy | `frameworks/repositories/invitacion_repository.py` SQLAlchemyInvitacionRepository | 5 / 2 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-32 | FeatureEnvy | `frameworks/repositories/invitacion_repository.py` SQLAlchemyInvitacionRepository | 10 / 0 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-33 | FeatureEnvy | `frameworks/repositories/invitacion_repository.py` SQLAlchemyInvitacionRepository | 10 / 0 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-34 | FeatureEnvy | `frameworks/repositories/token_recuperacion_password_repository.py` SQLAlchemyTokenRecuperacionPasswordRepository | 3 / 2 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-35 | FeatureEnvy | `frameworks/repositories/token_recuperacion_password_repository.py` SQLAlchemyTokenRecuperacionPasswordRepository | 6 / 0 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-36 | FeatureEnvy | `frameworks/repositories/token_recuperacion_password_repository.py` SQLAlchemyTokenRecuperacionPasswordRepository | 6 / 0 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-37 | FeatureEnvy | `frameworks/repositories/usuario_repository.py` SQLAlchemyUsuarioRepository | 9 / 2 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-38 | FeatureEnvy | `frameworks/repositories/usuario_repository.py` SQLAlchemyUsuarioRepository | 5 / 0 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-39 | FeatureEnvy | `frameworks/repositories/usuario_repository.py` SQLAlchemyUsuarioRepository | 11 / 1 | Descartada | Traducir entre ORM y entidad es la tarea del repositorio |
| IDE-DR-40 | LCOM | `entities/comision.py` Comision | 3 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| IDE-DR-41 | LCOM | `entities/errors.py` CuentaBloqueadaTemporalmenteError | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| IDE-DR-42 | LCOM | `entities/invitacion.py` Invitacion | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| IDE-DR-43 | LCOM | `frameworks/repositories/usuario_repository.py` SQLAlchemyUsuarioRepository | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| IDE-DR-44 | LCOM | `frameworks/security/password_hasher.py` BcryptPasswordHasher | 2 / 1 | Descartada | Operaciones independientes sobre su propio estado; partirla no aporta |
| IDE-DR-45 | LongParameterList | `frameworks/api/cuentas_router.py`  | 7 / 5 | Descartada | Parámetros de consulta de FastAPI |
