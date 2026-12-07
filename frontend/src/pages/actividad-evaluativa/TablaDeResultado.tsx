import type { FilaDeResultadoResponse } from "@/lib/analytics-api"

/** Una decimal con coma. */
function formatearNota(valor: number): string {
  return valor.toFixed(1).replace(".", ",")
}

function NotaCelda({ valor, fuerte = false }: { valor: number | null; fuerte?: boolean }) {
  return (
    <td className={`px-3 py-2 text-right tabular-nums ${fuerte ? "font-bold" : ""}`}>
      {valor === null ? <span aria-label="sin dato">—</span> : formatearNota(valor)}
    </td>
  )
}

/** Tabla de notas por estudiante, compartida por el resultado final y su vista previa. */
export function TablaDeResultado({ filas }: { filas: FilaDeResultadoResponse[] }) {
  return (
    <>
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
            {filas.map((fila) => (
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
        «—» significa que no hay dato de ese componente y su peso pasó al otro; «0,0» que faltó o no
        sumó.
      </p>
    </>
  )
}
