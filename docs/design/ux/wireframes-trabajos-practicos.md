# BC Trabajos prácticos — Wireframes

> Estado documental: **aprobado por Víctor** (2027-01-01).
>
> Alcance: Incremento 14, `RF-27` a `RF-34`. Reglas: [modelo de dominio](../domain/BC-trabajos-practicos-modelo.md) y
> [`ADR-044`](../../adr/ADR-044-contexto-trabajos-practicos.md). Medidas:
> [atributos de calidad](../../rf/inc14-trabajos-practicos-atributos-calidad.md).
>
> Prototipo: [`trabajos-practicos.html`](prototipos/trabajos-practicos.html), con datos ficticios. Si el prototipo y este
> texto se contradicen, manda el prototipo. La barra «Maqueta» permite cambiar de persona y de momento de la cursada, y
> cortar la red; no es parte del diseño.

## 1. Principios

- **Evaluar es la tarea principal y se hace con una mano:** un toque por criterio, botones de 52 px de alto y la acción
  principal fija abajo. El resto de los botones mide al menos 44 px.
- **Lo que falta va primero:** el próximo grupo por evaluar aparece destacado y se abre con un toque.
- **Cada pantalla tiene la forma de su tarea** (§3), en lugar de una misma lista de tarjetas.
- **Confirmar y cerrar son dos pasos.** Confirmar es «terminé lo mío»; cerrar es «que lo vea el grupo».
- El color y los íconos nunca van solos: cada valor lleva su palabra, su letra (I, A, S) o su nota.

## 2. Dónde entra

Ítem nuevo de menú, **«Trabajos prácticos»**, para el Docente (entre «Actividades» y «Reportes») y para el Estudiante
(entre «Mis Actividades» y «Mi Desempeño»).

**Se entra por la materia** (pedido de Víctor, 2027-01-02; reemplaza al selector de comisión del prototipo): «Mis materias» →
comisiones de la materia, con el trabajo práctico de cada una → inicio de la comisión. Es el mismo camino que Banco de Preguntas y
Actividades. El Estudiante ve sus trabajos agrupados por materia y abre uno. También hay una tarjeta «Trabajos prácticos» en los dos
inicios.

**Breadcrumb** en todas las pantallas, con el componente `Breadcrumb` de Cognión y enlaces de 44 px de alto:
«Trabajos prácticos › {materia} › {comisión}» hasta el inicio de la comisión y, desde ahí, «Comisión › {entrega} › {grupo}»,
«Comisión › Grupos › {grupo}», «Comisión › Rúbricas › {entrega}». En el Estudiante, «Inicio › Trabajos prácticos › {trabajo}». Reemplaza a los enlaces de «volver».

**Menú del trabajo práctico** (Docente): Evaluar, Grupos, Rúbricas y Resumen, con ícono y palabra. Está en todas las
pantallas salvo Evaluar un grupo, que deja el lugar a los criterios, y la pantalla actual de la comisión.

**Íconos** de `lucide-react`, que ya está instalado:

| Uso | Íconos |
|---|---|
| Valores | `X` Insuficiente · `Check` Alcanzado · `Star` Superado |
| Estado del grupo | `Circle` sin empezar · `Pencil` a medias · `Clock` falta un docente · `LockOpen` lista para cerrar · `Lock` cerrada · `RotateCcw` reabierta |
| Secciones | `ClipboardCheck` Evaluar · `Users` Grupos · `ListChecks` Rúbricas · `Table2` Resumen |
| Partes de la nota | `ClipboardCheck` entregas · `Mic` oral · `Package` material |
| Guardado | `CloudCheck` guardado · `CloudOff` sin conexión |

La maqueta también pone íconos en el menú general. Eso cambia toda la aplicación (`AppNav.tsx`), no solo este módulo; aprobado (§6).

## 3. Pantallas del Docente

| Pantalla | Qué muestra | Acciones | RF |
|---|---|---|---|
| Inicio (`inicio`) | Comisión, entregas en pestañas más «Entrega final», barra de avance («Evaluaste 2 de 4 grupos»), próximo grupo destacado, «Tus otros grupos» con su estado y «Grupos de otros docentes» plegado | «Evaluar», «Seguir evaluando» o «Revisar y cerrar» el próximo grupo; entrar a otro | 30 |
| Evaluar (`evaluar`) | Criterios numerados, que pasan a tilde al marcarlos; barra de avance abajo; observación; quiénes ya confirmaron, sin sus valores. Sin menús, para ganar lugar | «Confirmar mi evaluación» | 30 |
| Revisar (`revisar`) | La nota sobre una escala de 4 a 10 con los cortes de cada nivel, quién falta, tabla de criterios por docente coloreada por valor, observaciones, historial | «Corregir lo mío», «Cerrar y mostrar al grupo», «Reabrir la entrega», «Evaluar {siguiente grupo}» | 31 |
| Entrega final (`final`) | Material del grupo; por estudiante, oral de 1 a 10, ausencia y su nota, con una barra que muestra cuánto aporta cada parte | «Cerrar y mostrar a los estudiantes», «Reabrir la nota final» | 32, 33 |
| Resumen (`resumen`) | Entregas cerradas, promedio y finales cerradas; grupos por entregas, coloreado por nivel; nota final por estudiante | «Exportar a PDF» | 33 |
| Grupos (`grupos`, `grupo`) | Estudiantes sin grupo, destacados; integrantes de cada grupo con sus iniciales, y sus docentes | «Armar un grupo», «Sumar estudiantes» a uno ya armado, «Cambiar de grupo», asignar docentes, cambiarlos en una entrega | 28, 29 |
| Rúbricas (`definir`, `entrega`) | Entregas como línea de tiempo de la cursada (fija, editable o anulada), criterios, pesos y comisiones donde se usa | Agregar o editar una entrega, anularla en la comisión, aplicar a otra comisión, copiar | 27 |
| Sin trabajo práctico | «Esta comisión no tiene un trabajo práctico» | «Definir trabajo práctico», «Copiar uno anterior» | 27 |

