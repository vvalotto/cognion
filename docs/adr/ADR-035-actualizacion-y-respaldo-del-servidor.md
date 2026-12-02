# ADR-035 — Actualización con un comando y respaldo diario con copia fuera del servidor

**Estado:** Aceptado (Víctor, 2026-12-02)
**Fecha:** 2026-12-02
**Origen:** hallazgos `AQ-02` y `DO-06` de la revisión de diseño; Incremento 12.
**Enmienda:** los escenarios 1 y 2 de Administrabilidad de `RNF_v1.md` (que no se modifica).
**Reemplaza:** `ADR-022` para el camino del servidor.

---

## Contexto

Los dos escenarios de administrabilidad figuran como «No cumple como está escrito». El primero pide que un push a `main` despliegue solo, y el CD construye y publica, pero no despliega. El segundo pide un respaldo mensual con 12 meses de retención: hoy el respaldo es diario y automático, conserva 30 copias (unos 30 días) y la copia fuera del servidor es manual. El sistema tiene un servidor y una sola persona que lo opera, y guarda evaluaciones con valor académico.

## Opciones consideradas

**Dónde escribir el cambio**

- Un `RNF_v2.md`: repite todos los atributos que no cambian.
- **Un ADR que enmiende** (elegida): `RNF_v1.md` queda intacto y el porqué queda registrado.

**Actualización**

- Automatizar el despliegue: exige que el CD tenga acceso al servidor y puede actualizar en medio de una clase.
- **Un comando que ejecuta el operador** (elegida).

**Copia fuera del servidor**

- **El servidor la envía a un destino configurable** (elegida): no ata a un lugar, y todavía no se sabe qué servidor va a ser.
- La computadora del operador baja las copias: solo corre si está encendida y llega al servidor.
- Almacenamiento en la nube: la nube está en espera del convenio, y tiene costo y credenciales.
- Seguir a mano: depende de que alguien se acuerde.

## Decisión

Para el camino del servidor Linux con Docker, los dos escenarios pasan a ser:

**Escenario 1: actualizar una versión.** Actualizar a una versión publicada es un solo comando (`cognion.sh desplegar <imagen>`), que respalda antes de tocar nada.

- Termina en menos de 10 minutos, incluida la descarga.
- La aplicación deja de responder menos de 2 minutos.
- Si la versión nueva no arranca, vuelve sola a la anterior.

El CD construye y publica; no despliega.

**Escenario 2: respaldo y recuperación.**

- Respaldo automático diario: se pierde como máximo un día.
- Se conservan las 30 últimas copias y, además, la primera de cada mes durante 12 meses.
- Después de cada respaldo, el servidor copia el archivo y su `sha256` con `rsync` al destino configurado (otra máquina por SSH o un disco montado).
- `cognion.sh estado` avisa si no hay destino configurado o si la última copia externa tiene más de 36 horas.
- Si la copia externa falla, el respaldo local queda y el error se registra.

## Justificación

Con un servidor y un operador, el despliegue manual con un comando alcanza, y deja elegir el momento. La retención de 12 meses cubre el caso de un dato alterado o borrado que se descubre meses después. Un destino configurable protege contra la pérdida del disco sin depender de una decisión de infraestructura que sigue abierta.

## Impacto en configuración

| Archivo | Cambio |
|---|---|
| `deploy/servidor/respaldar.sh` | Rotación con copias mensuales y copia externa |
| `deploy/servidor/cognion.sh` | `estado` informa y avisa sobre la copia externa |
| `deploy/servidor/.env.example` | `COGNION_COPIA_DESTINO` |
| `docs/INSTALACION.md` | Configurar el destino y la clave SSH; ensayo de restauración desde la copia |
| `docs/architecture/60` y `70`, `docs/traceability/matrix.md` | Escenarios nuevos y su estado (`RNF-ADM-1` y `RNF-ADM-2`) |

## Consecuencias

- ✅ Los dos escenarios pasan a describir algo que se puede cumplir y comprobar.
- ✅ No toca `src/` ni agrega un servicio externo.
- ⚠️ **Los tiempos de 10 y 2 minutos no están medidos en un servidor real.** El CI prueba el despliegue en `localhost`. Se miden junto con el ensayo de #624; hasta entonces el escenario 1 no pasa a «Validado».
- ⚠️ La vuelta atrás es solo de la imagen: las migraciones aplicadas no se deshacen. Si una dañara datos, hay que restaurar el respaldo previo.
- ⚠️ El servidor **no borra nada en el destino**: así un problema en el servidor no destruye las copias externas. El espacio del destino crece una copia por día y lo administra el operador.
- ⚠️ Las copias contienen datos de estudiantes y no van cifradas por la herramienta: el destino debe tener acceso restringido. Por SSH hace falta una clave que el `cron` pueda usar sin contraseña.
- ⚠️ Sin destino configurado el escenario 2 no se cumple; la herramienta lo avisa, no lo impide.
- ⚠️ La instalación local y la de GCP quedan fuera: siguen con la rotación de 30 copias y sin copia externa automática.
