import type { Valor } from "@/lib/evaluaciones-api"
import { cn } from "@/lib/utils"

import { ORDEN_DE_VALORES, VALORES } from "./valores"

/** Insuficiente, Alcanzado o Superado, en tres botones que se tocan con el pulgar. */
export function BotonesDeValor({
  etiqueta,
  elegido,
  sinGuardar = false,
  deshabilitado = false,
  onElegir,
}: {
  etiqueta: string
  elegido: Valor | null
  sinGuardar?: boolean
  deshabilitado?: boolean
  onElegir: (valor: Valor) => void
}) {
  return (
    <div role="group" aria-label={etiqueta} className="grid grid-cols-3 gap-[7px]">
      {ORDEN_DE_VALORES.map((valor) => {
        const { nombre, icono: Icono, marcado } = VALORES[valor]
        const esEste = elegido === valor
        return (
          <button
            key={valor}
            type="button"
            aria-pressed={esEste}
            disabled={deshabilitado}
            onClick={() => onElegir(valor)}
            className={cn(
              "flex min-h-[60px] touch-manipulation flex-col items-center justify-center gap-[3px] rounded-lg border-[1.5px] px-0.5 py-1 text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
              esEste ? cn("font-bold text-white", marcado) : "border-[#c6ced5] bg-card font-medium",
              esEste &&
                sinGuardar &&
                "opacity-60 outline-2 outline-offset-1 outline-[#7a5210] outline-dashed",
            )}
          >
            <Icono aria-hidden="true" className="size-5" />
            {nombre}
          </button>
        )
      })}
    </div>
  )
}
