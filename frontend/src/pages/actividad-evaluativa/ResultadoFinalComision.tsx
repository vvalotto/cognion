import { useCallback, useState } from "react"

import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { ApiError } from "@/lib/api-client"
import {
  descargarReporteDeCierre,
  obtenerResultadoDeCierre,
  type ResultadoDeCierreResponse,
} from "@/lib/analytics-api"
import { guardarArchivo } from "@/lib/guardar-archivo"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

const NOMBRE_POR_DEFECTO = "reporte-comision.pdf"

/** Una decimal con coma; «—» cuando el componente no existe para la comisión. */
function formatearNota(valor: number | null): string {
  return valor === null ? "—" : valor.toFixed(1).replace(".", ",")
}

function textoDelCalculo(resultado: ResultadoDeCierreResponse): string {
  const peso = Math.round(resultado.pesoEvaluaciones * 100)
  return `Política «${resultado.politicaId}» · evaluaciones ${peso} % + sesiones en vivo ${100 - peso} % · calculado el ${new Date(resultado.calculadoEn).toLocaleString()}`
}

interface ResultadoFinalComisionProps {
  comisionId: string
}

/**
 * Tarjeta «Resultado final» del detalle de una comisión **cerrada** (`US-MF-04b`, wireframes §7): pide la
 * foto del cierre (la primera vez la calcula el servidor), la muestra en una tabla y deja descargar el
 * reporte PDF. Con la comisión abierta no se monta.
 */
export function ResultadoFinalComision({ comisionId }: ResultadoFinalComisionProps) {
  const { datos: resultado, error, recargar } = useConsulta(
    useCallback(
      (signal: AbortSignal) => obtenerResultadoDeCierre(comisionId, signal),
      [comisionId],
    ),
  )
  const [descargando, setDescargando] = useState(false)
  const [errorDeDescarga, setErrorDeDescarga] = useState(false)
  const senalDeEnvio = useSenalDeEnvio(comisionId)

  const sinEstudiantes = error instanceof ApiError && error.status === 422
  const fallo = error !== null && !sinEstudiantes
  const calculando = resultado === null && error === null

  async function handleDescargar() {
    if (descargando) return
    setDescargando(true)
    setErrorDeDescarga(false)
    const signal = senalDeEnvio()
    try {
      const archivo = await descargarReporteDeCierre(comisionId, signal)
      if (signal?.aborted) return
      guardarArchivo(archivo.contenido, archivo.nombre ?? NOMBRE_POR_DEFECTO)
    } catch {
      if (signal?.aborted) return
      setErrorDeDescarga(true)
    } finally {
      setDescargando(false)
    }
  }

  return (
    <Card className="mt-4 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold">Resultado final</h2>
          {resultado && (
            <p className="mt-1 text-xs text-muted-foreground">{textoDelCalculo(resultado)}</p>
          )}
        </div>
        <Button
          type="button"
          className="w-full sm:w-auto"
          disabled={resultado === null || descargando}
          onClick={() => void handleDescargar()}
        >
          {calculando ? "Calculando…" : descargando ? "Preparando PDF…" : "Descargar reporte PDF"}
        </Button>
      </div>

      {calculando && (
        <p role="status" className="mt-3 text-sm text-muted-foreground">
          La primera vez tarda unos segundos.
        </p>
      )}
      {sinEstudiantes && (
        <p role="status" className="mt-3 text-sm text-muted-foreground">
          La comisión no tiene estudiantes: no hay resultado para calcular.
        </p>
      )}
      {fallo && (
        <div
          role="alert"
          className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-destructive"
        >
          <strong>No se pudo calcular el resultado.</strong> Probá de nuevo en unos minutos.{" "}
          <Button type="button" variant="outline" size="sm" onClick={recargar}>
            Reintentar
          </Button>
        </div>
      )}
      {errorDeDescarga && (
        <p
          role="alert"
          className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-destructive"
        >
          No pudimos preparar el PDF. Probá de nuevo en unos minutos.
        </p>
      )}

      {resultado && (
        <>
          <p
            role="status"
            className="mt-3 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
          >
            Los resultados quedaron fijados al cierre. Si reabrís y volvés a cerrar la comisión, se
            calculan de nuevo.
          </p>
          {resultado.sesiones.length === 0 && (
            <p className="mt-3 text-sm text-muted-foreground">
              La comisión no tuvo sesiones en vivo; el resultado final es solo el de las evaluaciones.
            </p>
          )}
          <div className="mt-3 overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs uppercase text-muted-foreground">
                  <th className="py-2 pr-3">Estudiante</th>
                  <th className="px-3 py-2 text-right">Evaluaciones</th>
                  <th className="px-3 py-2 text-right">En vivo</th>
                  <th className="py-2 pl-3 text-right">Final</th>
                </tr>
              </thead>
              <tbody>
                {resultado.filas.map((fila) => (
                  <tr key={fila.estudianteId} className="border-t">
                    <td className="py-2 pr-3">{fila.nombre}</td>
                    <NotaCelda valor={fila.evaluaciones} />
                    <NotaCelda valor={fila.enVivo} />
                    <NotaCelda valor={fila.final} fuerte />
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-2 text-xs text-muted-foreground">
            «—» significa que el componente no existe y su peso pasó al otro; «0,0» que faltó o no
            hizo nada.
          </p>
        </>
      )}
    </Card>
  )
}

function NotaCelda({ valor, fuerte = false }: { valor: number | null; fuerte?: boolean }) {
  return (
    <td className={`px-3 py-2 text-right tabular-nums ${fuerte ? "font-bold" : ""}`}>
      {valor === null ? <span aria-label="sin dato">—</span> : formatearNota(valor)}
    </td>
  )
}
