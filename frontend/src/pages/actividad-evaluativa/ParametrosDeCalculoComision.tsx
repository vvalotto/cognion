import { useCallback, useState } from "react"

import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import {
  guardarParametrosDeCalculo,
  obtenerParametrosDeCalculo,
  preverResultadoDeCierre,
  type FilaDeResultadoResponse,
  type ParametrosDeCalculo,
} from "@/lib/analytics-api"
import { ApiError } from "@/lib/api-client"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

import { TablaDeResultado } from "./TablaDeResultado"

const CLASE_ERROR =
  "mt-3 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"

/** Porcentaje entero de 0 a 100, o `null` si lo escrito no lo es. */
function leerPorcentaje(texto: string): number | null {
  if (!/^\d{1,3}$/.test(texto.trim())) return null
  const valor = Number(texto)
  return valor <= 100 ? valor : null
}

/**
 * Tarjeta «Cálculo del resultado final» del detalle de una comisión **abierta** (`US-MF-04c`,
 * wireframes §8): peso de las evaluaciones y tratamiento de la no realizada, con vista previa.
 */
export function ParametrosDeCalculoComision({ comisionId }: { comisionId: string }) {
  const { datos, error, recargar, actualizar } = useConsulta(
    useCallback(
      (signal: AbortSignal) => obtenerParametrosDeCalculo(comisionId, signal),
      [comisionId],
    ),
  )

  return (
    <Card className="mt-4 p-4">
      <h2 className="text-sm font-semibold">Cálculo del resultado final</h2>
      <p className="mt-1 text-xs text-muted-foreground">
        Se aplica al cerrar la comisión. Mientras esté abierta podés cambiarlo las veces que
        quieras.
      </p>
      {error !== null && (
        <div role="alert" className={CLASE_ERROR}>
          No pudimos cargar los parámetros.{" "}
          <Button type="button" variant="outline" size="sm" onClick={recargar}>
            Reintentar
          </Button>
        </div>
      )}
      {datos && (
        <Formulario comisionId={comisionId} guardados={datos} alGuardar={actualizar} />
      )}
    </Card>
  )
}

interface FormularioProps {
  comisionId: string
  guardados: ParametrosDeCalculo
  alGuardar: (parametros: ParametrosDeCalculo) => void
}

interface VistaPrevia {
  parametros: ParametrosDeCalculo
  filas: FilaDeResultadoResponse[]
}

