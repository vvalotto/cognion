import { Check, Star, X, type LucideIcon } from "lucide-react"

import type { Valor } from "@/lib/evaluaciones-api"

interface ComoSeMuestra {
  nombre: string
  icono: LucideIcon
  /** El botón elegido en «Evaluar». */
  marcado: string
  /** Una celda o una etiqueta, con letra oscura sobre fondo claro. */
  suave: string
}

/** Cómo se muestra cada valor de un criterio; los niveles de una nota se llaman igual. */
export const VALORES: Record<Valor, ComoSeMuestra> = {
  insuficiente: {
    nombre: "Insuficiente",
    icono: X,
    marcado: "border-[#b42318] bg-[#b42318]",
    suave: "bg-[#fbdcd9] text-[#8a1a10]",
  },
  alcanzado: {
    nombre: "Alcanzado",
    icono: Check,
    marcado: "border-[#1d75b5] bg-[#1d75b5]",
    suave: "bg-[#dcebf7] text-[#145683]",
  },
  superado: {
    nombre: "Superado",
    icono: Star,
    marcado: "border-[#2b7a4b] bg-[#2b7a4b]",
    suave: "bg-[#d6eddf] text-[#14532d]",
  },
}
export const ORDEN_DE_VALORES: Valor[] = ["insuficiente", "alcanzado", "superado"]

/** «7.75», como la manda el servidor, a «7,75». */
export const escribirNota = (valor: string) => valor.replace(".", ",")

/** El nombre de un valor guardado en el historial. */
export const nombreDeValor = (valor: string) =>
  ORDEN_DE_VALORES.includes(valor as Valor) ? VALORES[valor as Valor].nombre : valor
