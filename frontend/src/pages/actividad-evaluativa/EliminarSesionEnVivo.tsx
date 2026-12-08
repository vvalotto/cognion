import { useCallback, useState } from "react"
import { useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { ApiError } from "@/lib/api-client"
import { obtenerComision } from "@/lib/identidad-comisiones-api"
import {
  eliminarSesion,
  listarParticipantes,
  obtenerEstadoSesion,
} from "@/lib/sesion-en-vivo-api"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"
import { useNombreMateria } from "@/pages/identidad/useNombreMateria"

/** Confirmación de eliminar una sesión que nunca se inició (`#doc-eliminar-sesion`, `US-MF-02`). */
export function EliminarSesionEnVivo() {
  const { sesionId } = useParams<{ sesionId: string }>()
  const navigate = useNavigate()

  const { datos: estado } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (sesionId ? obtenerEstadoSesion(sesionId, signal) : null),
      [sesionId],
    ),
  )
  const { datos: participantes } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (sesionId ? listarParticipantes(sesionId, signal) : null),
      [sesionId],
    ),
  )
  const comisionId = estado?.comisionId
  const { datos: comision } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (comisionId ? obtenerComision(comisionId, signal) : null),
      [comisionId],
    ),
  )
  const [eliminando, setEliminando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const nombreMateria = useNombreMateria(comision?.materiaId)
  const senalDeEnvio = useSenalDeEnvio(sesionId)
  const cantidadParticipantes = participantes?.length ?? null

  if (estado === null || comision === null) {
    return <p className="text-sm text-muted-foreground">Cargando…</p>
  }

  const rutaComision = `/actividad-evaluativa/comisiones/${comision.id}`
  // Solo en espera puede haber gente esperando: una cancelada ya les avisó.
  const hayGenteEsperando = estado.estado === "en_espera" && (cantidadParticipantes ?? 0) > 0

  async function handleEliminar() {
    if (!sesionId || eliminando) return
    setEliminando(true)
    setError(null)
    const signal = senalDeEnvio()
    try {
      await eliminarSesion(sesionId, signal)
    } catch (err) {
      if (signal?.aborted) return
      setEliminando(false)
      if (err instanceof ApiError && err.status === 422) {
        setError("La sesión ya no se puede eliminar: ya se inició.")
        return
      }
      throw err
    }
    void navigate(rutaComision)
  }

  return (
    <div>
      <Breadcrumb
        items={[
          { label: "Mis materias", to: "/actividad-evaluativa/materias" },
          {
            label: nombreMateria ?? "…",
            to: `/actividad-evaluativa/materias/${comision.materiaId}/comisiones`,
          },
          { label: comision.horario, to: rutaComision },
          { label: "Eliminar sesión" },
        ]}
      />
      <h1 className="text-lg font-semibold">¿Eliminar esta sesión?</h1>
      <p className="mt-1 text-sm text-muted-foreground">
        La sesión nunca se inició. Si la eliminás, deja de figurar y no se puede recuperar desde la
        aplicación.
      </p>

      <Card className="mt-4 p-4 text-sm">
        <div className="flex justify-between">
          <span className="text-muted-foreground">Preguntas</span>
          <span className="font-medium">
            {estado.cantidadPreguntas}
            {nombreMateria ? ` · ${nombreMateria}` : ""}
          </span>
        </div>
        <div className="mt-2 flex justify-between">
          <span className="text-muted-foreground">Participantes en la sala</span>
          <span className="font-medium">{cantidadParticipantes ?? "…"}</span>
        </div>
      </Card>

      {hayGenteEsperando && (
        <div
          role="note"
          className="mt-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
        >
          Los estudiantes en la sala ven que la sesión se canceló y vuelven a sus actividades.
        </div>
      )}

      {error && (
        <p role="alert" className="mt-4 text-sm text-destructive">
          {error}
        </p>
      )}

      <div className="mt-4 flex gap-2">
        <Button variant="outline" onClick={() => void navigate(rutaComision)}>
          Volver
        </Button>
        <Button
          variant="destructive-solid"
          disabled={eliminando}
          onClick={() => void handleEliminar()}
        >
          {eliminando ? "Eliminando…" : "Eliminar sesión"}
        </Button>
      </div>
    </div>
  )
}
