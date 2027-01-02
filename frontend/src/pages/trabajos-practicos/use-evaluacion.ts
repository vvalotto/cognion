import { useCallback, useEffect, useState, useSyncExternalStore } from "react"

import { ApiError } from "@/lib/api-client"
import { ColaDeGuardado } from "@/lib/cola-de-guardado"
import {
  anotarObservacion,
  confirmarEvaluacion,
  marcarCriterio,
  obtenerEvaluacion,
  type Valor,
} from "@/lib/evaluaciones-api"
import { useAccion } from "@/lib/use-accion"
import { useConsulta } from "@/lib/use-consulta"

const OBSERVACION = "observacion"
/** Cuánto se espera sin escribir antes de guardar la observación. */
const PAUSA_MS = 800

interface Cambios {
  marcas: Record<string, Valor>
  observacion?: string
}
const SIN_CAMBIOS: Cambios = { marcas: {} }

/**
 * La evaluación de un docente: muestra enseguida lo que marca, lo guarda por la cola y, si el servidor lo
 * rechaza, dice por qué y vuelve a mostrar lo que está guardado.
 */
export function useEvaluacion(grupoId: string, entregaId: string) {
  const { datos, error: falloAlCargar, recargar } = useConsulta(
    useCallback((signal: AbortSignal) => obtenerEvaluacion(grupoId, entregaId, signal), [grupoId, entregaId]),
  )
  const [cambios, setCambios] = useState(SIN_CAMBIOS)
  const [rechazo, setRechazo] = useState<string | null>(null)
  const [cola] = useState(
    () =>
      new ColaDeGuardado((error: ApiError) => {
        setRechazo(error.message)
        setCambios(SIN_CAMBIOS)
        recargar()
      }),
  )
  useEffect(() => cola.encender(), [cola])
  const { estado, pendientes } = useSyncExternalStore(cola.suscribir, cola.leer)
  const { ejecutar, ocupado, error: errorAlConfirmar } = useAccion()

  function marcar(criterioId: string, valor: Valor) {
    setRechazo(null)
    setCambios((previos) => ({ ...previos, marcas: { ...previos.marcas, [criterioId]: valor } }))
    cola.encolar(criterioId, (signal) => marcarCriterio(grupoId, entregaId, criterioId, valor, signal))
  }

  function anotar(texto: string) {
    setRechazo(null)
    setCambios((previos) => ({ ...previos, observacion: texto }))
    cola.encolar(OBSERVACION, (signal) => anotarObservacion(grupoId, entregaId, texto, signal), PAUSA_MS)
  }

  /** Espera a que se guarde todo y confirma; si ya estaba confirmada, solo espera. */
  async function terminar(alTerminar: () => void, alNoPoder: () => void) {
    await ejecutar(
      async (signal) => {
        const resultado = await cola.vaciar()
        if (resultado === "guardado" && !datos?.confirmada) {
          await confirmarEvaluacion(grupoId, entregaId, signal).catch((error: unknown) => {
            recargar()
            throw error
          })
        }
        return resultado
      },
      (resultado) => {
        if (resultado === "guardado") alTerminar()
        if (resultado === "sin-conexion") alNoPoder()
      },
    )
  }

  return {
    evaluacion: datos && {
      ...datos,
      criterios: datos.criterios.map((criterio) => ({
        ...criterio,
        valor: cambios.marcas[criterio.id] ?? criterio.valor,
      })),
      observacion: cambios.observacion ?? datos.observacion,
    },
    falloAlCargar:
      falloAlCargar === null
        ? null
        : falloAlCargar instanceof ApiError
          ? falloAlCargar.message
          : "No se pudo cargar la evaluación.",
    estado,
    pendientes,
    rechazo: rechazo ?? errorAlConfirmar,
    ocupado,
    marcar,
    anotar,
    apurar: cola.apurar,
    terminar,
  }
}
