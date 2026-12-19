import { useEffect, useState } from "react"
import { useNavigate, useSearchParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { CriterioSinResponder } from "@/components/CriterioSinResponder"
import { Button } from "@/components/ui/button"
import { obtenerMiDesempeno, type DesempenoEstudianteResponse } from "@/lib/analytics-api"
import {
  listarComisionesDelEstudiante,
  type ComisionesParaEstudiante,
} from "@/lib/identidad-estudiante-api"
import {
  armarFilas,
  armarFilasEnVivo,
  DesempenoResumenDetalle,
  type FilaDesempeno,
} from "@/pages/analytics/DesempenoResumenDetalle"

interface OpcionDeCursada {
  comisionId: string
  materiaId: string
  etiqueta: string
  anterior: boolean
}

const ROTULO_ANTERIOR = { cerrada: "cerrada", la_dejaste: "la dejaste", de_baja: "de baja" }

function opcionesDe(comisiones: ComisionesParaEstudiante): OpcionDeCursada[] {
  const cursando = comisiones.cursando.map((c) => ({
    comisionId: c.id,
    materiaId: c.materia_id,
    etiqueta: `${c.materia} · ${c.horario} (cursando)`,
    anterior: false,
  }))
  const anteriores = comisiones.anteriores.map((c) => ({
    comisionId: c.id,
    materiaId: c.materia_id,
    etiqueta: `${c.materia} · ${c.horario} (${ROTULO_ANTERIOR[c.motivo]})`,
    anterior: true,
  }))
  return [...cursando, ...anteriores]
}

/**
 * Pantalla "Mi desempeño" del Estudiante (`#desempeno`, `US-4.1.3`). Desde `US-13.2.4` se elige
 * la «materia y comisión» —las que cursa y las cursadas anteriores— y los resultados son de esa
 * comisión, sin mezclar. `?comision=` abre la pantalla con una elegida.
 */
export function MiDesempeno() {
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const [opciones, setOpciones] = useState<OpcionDeCursada[] | null>(null)
  const [comisionId, setComisionId] = useState<string | null>(null)
  const [desempeno, setDesempeno] = useState<DesempenoEstudianteResponse | null>(null)
  const [filas, setFilas] = useState<FilaDesempeno[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    listarComisionesDelEstudiante(controller.signal)
      .then((resultado) => {
        const todas = opcionesDe(resultado)
        setOpciones(todas)
        const pedida = params.get("comision")
        setComisionId(todas.find((o) => o.comisionId === pedida)?.comisionId ?? todas[0]?.comisionId ?? null)
      })
      .catch(() => {})
    return () => controller.abort()
    // Solo al abrir: elegir otra opción no vuelve a pedir la lista.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const elegida = opciones?.find((o) => o.comisionId === comisionId) ?? null

  useEffect(() => {
    if (!elegida) return undefined
    const controller = new AbortController()
    setError(null)
    setDesempeno(null)
    setFilas(null)
    obtenerMiDesempeno(elegida.materiaId, controller.signal, elegida.comisionId)
      .then((resultado) => {
        setDesempeno(resultado)
        setFilas(armarFilas(resultado, []))
      })
      .catch((err) => {
        if (err instanceof DOMException && err.name === "AbortError") return
        setError("No se pudo cargar tu desempeño. Intentá de nuevo más tarde.")
      })
    return () => controller.abort()
  }, [elegida])

  return (
    <div className="mx-auto max-w-2xl">
      <Breadcrumb items={[{ label: "Reportes" }, { label: "Mi desempeño" }]} />
      <h1 className="text-lg font-semibold">Mi desempeño</h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Historial de tus evaluaciones de período abierto. Cada comisión se ve por separado.
      </p>
      <CriterioSinResponder />

      {opciones !== null && opciones.length === 0 && (
        <div className="mt-4 rounded-xl border p-6 text-center">
          <p className="text-sm text-muted-foreground">Todavía no hay resultados para mostrar.</p>
          <Button className="mt-3" onClick={() => navigate("/mis-materias")}>
            Ir a Mis materias
          </Button>
        </div>
      )}

      {opciones !== null && opciones.length > 0 && (
        <div className="mt-4">
          <label htmlFor="comision" className="text-sm font-medium">
            Materia y comisión
          </label>
          <select
            id="comision"
            className="mt-1 block w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
            value={comisionId ?? ""}
            onChange={(e) => setComisionId(e.target.value)}
          >
            {opciones.map((opcion) => (
              <option key={opcion.comisionId} value={opcion.comisionId}>
                {opcion.etiqueta}
              </option>
            ))}
          </select>
        </div>
      )}

      {elegida?.anterior && (
        <div role="status" className="mt-4 rounded-lg border bg-muted px-3 py-2 text-sm">
          Estás viendo una cursada anterior. Es solo de consulta.
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          <p className="font-medium">{error}</p>
        </div>
      )}

      {!error && desempeno !== null && filas !== null && (
        <DesempenoResumenDetalle
          desempeno={desempeno}
          filas={filas}
          mensajeVacio="Todavía no finalizaste ninguna evaluación de esta comisión."
          filasEnVivo={armarFilasEnVivo(desempeno)}
          mensajeVacioEnVivo="Todavía no participaste en sesiones en vivo de esta comisión."
        />
      )}
    </div>
  )
}
