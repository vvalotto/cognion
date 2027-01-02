import { BookOpen } from "lucide-react"

import { Breadcrumb } from "@/components/Breadcrumb"
import { listarComisionesDelDocente, type ComisionDelDocente } from "@/lib/trabajos-practicos-api"
import { useConsulta } from "@/lib/use-consulta"

import { Aviso, AvisoDeError, FilaDeAcceso } from "./piezas"
import { rutaDeMateria } from "./rutas"

/** Las materias de las comisiones, en el orden en que llegan, con cuántas comisiones tiene cada una. */
function agruparPorMateria(comisiones: ComisionDelDocente[]) {
  const materias = new Map<string, { id: string; nombre: string; comisiones: number }>()
  for (const { materiaId, materiaNombre } of comisiones) {
    const materia = materias.get(materiaId)
    if (materia) materia.comisiones += 1
    else materias.set(materiaId, { id: materiaId, nombre: materiaNombre, comisiones: 1 })
  }
  return [...materias.values()]
}

/** Entrada a los trabajos prácticos del Docente: primero la materia, como en Banco y Actividades. */
export function MateriasTrabajosPracticos() {
  const { datos: comisiones, error } = useConsulta(listarComisionesDelDocente)

  return (
    <div>
      <Breadcrumb grande items={[{ label: "Trabajos prácticos" }]} />
      <h1 className="text-[21px] font-semibold">Mis materias</h1>
      <p className="mt-1 text-[13px] text-muted-foreground">
        Elegí una materia para ver los trabajos prácticos de sus comisiones.
      </p>
      {error !== null && <AvisoDeError mensaje="No se pudieron cargar tus materias." />}
      {comisiones === null && error === null && (
        <p className="mt-4 text-sm text-muted-foreground">Cargando…</p>
      )}
      {comisiones?.length === 0 && (
        <Aviso tono="gris">Todavía no tenés comisiones asignadas. Las asigna el administrador.</Aviso>
      )}
      <ul className="mt-4 flex flex-col gap-2.5">
        {agruparPorMateria(comisiones ?? []).map(({ id, nombre, comisiones: cuantas }) => (
          <FilaDeAcceso
            key={id}
            icono={BookOpen}
            titulo={nombre}
            detalle={cuantas === 1 ? "1 comisión" : `${cuantas} comisiones`}
            to={rutaDeMateria(id)}
          />
        ))}
      </ul>
    </div>
  )
}
