import { useEffect } from "react"
import { useBlocker } from "react-router"

import { getSession } from "@/lib/session"

/**
 * Frena la salida de la pantalla mientras haya algo sin guardar. Si se guarda mientras se pregunta, sigue solo.
 * No frena la ida a `/login` cuando se perdió la sesión: ahí ya no hay con qué guardar.
 */
export function useAvisoAlSalir(pendiente: boolean) {
  const freno = useBlocker(
    ({ currentLocation, nextLocation }) =>
      pendiente && getSession() !== null && currentLocation.pathname !== nextLocation.pathname,
  )

  useEffect(() => {
    if (freno.state === "blocked" && !pendiente) freno.proceed()
  }, [freno, pendiente])

  useEffect(() => {
    if (!pendiente) return
    const avisar = (evento: BeforeUnloadEvent) => evento.preventDefault()
    window.addEventListener("beforeunload", avisar)
    return () => window.removeEventListener("beforeunload", avisar)
  }, [pendiente])

  return {
    preguntando: freno.state === "blocked",
    salir: () => freno.proceed?.(),
    quedarse: () => freno.reset?.(),
  }
}
