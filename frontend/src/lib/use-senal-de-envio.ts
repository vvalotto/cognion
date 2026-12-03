import { useCallback, useEffect, useRef } from "react"

/**
 * Señal de cancelación para las operaciones que dispara el usuario (alta, asignación…): se aborta al
 * desmontar la pantalla o cuando cambia `clave`. El controlador se crea en el efecto, uno por montaje
 * real, para que el doble montaje de StrictMode no deje abortado el envío siguiente (`US-ADJ-20`).
 */
export function useSenalDeEnvio(clave?: string): () => AbortSignal | undefined {
  const controlador = useRef<AbortController | null>(null)

  useEffect(() => {
    const actual = new AbortController()
    controlador.current = actual
    return () => actual.abort()
  }, [clave])

  return useCallback(() => controlador.current?.signal, [])
}
