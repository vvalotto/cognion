import { useCallback, useState } from "react"
import { useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import {
  eliminarActividad,
  obtenerActividad,
  type ActividadResumenResponse,
} from "@/lib/actividad-evaluativa-api"
import { ApiError } from "@/lib/api-client"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

/** Lo que la lista de actividades necesita para avisar qué se eliminó. */
export interface EstadoActividadEliminada {
  eliminada: string
  avisada: boolean
}

function tituloDeActividad(actividad: ActividadResumenResponse): string {
  return actividad.titulo || `Actividad del ${new Date(actividad.fechaApertura).toLocaleString()}`
}

/** Confirmación de eliminar una actividad que nadie inició (`#doc-eliminar-actividad`, `US-MF-02`). */
export function EliminarActividad() {
  const { actividadId } = useParams<{ actividadId: string }>()
  const navigate = useNavigate()

  const { datos: actividad } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (actividadId ? obtenerActividad(actividadId, signal) : null),
      [actividadId],
    ),
  )
  const [avisar, setAvisar] = useState(false)
  const [eliminando, setEliminando] = useState(false)
  const [rechazada, setRechazada] = useState(false)
  const senalDeEnvio = useSenalDeEnvio(actividadId)

  const rutaDetalle = `/actividad-evaluativa/actividades/${actividadId}`

  if (actividad === null) {
    return <p className="text-sm text-muted-foreground">Cargando…</p>
  }

  // El correo de apertura solo importa mientras la actividad se pueda rendir.
  const admiteAviso = actividad.estado !== "cerrada"

  async function handleEliminar() {
    if (!actividad || eliminando) return
    setEliminando(true)
    const signal = senalDeEnvio()
    const avisada = admiteAviso && avisar
    try {
      await eliminarActividad(actividad.id, avisada, signal)
    } catch (err) {
      if (signal?.aborted) return
      setEliminando(false)
      if (err instanceof ApiError && err.status === 422) {
        setRechazada(true)
        return
      }
      throw err
    }
    const estado: EstadoActividadEliminada = { eliminada: tituloDeActividad(actividad), avisada }
    void navigate(`/actividad-evaluativa/materias/${actividad.materiaId}/actividades`, {
      state: estado,
    })
  }

  return (
    <div>
      <Breadcrumb
        items={[
          { label: "Mis materias", to: "/actividad-evaluativa/materias" },
          { label: tituloDeActividad(actividad), to: rutaDetalle },
          { label: "Eliminar actividad" },
        ]}
      />
      <h1 className="text-lg font-semibold">¿Eliminar esta actividad?</h1>
      <p className="mt-1 text-sm text-muted-foreground">{tituloDeActividad(actividad)}</p>

      {rechazada ? (
        <>
          <p
            role="alert"
            className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
          >
            No se puede eliminar: un estudiante ya la inició.
          </p>
          <Button variant="outline" className="mt-4" onClick={() => void navigate(rutaDetalle)}>
            Volver a la actividad
          </Button>
        </>
      ) : (
        <>
          <div
            role="alert"
            className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
          >
            <p className="font-medium">No se puede deshacer desde la aplicación</p>
            <p>La actividad deja de verse para vos y para los estudiantes.</p>
          </div>

          {admiteAviso && (
            <Card className="mt-4 p-4">
              <label className="flex cursor-pointer items-start gap-2 text-sm">
                <input
                  type="checkbox"
                  className="mt-1"
                  checked={avisar}
                  onChange={(event) => setAvisar(event.target.checked)}
                  aria-describedby="ayuda-aviso"
                />
                <span className="font-medium">Avisar a los estudiantes por correo</span>
              </label>
              <p id="ayuda-aviso" className="mt-1 pl-6 text-xs text-muted-foreground">
                Les llegó un correo cuando se creó. Si no marcás la casilla, no se envía nada.
              </p>
            </Card>
          )}

          <div className="mt-4 flex gap-2">
            <Button
              variant="destructive-solid"
              disabled={eliminando}
              onClick={() => void handleEliminar()}
            >
              {eliminando ? "Eliminando…" : "Sí, eliminar actividad"}
            </Button>
            <Button variant="outline" onClick={() => void navigate(rutaDetalle)}>
              Cancelar
            </Button>
          </div>
        </>
      )}
    </div>
  )
}