function Formulario({ comisionId, guardados, alGuardar }: FormularioProps) {
  const [texto, setTexto] = useState(() => String(Math.round(guardados.pesoEvaluaciones * 100)))
  const [cuentaCero, setCuentaCero] = useState(guardados.noRealizadaCuentaCero)
  const [vista, setVista] = useState<VistaPrevia | null>(null)
  const [ocupado, setOcupado] = useState<"guardando" | "calculando" | null>(null)
  const [guardado, setGuardado] = useState(false)
  const [fallo, setFallo] = useState<string | null>(null)
  const senalDeEnvio = useSenalDeEnvio(comisionId)

  const porcentaje = leerPorcentaje(texto)
  const parametros =
    porcentaje === null
      ? null
      : { pesoEvaluaciones: porcentaje / 100, noRealizadaCuentaCero: cuentaCero }
  const bloqueado = parametros === null || ocupado !== null

  /** Lo que se mostraba ya no corresponde a lo escrito. */
  function limpiar() {
    setVista(null)
    setGuardado(false)
    setFallo(null)
  }

  async function ejecutar(
    accion: "guardando" | "calculando",
    operacion: (valores: ParametrosDeCalculo, signal?: AbortSignal) => Promise<void>,
    mensajeDeFallo: string,
  ) {
    if (parametros === null || ocupado !== null) return
    limpiar()
    setOcupado(accion)
    const signal = senalDeEnvio()
    try {
      await operacion(parametros, signal)
    } catch (err) {
      if (signal?.aborted) return
      // El motivo del servidor (comisión cerrada, sin estudiantes) es más útil que el genérico.
      const conMotivo = err instanceof ApiError && (err.status === 409 || err.status === 422)
      setFallo(conMotivo ? err.message : mensajeDeFallo)
    } finally {
      setOcupado(null)
    }
  }

  function guardar() {
    return ejecutar(
      "guardando",
      async (valores, signal) => {
        const quedaron = await guardarParametrosDeCalculo(comisionId, valores, signal)
        if (signal?.aborted) return
        alGuardar(quedaron)
        setGuardado(true)
      },
      "No se pudieron guardar los parámetros. Probá de nuevo en unos minutos.",
    )
  }

  function prever() {
    return ejecutar(
      "calculando",
      async (valores, signal) => {
        const filas = await preverResultadoDeCierre(comisionId, valores, signal)
        if (signal?.aborted) return
        setVista({ parametros: valores, filas })
      },
      "No se pudo calcular la vista previa. Probá de nuevo en unos minutos.",
    )
  }

  return (
    <>
      <div className="mt-3">
        <label htmlFor="peso-evaluaciones" className="block text-sm font-medium">
          Peso de las evaluaciones (%)
        </label>
        <div className="mt-1 flex items-center gap-3">
          <input
            id="peso-evaluaciones"
            inputMode="numeric"
            className={`h-9 w-20 rounded-lg border bg-background px-2 text-sm ${
              porcentaje === null ? "border-destructive" : "border-border"
            }`}
            value={texto}
            aria-invalid={porcentaje === null}
            aria-describedby={porcentaje === null ? "peso-error" : undefined}
            onChange={(event) => {
              setTexto(event.target.value)
              limpiar()
            }}
          />
          <span className="text-xs text-muted-foreground">
            Sesiones en vivo: <strong>{porcentaje === null ? "—" : `${100 - porcentaje} %`}</strong>
          </span>
        </div>
        {porcentaje === null && (
          <p id="peso-error" className="mt-1 text-xs text-destructive">
            Ingresá un número entero entre 0 y 100.
          </p>
        )}
      </div>

      <fieldset className="mt-3 text-sm">
        <legend className="font-medium">Evaluación no realizada</legend>
        {[
          { valor: true, etiqueta: "Cuenta 0 en el promedio" },
          { valor: false, etiqueta: "No se promedia (solo las que hizo)" },
        ].map(({ valor, etiqueta }) => (
          <label key={etiqueta} className="mt-1 flex items-center gap-2">
            <input
              type="radio"
              name="no-realizada"
              checked={cuentaCero === valor}
              onChange={() => {
                setCuentaCero(valor)
                limpiar()
              }}
            />
            {etiqueta}
          </label>
        ))}
      </fieldset>

      <div className="mt-3 flex flex-wrap gap-2">
        <Button type="button" disabled={bloqueado} onClick={() => void guardar()}>
          {ocupado === "guardando" ? "Guardando…" : "Guardar"}
        </Button>
        <Button type="button" variant="outline" disabled={bloqueado} onClick={() => void prever()}>
          {ocupado === "calculando" ? "Calculando…" : "Ver vista previa"}
        </Button>
      </div>

      {guardado && (
        <p
          role="status"
          className="mt-3 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          Parámetros guardados. Se aplican cuando cierres la comisión.
        </p>
      )}
      {fallo && (
        <p role="alert" className={CLASE_ERROR}>
          {fallo}
        </p>
      )}
      {vista && <ResultadoProvisorio vista={vista} />}
    </>
  )
}

function ResultadoProvisorio({ vista }: { vista: VistaPrevia }) {
  const peso = Math.round(vista.parametros.pesoEvaluaciones * 100)
  return (
    <>
      <p
        role="status"
        className="mt-3 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-900"
      >
        <strong>Vista previa, no es el resultado final.</strong> Calculada con {peso} % evaluaciones
        y {100 - peso} % en vivo, con lo entregado hasta ahora. Solo cuentan las actividades
        terminadas, y las evaluaciones en curso todavía no.
      </p>
      <TablaDeResultado filas={vista.filas} />
    </>
  )
}
