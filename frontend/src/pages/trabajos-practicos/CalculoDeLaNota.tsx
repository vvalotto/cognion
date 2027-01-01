import { ClipboardCheck, Mic, Package } from "lucide-react"

import type { CalculoFinal } from "@/lib/final-api"

import { escribirNota } from "./valores"

const PARTES = [
  { clave: "entregas", icono: ClipboardCheck, color: "bg-[#9cc4e4] text-[#0d3a5c]" },
  { clave: "oral", icono: Mic, color: "bg-[#f0ddb3] text-[#5d3d08]" },
  { clave: "material", icono: Package, color: "bg-[#94cba9] text-[#123f24]" },
] as const

/** Cuánto aporta cada parte a la nota final: la barra va de 0 a 10. */
export function CalculoDeLaNota({ calculo }: { calculo: CalculoFinal }) {
  const { entregas, oral, material, total } = calculo
  return (
    <>
      <div
        aria-hidden="true"
        className="mt-2 mb-1.5 flex h-[30px] overflow-hidden rounded-[7px] bg-[#e9eef2]"
      >
        {PARTES.map(({ clave, icono: Icono, color }) => (
          <span
            key={clave}
            className={`flex items-center justify-center ${color}`}
            style={{ width: `${Number(calculo[clave]) * 10}%` }}
          >
            {Number(calculo[clave]) >= 0.9 && <Icono className="size-3.5" />}
          </span>
        ))}
      </div>
      <p className="text-[13px] text-muted-foreground">
        Entregas {escribirNota(entregas)} + oral {escribirNota(oral)} + material{" "}
        {escribirNota(material)} = {escribirNota(total)}
      </p>
    </>
  )
}
