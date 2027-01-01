import type { Valor } from "@/lib/evaluaciones-api"
import type { Nota } from "@/lib/revision-api"
import { cn } from "@/lib/utils"

import { escribirNota, VALORES } from "./valores"

/** El nivel de una nota, con su color, su ícono y su nombre. */
export function Nivel({ nivel }: { nivel: Valor }) {
  const { nombre, suave, icono: Icono } = VALORES[nivel]
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[13px] font-semibold",
        suave,
      )}
    >
      <Icono aria-hidden="true" className="size-4" />
      {nombre}
    </span>
  )
}

const TRAMOS = [
  { nombre: "Insuf.", ancho: "25%", color: "border-[#e9a29b]" },
  { nombre: "Alcanzado", ancho: "50%", color: "border-[#9cc4e4]" },
  { nombre: "Superado", ancho: "25%", color: "border-[#94cba9]" },
]
const CORTES = [
  { valor: "4", en: "2%" },
  { valor: "5,5", en: "25%" },
  { valor: "8,5", en: "75%" },
  { valor: "10", en: "98%" },
]

/** La nota sobre la escala de 4 a 10, con los cortes de cada nivel. */
export function Escala({ nota: { valor } }: { nota: Nota }) {
  const lugar = Math.max(4, Math.min(96, ((Number(valor) - 4) / 6) * 100))
  return (
    <div className="mx-1 mt-9 text-xs">
      <div className="relative flex text-center">
        <span
          className="absolute -top-[30px] -translate-x-1/2 text-[15px] font-bold after:mx-auto after:mt-px after:block after:size-0 after:border-7 after:border-b-0 after:border-transparent after:border-t-current after:content-['']"
          style={{ left: `${lugar}%` }}
        >
          {escribirNota(valor)}
        </span>
        {TRAMOS.map(({ nombre, ancho, color }) => (
          <span
            key={nombre}
            aria-hidden="true"
            className={cn("border-t-10 pt-1.5", color)}
            style={{ width: ancho }}
          >
            {nombre}
          </span>
        ))}
      </div>
      <div aria-hidden="true" className="relative h-4 text-[11px] text-muted-foreground">
        {CORTES.map(({ valor: corte, en }) => (
          <span key={corte} className="absolute -translate-x-1/2" style={{ left: en }}>
            {corte}
          </span>
        ))}
      </div>
    </div>
  )
}
