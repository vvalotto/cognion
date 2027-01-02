# Incremento 14 — Evaluación de trabajos prácticos: requerimientos

> Estado: **aprobado por Víctor** (2026-12-31), incluidas las propuestas. La versión vigente de `RF-27` a `RF-34` está en
> [`RF_v1.md`](RF_v1.md); este documento queda como registro de la elicitación y no se actualiza.
> Plan: [Incremento 14](../plans/inc14/inc14-trabajos-practicos-plan.md), `v1.4.0`.
> Origen: [descubrimiento](../requirements/inc14-trabajos-practicos-descubrimiento.md).
>
> **[D]** = decidido por Víctor. **[P]** = propuesto en la elicitación y aceptado al aprobar. Lo que no lleva marca describe cómo se evalúa hoy.

## Objetivo

Reemplazar la planilla: que cada docente evalúe desde el celular, durante la presentación, y que Cognión calcule la
nota de cada entrega y la nota final del trabajo práctico.

## Términos

| Término | Significado |
|---|---|
| Trabajo práctico (TP) | El trabajo que atraviesa la cursada, compuesto por N entregas y una entrega final |
| Entrega | Instancia de evaluación con su consigna y su rúbrica |
| Rúbrica | Lista de criterios de una entrega |
| Evaluación | Lo que un docente marca para un grupo en una entrega |
| Entrega final | Cierre del TP: presentación oral y presentación del material |

## Requerimientos

**RF-27 — Definir el trabajo práctico, sus entregas y sus rúbricas**
El docente define el TP de una materia: sus entregas, en orden, cada una con nombre, consigna y rúbrica.
- La cantidad de entregas es libre [D]. Cada rúbrica tiene uno o más criterios, propios de esa entrega [D].
- Todos los criterios pesan lo mismo dentro de la entrega, y todas las entregas pesan lo mismo en el promedio.
- El TP se aplica a una o más comisiones de la materia y se puede copiar para otra cursada [P].
- La rúbrica no se puede cambiar una vez que un docente confirmó una evaluación con ella [D].

**RF-28 — Armar los grupos de una comisión**
Cualquier docente de la comisión arma los grupos con estudiantes inscriptos en ella; no hay un responsable único [D].
- Un estudiante está en un solo grupo por TP. El sistema muestra quiénes quedaron sin grupo [P].
- Cambiar a un estudiante de grupo, o su baja de la comisión, no modifica las evaluaciones ya hechas [P].

**RF-29 — Repartir los grupos entre los docentes**
Cualquier docente de la comisión indica quiénes evalúan a cada grupo [D]. Tienen que estar asignados a la comisión.
- La asignación vale para todas las entregas y se puede cambiar en una entrega puntual [P].
- Un grupo puede tener uno o varios docentes [D].

**RF-30 — Evaluar una entrega desde el celular**
El docente elige la entrega y el grupo, durante la exposición o después [D], y marca cada criterio con un toque: Insuficiente, Alcanzado o Superado [D].
- Ve primero los grupos que le tocan y cuáles le faltan [P].
- Lo marcado se guarda a medida que avanza. Para confirmar tienen que estar todos los criterios [P].
- Puede agregar una observación propia, opcional [P].
- No ve lo que marcaron los demás hasta confirmar lo suyo [D].
- Puede corregir su evaluación mientras la entrega no esté cerrada para ese grupo [P].

**RF-31 — Calcular y cerrar la nota de una entrega**
- Insuficiente vale 4, Alcanzado 7 y Superado 10. La escala es fija en esta versión [P].
- La nota de cada docente es el promedio de sus criterios. La nota de la entrega es el promedio de las notas de los
  docentes que confirmaron [D], y es la misma para todo el grupo [D].
- Nivel: menos de 5,5, Insuficiente; desde 5,5, Alcanzado; desde 8,5, Superado.
- Cuando confirmaron todos los docentes del grupo, se calcula la nota, pero **no se publica sola**: un docente del grupo la
  revisa y cierra la entrega con un paso aparte. Recién ahí la ve el grupo [D].
- Si falta alguno, un docente del grupo puede cerrarla igual: el sistema avisa quién falta y no cuenta en el promedio [D].
- No hay reentregas: una entrega insuficiente queda con su nota y el grupo mejora en la siguiente [D].
- Una entrega cerrada se puede reabrir, y queda registrado quién lo hizo y cuándo [P].
- Los docentes de la comisión pueden ver qué puso cada docente, cuándo, y qué se corrigió, para responder reclamos [D].

**RF-32 — Evaluar la entrega final**
- **Oral:** cada docente pone una nota de 1 a 10 a **cada estudiante** [D]. Si evalúan varios, se promedian.
- **Material:** un único valor por grupo (Insuficiente, Alcanzado o Superado), que carga uno de sus docentes [P].

**RF-33 — Calcular la nota final y ver el resumen**
- Nota final de cada estudiante = 70 % promedio de las entregas + 20 % oral individual + 10 % material [D].
- Los pesos se pueden cambiar por TP y tienen que sumar 100 % [P].
- Se redondea a entero recién al final; una nota terminada en ,5 sube. El nivel se calcula antes de redondear.
- Mientras falte un componente, la nota figura como pendiente y no se muestra un valor parcial como definitivo.
- El docente ve el resumen de la comisión (grupos por entregas y nota final por estudiante) [P] y lo exporta a **PDF** [D].

**RF-34 — El estudiante ve las notas de su grupo**
Cada estudiante ve, de su propio grupo [D]:
- la nota de cada criterio de cada entrega;
- la nota final de cada entrega;
- la nota final de todas las entregas (el promedio) y, cuando está completa, su nota final del TP con su oral y el material.

Condiciones:
- Una entrega aparece apenas se cierra para su grupo, sin esperar a los demás [D].
- La nota de un criterio es el promedio de los docentes; no se muestra qué puso cada uno [P].
- No ve notas de otros grupos [D], ni la nota oral de sus compañeros [P].
- Las observaciones no se le muestran: quedan para los docentes [P].

Ejemplo de RF-33, inventado: entregas 7,50, oral 8 y material Superado → 5,25 + 1,60 + 1,00 = 7,85 → **8**, Alcanzado.

## Atributos de calidad

En [su propio documento](inc14-trabajos-practicos-atributos-calidad.md). En orden: seguridad, usabilidad, trazabilidad,
confiabilidad y exactitud del cálculo.

## Fuera de esta versión

- Reentregas [D].
- Subir los archivos de las entregas a Cognión [D].
- Variar por integrante la nota de las entregas [D].
- Combinar la nota del TP con los cuestionarios [P].
- Escalas distintas de I/A/S y pesos por criterio o por entrega [P].

## Preguntas abiertas

1. **Ausencias** (Víctor, 2026-12-31: a definir). Propuesta para no frenar: no registrar asistencia; quien no tiene
   nota oral queda con la nota final **pendiente**, y el docente la carga cuando se resuelva.

## Respondidas (Víctor, 2026-12-31)

- Reentregas: no hay. Administración: cualquier docente de la comisión.
- La otra materia tiene las mismas características: misma escala y misma estructura de entrega final.
