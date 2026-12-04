import { useCallback, useEffect, useRef, useState } from "react"

/**
 * Una consulta al servidor. Devuelve `null` cuando todavía no hay qué pedir (falta un parámetro).
 * Tiene que ser **estable**: una función del módulo o un `useCallback`, nunca una función escrita en la
 * llamada a `useConsulta` (cambiaría en cada render y la consulta no terminaría nunca).
 */
export type Consultar<T> = (signal: AbortSignal) => Promise<T> | null

export interface Consulta<T> {
  /** `null` mientras no llegó la primera respuesta de esta consulta. */
  datos: T | null
  /** El fallo del último pedido. Si fue una recarga, `datos` conserva lo anterior. */
  error: unknown
  /** `true` hasta la primera respuesta (o fallo); una recarga no lo vuelve a poner. */
  cargando: boolean
  /** Vuelve a pedir lo mismo sin borrar lo que ya se muestra. */
  recargar: () => void
  /** Reemplaza los datos con lo que devolvió una operación; descarta el pedido que esté en curso. */
  actualizar: (datos: T) => void
}

interface Resuelta<T> {
  de: Consultar<T> | null
  datos: T | null
  error: unknown
}

/**
 * Carga de datos de una pantalla (`FE-02`): pide al montar y cada vez que cambia `consultar`, cancela el
 * pedido anterior (`AbortSignal`) y al desmontar, y nunca muestra la respuesta de otra consulta. Las
 * dependencias son las del `useCallback`, así que las controla `react/exhaustive-deps`.
 */
export function useConsulta<T>(consultar: Consultar<T>): Consulta<T> {
  const [resuelta, setResuelta] = useState<Resuelta<T>>({ de: null, datos: null, error: null })
  const [recargas, setRecargas] = useState(0)
  const enCurso = useRef<AbortController | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    enCurso.current = controller

    consultar(controller.signal)?.then(
      (datos) => {
        if (!controller.signal.aborted) setResuelta({ de: consultar, datos, error: null })
      },
      (error: unknown) => {
        if (controller.signal.aborted) return
        setResuelta((previa) => ({
          de: consultar,
          datos: previa.de === consultar ? previa.datos : null,
          error,
        }))
      },
    )

    return () => controller.abort()
  }, [consultar, recargas])

  const recargar = useCallback(() => setRecargas((n) => n + 1), [])
  const actualizar = useCallback(
    (datos: T) => {
      enCurso.current?.abort()
      setResuelta({ de: consultar, datos, error: null })
    },
    [consultar],
  )

  const esDeEsta = resuelta.de === consultar
  return {
    datos: esDeEsta ? resuelta.datos : null,
    error: esDeEsta ? resuelta.error : null,
    cargando: !esDeEsta,
    recargar,
    actualizar,
  }
}
