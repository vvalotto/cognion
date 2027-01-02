import { ClipboardCheck, Lock, Plus } from "lucide-react"
import { useCallback } from "react"
import { useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { listarComisionesDelDocente, listarTrabajosDeMateria } from "@/lib/trabajos-practicos-api"
import { useConsulta } from "@/lib/use-consulta"

import { Aviso, AvisoDeError, FilaDeAcceso } from "./piezas"
import { rutaDeInicio } from "./rutas"

/** Las comisiones del docente en una materia, con el trabajo práctico de cada una; las cerradas, al final. */
export function ComisionesTrabajosPracticos() {
  const { materiaId = "" } = useParams<{ materiaId: string }>()
  const { datos, error } = useConsulta(
    useCallback(
      async (signal: AbortSignal) => {
        const [todas, trabajos] = await Promise.all([
          listarComisionesDelDocente(signal),
          listarTrabajosDeMateria(materiaId, signal),
        ])
        const comisiones = todas
          .filter((comision) => comision.materiaId === materiaId)
          .map((comision) => ({
            ...comision,
            trabajo: trabajos.find(({ comisiones_ids }) => comisiones_ids.includes(comision.id)),
          }))
          .sort((a, b) => Number(a.cerrada) - Number(b.cerrada))
        return { comisiones, materia: comisiones[0]?.materiaNombre }
      },
      [materiaId],
    ),
  )

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: "/trabajos-practicos" },
          { label: datos?.materia ?? "Materia" },
        ]}
      />
      <h1 className="text-[21px] font-semibold">{datos?.materia ?? "Comisiones"}</h1>
      <p className="mt-1 text-[13px] text-muted-foreground">
        Elegí una comisión para evaluar su trabajo práctico.
      </p>
      {error !== null && <AvisoDeError mensaje="No se pudieron cargar las comisiones." />}
      {datos === null && error === null && (
        <p className="mt-4 text-sm text-muted-foreground">Cargando…</p>
      )}
      {datos?.comisiones.length === 0 && (
        <Aviso tono="gris">No tenés comisiones asignadas en esta materia.</Aviso>
      )}
      <ul className="mt-4 flex flex-col gap-2.5">
        {datos?.comisiones.map(({ id, horario, cerrada, trabajo }) => (
          <FilaDeAcceso
            key={id}
            icono={cerrada ? Lock : trabajo ? ClipboardCheck : Plus}
            tono={trabajo && !cerrada ? "azul" : "gris"}
            titulo={horario}
            detalle={`${trabajo?.nombre ?? "Sin trabajo práctico"}${cerrada ? " · Comisión cerrada" : ""}`}
            to={rutaDeInicio(id)}
          />
        ))}
      </ul>
    </div>
  )
}