**Estado de un grupo en la lista:** «Sin empezar» · «2 de 4 criterios» · «Falta {docente}» · «Lista para cerrar» · «Cerrada», con su nota ·
«Reabierta». En los grupos de otros docentes: «Sin evaluar» o «Confirmaron 1 de 2».

### Detalles de Evaluar

- Cada toque se guarda solo: «Guardando…» y después «Guardado».
- **Sin red:** «Sin conexión: no se guardó. Reintentando…». Lo no guardado queda con borde punteado y no se puede confirmar
  hasta que vuelva la conexión.
- «Confirmar» con criterios sin marcar lleva al primero que falta y lo señala.
- Al corregir después de confirmar, cada cambio queda en el historial y recalcula la nota.

### Quién ve qué

- Un docente del grupo ve los valores ajenos después de confirmar los suyos.
- En el oral no hay confirmación: ve la nota de otro docente para un estudiante cuando ya puso la suya. Hasta
  el cierre, el historial de la entrega final le muestra solo sus propios cambios.
- Un docente que no evalúa a ese grupo ve las notas cuando la entrega se cierra.

## 4. Pantalla del Estudiante (`mio`)

Su grupo, el promedio de las entregas sobre la escala de niveles, y «Tu recorrido»: una línea con cada entrega y su nota; al abrirla, la nota de cada criterio. Estados sin nota:
«Sin nota», «En revisión» y «Anulada». La nota final es la última parada y aparece al cerrarse, con el cálculo, su oral y el material. No ve
observaciones, qué puso cada docente ni el oral de sus compañeros (`RF-34`).

## 5. Diálogos

| Diálogo | Contenido | Confirma |
|---|---|---|
| Cerrar una entrega | La nota que va a ver el grupo y, si falta un docente, que no cuenta en el promedio | «Cerrar y mostrar» |
| Reabrir una entrega | El grupo pasa a ver «En revisión»; queda registrado quién y cuándo | «Reabrir» |
| No se presentó al oral | La nota final queda en 4, Insuficiente, sin importar el resto | «Marcar ausente» (rojo) |
| Cerrar la nota final | La nota de cada estudiante. No se habilita con notas pendientes | «Cerrar y mostrar» |
| Sumar estudiantes | Los de la comisión que no tienen grupo. Solo sin evaluaciones confirmadas | «Sumar» |
| Cambiar de grupo | Conserva las notas que tuvo | «Cambiar de grupo» |
| Anular una entrega | Deja de contar en esta comisión; lo evaluado no se borra. No se puede deshacer | «Anular entrega» (rojo) |
| La nota final está cerrada | Aparece al reabrir una entrega, anular o agregar una, cambiar pesos o cambiar de grupo. Dice qué grupo hay que reabrir primero | Solo «Entendido» |
| Cerrar la comisión (pantalla actual) | Se suma lo que queda sin terminar. No impide cerrar | «Cerrar comisión» (rojo) |

## 6. Aprobado por Víctor (2027-01-01)

1. Para cerrar una entrega, el docente tiene que haber confirmado la suya: si no, estaría cerrando una nota que no puede ver.
2. Las reglas de visibilidad del oral y de los docentes que no evalúan al grupo (§3, «Quién ve qué»).
3. Si se edita una rúbrica que todavía no quedó fija y un docente ya había marcado criterios sin confirmar, esas marcas se
   pierden y tiene que volver a marcar.
4. La maqueta mide cuánto se tarda en evaluar un grupo. **Sigue abierto el tiempo máximo:** no se registró un valor.
5. Íconos en el menú general para toda la aplicación, no solo dentro de Trabajos prácticos.

El mismo día se agregaron «Sumar estudiantes» y las reglas D1 a D7 del [plan](../../plans/inc14/inc14-trabajos-practicos-plan.md).

Se revisó en tamaño de iPhone en el navegador; no hay registro de la prueba en el iPhone real.

## 7. Responsive y accesibilidad

Diseñado a 390 px de ancho; en una computadora, el contenido se centra a 760 px. Los campos de texto usan letra de 16 px para
que el iPhone no haga zoom. Los diálogos usan `ConfirmarModal`, se cierran con `Esc` y devuelven el foco. Los botones de
valor informan cuál está elegido (`aria-pressed`) y los mensajes de guardado se anuncian (`role="status"`).

La maqueta no simula «Definir trabajo práctico», «Copiar», «Aplicar a otra comisión» ni el PDF: avisan que no están.
