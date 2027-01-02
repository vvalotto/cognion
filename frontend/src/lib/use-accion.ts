import { useCallback, useState } from "react"

import { ApiError } from "@/lib/api-client"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

/**
 * Una operación que dispara el usuario: evita el doble envío, se cancela al salir de la pantalla y deja el
 * rechazo del servidor, o la falta de conexión, en `error`.
 */
export function useAccion() {
  const senal = useSenalDeEnvio()
  const [ocupado, setOcupado] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const ejecutar = useCallback(
    async <T,>(
      operacion: (signal: AbortSignal | undefined) => Promise<T>,
      alTerminar: (resultado: T) => void,
    ) => {
      const signal = senal()
      setError(null)
      setOcupado(true)
      try {
        const resultado = await operacion(signal)
        if (!signal?.aborted) alTerminar(resultado)
      } catch (err) {
        if (signal?.aborted) return
        if (!(err instanceof ApiError)) {
          setError("No se pudo conectar con el servidor. Probá de nuevo.")
          return
        }
        setError(err.message)
      } finally {
        if (!signal?.aborted) setOcupado(false)
      }
    },
    [senal],
  )

  return { ejecutar, ocupado, error, limpiarError: useCallback(() => setError(null), []) }
}
