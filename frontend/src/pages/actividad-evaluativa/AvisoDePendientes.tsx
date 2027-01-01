import { useCallback } from "react"

import { listarPendientes } from "@/lib/resumen-api"
import { useConsulta } from "@/lib/use-consulta"

/**
 * Lo que queda sin cerrar del trabajo práctico, dentro del diálogo de cierre de la comisión (`US-14.3.2`). Solo
 * informa: si no hay trabajo práctico no muestra nada, y si no se puede comprobar lo dice y se cierra igual.
 */
export function AvisoDePendientes({ comisionId }: { comisionId: string }) {
  const { datos: pendientes, error } = useConsulta(
    useCallback((signal: AbortSignal) => listarPendientes(comisionId, signal), [comisionId]),
  )
  if (error !== null)
    return (
      <Recuadro>
        No se pudo comprobar si queda algo sin cerrar en el trabajo práctico. Podés cerrarla igual.
      </Recuadro>
    )
  if (pendientes === null)
    return (
      <p className="mb-2 text-xs text-muted-foreground">Revisando si queda algo sin cerrar…</p>
    )
  if (pendientes.length === 0) return null
  return (
    <Recuadro>
      <strong>En el trabajo práctico queda sin terminar:</strong>
      <ul className="my-1 list-disc pl-5">
        {pendientes.map(({ nombre, grupos }) => (
          <li key={nombre}>
            {nombre}: {grupos} {grupos === 1 ? "grupo" : "grupos"} sin cerrar
          </li>
        ))}
      </ul>
      Podés cerrarla igual. Después queda solo para consultar.
    </Recuadro>
  )
}

function Recuadro({ children }: { children: React.ReactNode }) {
  return (
    <div
      role="status"
      className="mb-3 rounded-lg border border-[#f0ddb3] bg-[#fdf5e8] px-3 py-2 text-[#2b2b2b]"
    >
      {children}
    </div>
  )
}
