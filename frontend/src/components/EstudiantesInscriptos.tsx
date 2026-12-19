import { useState } from "react"

import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { ApiError } from "@/lib/api-client"
import { darDeBajaEstudiante } from "@/lib/identidad-comisiones-api"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

interface Estudiante {
  id: string
  nombre: string
}

interface Props {
  comisionId: string
  /** `null` mientras se cargan. */
  estudiantes: Estudiante[] | null
  /** Solo en una comisión abierta: en una cerrada nadie la está cursando. */
  admiteBajas: boolean
  onCambio: () => void
}

function tieneEvaluacionSinTerminar(error: unknown): boolean {
  if (!(error instanceof ApiError) || typeof error.detail !== "object") return false
  return (error.detail as { codigo?: string } | null)?.codigo === "tiene_evaluacion_sin_terminar"
}

/** Tabla de inscriptos con la baja, para Docente y Administrador (`US-13.3.1`). */
export function EstudiantesInscriptos({ comisionId, estudiantes, admiteBajas, onCambio }: Props) {
  const [elegido, setElegido] = useState<Estudiante | null>(null)
  const [bloqueado, setBloqueado] = useState<Estudiante | null>(null)
  const [ocupado, setOcupado] = useState(false)
  const [aviso, setAviso] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const senalDeEnvio = useSenalDeEnvio(comisionId)

  async function handleBaja() {
    if (!elegido || ocupado) return
    setOcupado(true)
    const senal = senalDeEnvio()
    try {
      await darDeBajaEstudiante(comisionId, elegido.id, senal)
      setAviso(`Diste de baja a ${elegido.nombre}.`)
      onCambio()
    } catch (err) {
      if (senal?.aborted) return
      if (tieneEvaluacionSinTerminar(err)) {
        setBloqueado(elegido)
      } else if (err instanceof ApiError) {
        setError(err.message)
        onCambio()
      } else {
        throw err
      }
    } finally {
      setOcupado(false)
      setElegido(null)
    }
  }

  function pedirBaja(estudiante: Estudiante) {
    setAviso(null)
    setError(null)
    setElegido(estudiante)
  }

  return (
    <>
      {aviso && (
        <div role="status" className="mt-4 rounded-lg border border-border bg-muted px-3 py-2 text-sm">
          {aviso}
        </div>
      )}
      {error && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          {error}
        </div>
      )}
      <Card className="mt-4 overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-border bg-muted text-[11px] font-bold tracking-wide text-muted-foreground uppercase">
              <th colSpan={2} className="py-2 pr-4 pl-4">
                Estudiantes inscriptos{estudiantes?.length ? ` (${estudiantes.length})` : ""}
              </th>
            </tr>
          </thead>
          <tbody>
            {estudiantes === null ? (
              <tr>
                <td className="py-4 pl-4 text-muted-foreground">Cargando…</td>
              </tr>
            ) : estudiantes.length === 0 ? (
              <tr>
                <td className="py-6 pl-4 text-center text-muted-foreground">
                  Esta comisión todavía no tiene estudiantes inscriptos.
                </td>
              </tr>
            ) : (
              estudiantes.map((estudiante) => (
                <tr key={estudiante.id} className="border-b border-border last:border-0">
                  <td className="py-3 pl-4">{estudiante.nombre}</td>
                  <td className="py-2 pr-4 text-right">
                    {admiteBajas && (
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        className="border-destructive text-destructive hover:bg-destructive/10 hover:text-destructive"
                        aria-label={`Dar de baja a ${estudiante.nombre}`}
                        onClick={() => pedirBaja(estudiante)}
                      >
                        Dar de baja
                      </Button>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </Card>

      {elegido && (
        <ConfirmarModal
          titulo={`¿Dar de baja a ${elegido.nombre}?`}
          etiquetaConfirmar="Dar de baja"
          variante="peligro"
          ocupado={ocupado}
          onConfirmar={() => void handleBaja()}
          onCancelar={() => setElegido(null)}
        >
          <p>Deja de ver las actividades de esta comisión y de recibir sus avisos.</p>
          <p className="mt-2">
            <strong>Lo que ya rindió no se borra</strong>: sigue en sus cursadas anteriores y en los
            informes de la comisión.
          </p>
          <p className="mt-2">Puede volver a anotarse, porque la inscripción es libre.</p>
        </ConfirmarModal>
      )}
      {bloqueado && (
        <ConfirmarModal
          titulo={`No se puede dar de baja a ${bloqueado.nombre} todavía`}
          etiquetaConfirmar=""
          soloAviso
          onConfirmar={() => setBloqueado(null)}
          onCancelar={() => setBloqueado(null)}
        >
          <p>
            Tiene una evaluación en curso o suspendida. Vas a poder cuando la finalice o venza la
            actividad.
          </p>
        </ConfirmarModal>
      )}
    </>
  )
}
