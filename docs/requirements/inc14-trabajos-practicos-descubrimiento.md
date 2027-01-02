# Incremento 14 — Evaluación de trabajos prácticos: descubrimiento

> Estado: base para el event storming (2026-12-31).
> Fuentes: conversación con Víctor y dos planillas de Gestión de Proyectos: una plantilla y una de otro cuatrimestre
> con notas (12 grupos, 31 estudiantes). Las planillas tienen datos personales y **no se copian al repositorio**; acá
> no figuran nombres ni notas.
> Siguiente paso: [requerimientos](../rf/inc14-trabajos-practicos-requerimientos.md) y
> [plan](../plans/inc14/inc14-trabajos-practicos-plan.md).

## El problema

Los estudiantes hacen un trabajo práctico en grupo a lo largo de la cursada, con entregas periódicas que presentan ante
los docentes. Hoy se evalúa en una planilla. Cognión solo evalúa cuestionarios individuales.

## Cómo se evalúa hoy

1. Se arma una planilla por cursada, con los grupos y una hoja por entrega (E1 a E5), más la entrega final.
2. En cada presentación, cada docente marca los criterios de la rúbrica: Insuficiente (4), Alcanzado (7) o Superado (10).
3. Cada criterio se promedia entre los docentes que evaluaron, y la nota de la entrega es el promedio de los criterios.
4. La nota del trabajo es el promedio de las entregas, igual para todo el grupo.
5. En la entrega final se califica la exposición oral, de 1 a 10, y la presentación del material, con I/A/S.
6. La nota final de cada estudiante es 70 % entregas, 20 % oral y 10 % material, redondeada a entero.

Niveles: menos de 5,5, Insuficiente; desde 5,5, Alcanzado; desde 8,5, Superado. Las rúbricas tienen de 3 a 6 criterios.

## Qué mostró la planilla con notas

| Hallazgo | Consecuencia |
|---|---|
| E1 la evaluaron 3 docentes a todos los grupos; de E2 a E5, dos parejas con 6 grupos cada una | Hay que saber qué docentes evalúan a cada grupo |
| Cada docente completó todos los criterios de los grupos que evaluó | Promediar por criterio o por docente da lo mismo; se conserva si se exige completar todo |
| El oral lo calificó un solo docente, por estudiante, y varió dentro de 9 de los 12 grupos | El oral es individual |
| La nota oral de grupo quedó vacía y ninguna fórmula la usa | No hace falta |
| El material fue igual para todos los integrantes de cada grupo | Alcanza con un valor por grupo |
| Hay 3 observaciones, 2 firmadas a mano | Observación opcional, de cada docente |
| El texto dice «promedio de las 3 columnas» y la fórmula usa 70/20/10; cambia la nota entera de 9 de 31 estudiantes | Víctor confirmó 70/20/10 |

## Decisiones de Víctor (2026-12-31)

- La cantidad de entregas es libre: una materia pasa a ser anual y tendrá más de 5. La otra materia funciona igual.
- Evalúan varios docentes, cada uno por su cuenta y desde el celular, con opciones simples. La nota es el promedio.
- La nota de las entregas es del grupo. El oral es por estudiante. Nota final: 70/20/10.
- Un docente no ve lo de los demás mientras evalúa. Una entrega se puede cerrar aunque falte un docente.
- La nota no se publica sola: un docente la revisa y cierra la entrega. El grupo la ve recién ahí.
- La rúbrica no cambia una vez usada. No hay reentregas: lo insuficiente se mejora en la entrega siguiente.
- Cualquier docente de la comisión arma los grupos y el reparto.
- El estudiante ve, de su grupo, la nota de cada criterio, de cada entrega y de todas las entregas.
- El resumen final se exporta a PDF. Los archivos de las entregas no se suben a Cognión.

## Para resolver en el event storming

- Ausencias: qué pasa si un estudiante falta a una presentación o al oral final.
- Qué pasa con un trabajo a medio evaluar cuando se cierra la comisión.
- Cambios de grupo y bajas durante la cursada.
- Si el estudiante ve las observaciones de los docentes, y qué ve mientras una entrega está reabierta.
- Nombre y límites del contexto acotado nuevo.
