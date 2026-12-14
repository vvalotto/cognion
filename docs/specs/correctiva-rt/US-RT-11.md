# US-RT-11: Limpieza de hallazgos menores de CodeGuard

**Estado**: `Aprobada` (Víctor, 2026-12-13)
**Iteración / Sprint**: Iteración correctiva 3 — Revisión técnica, historia 1 de 3
**Tipo**: `refactor` (backend; sin pantallas ni cambio de comportamiento)
**Bounded Context**: todos (`Notificaciones`, `Identidad`, `Banco de Preguntas`, `Actividad Evaluativa`, `Analytics`) y `shared`
**Hallazgos**: `NOT-CG-01/02`, `IDE-CG-01/02`, `BAN-CG-01/02`, `ACT-CG-01/02`, `ANA-CG-01/02/03`, `TRA-CG-01/02` de la [revisión técnica](../../revision-tecnica-2026-12/)
**Issue**: [#776](https://github.com/vvalotto/cognion/issues/776)

---

## Fuente de verdad UX

No cambia ninguna pantalla ni ninguna respuesta de la API.

---

## Descripción (lenguaje de negocio)

Como **responsable del sistema**,
quiero **sacar el código que nadie usa, las líneas demasiado largas y las funciones más complejas de lo que hace falta**,
para **que el código se lea mejor y los próximos cambios no tropiecen con ruido**.

---

## Especificación del comportamiento

**No cambia ningún comportamiento.** Los tests existentes pasan sin tocarse (salvo el de un caso de uso que se borra). Si un test tuviera que cambiar, eso es una corrección y no una limpieza: se frena y se consulta.

Estado verificado contra `develop` (`f5cfe73`); los números del 8 de diciembre cambiaron.

### A. Código sin uso (`NOT-CG-01`, `ANA-CG-01`, `ACT-CG-01`, `BAN-CG-01`)

Se borra lo que no llama nadie en `src/`, `tests/` ni `scripts/`:

- `notificaciones/frameworks/dependencies.py` entero (`get_canal_envio_port` y `get_comision_consulta_port`; era lo único del archivo).
- `analytics/frameworks/dependencies.py`: `get_estudiante_consulta_port`, `get_comision_consulta_port`, `get_pregunta_metadato_consulta_port`.
- `actividad_evaluativa/frameworks/dependencies.py`: `get_event_store`, `get_comision_consulta_port`.
- `banco_preguntas/use_cases/obtener_materia.py` (`ObtenerMateriaUseCase`) y su test; se corrigen las vistas de componentes que lo listan.

### B. Líneas de más de 100 caracteres (`*-CG-02`, `TRA-CG-01`)

Hoy hay **99 en `src/`** (Actividad Evaluativa 35, Identidad 33, Banco 11, Analytics 10, `shared` 5, Notificaciones 1 y 4 fuera de un contexto). Se parten a mano (docstrings y imports largos). Para que no vuelvan, se activa `E501` en `ruff` para `src/` (hoy está ignorada y nada lo controla); los tests quedan exceptuados.

### C. Complejidad ciclomática (`TRA-CG-02`, `IDE-CG-01`)

- `Settings._validar_entorno_estricto` (14) y `SQLAlchemyCuentaQueryRepository.listar` (11) se separan en pasos más chicos hasta quedar en 10 o menos, sin cambiar qué valida ni qué devuelve.

### D. Función repetida (`ANA-CG-03`)

- `_a_evento_almacenado` está igual en los dos adaptadores de desempeño de Analytics: queda en un solo lugar del mismo contexto. La de Actividad Evaluativa es de otro contexto y no se toca (no se importa entre contextos).

---

## Criterios de aceptación

```gherkin
Escenario: Nada de lo borrado lo usaba alguien
  Dado el código sin uso identificado
  Cuando se lo borra
  Entonces la aplicación arranca y no queda ninguna referencia a lo borrado

Escenario: Ninguna línea de src supera los 100 caracteres
  Dado el código de la aplicación
  Cuando se corre el control de longitud de línea
  Entonces no informa ninguna línea de más de 100 caracteres

Escenario: La longitud de línea queda vigilada
  Dado el control activado en la configuración de ruff
  Cuando alguien agrega una línea de más de 100 caracteres en src
  Entonces ruff lo informa

Escenario: Las dos funciones complejas bajan de 11
  Dado la validación de configuración y el listado de cuentas
  Cuando se mide su complejidad ciclomática
  Entonces ninguna supera 10

Escenario: El comportamiento no cambia
  Dado la suite de tests anterior a la limpieza
  Cuando se la corre sobre el código limpio
  Entonces pasa completa sin cambios en los tests
```

---

## Fuera de alcance

Los menores de DesignReviewer (se corrigen al tocar ese código; el trinquete impide que suban) y los hallazgos «descartados» de CodeGuard (ruido de la herramienta).
