import { useState, type ReactNode } from "react"

import { ConfirmarModal } from "@/components/ConfirmarModal"
import type { Persona } from "@/lib/grupos-api"

import { AvisoDeError } from "./piezas"

/** Diálogo para elegir una o más personas: estudiantes para un grupo o docentes para una entrega. */
export function ElegirVariosModal({
  titulo,
  explicacion,
  antes,
  personas,
  elegidasAlAbrir = [],
  falta = false,
  etiquetaConfirmar,
  ocupado,
  error,
  onElegir,
  onCancelar,
}: {
  titulo: string
  explicacion: string
  /** Algo más para completar, arriba de la lista. */
  antes?: ReactNode
  personas: Persona[]
  elegidasAlAbrir?: string[]
  /** Falta completar lo de `antes`. */
  falta?: boolean
  etiquetaConfirmar: string
  ocupado: boolean
  error: string | null
  onElegir: (ids: string[]) => void
  onCancelar: () => void
}) {
  const [elegidas, setElegidas] = useState(elegidasAlAbrir)

  return (
    <ConfirmarModal
      titulo={titulo}
      etiquetaConfirmar={etiquetaConfirmar}
      ocupado={ocupado}
      confirmarDeshabilitado={falta || elegidas.length === 0}
      botonesGrandes
      onConfirmar={() => onElegir(elegidas)}
      onCancelar={onCancelar}
    >
      {antes}
      <fieldset>
        <legend>{explicacion}</legend>
        <div className="mt-2 max-h-[45vh] overflow-y-auto">
          {personas.map(({ id, nombre }) => (
            <label key={id} className="flex min-h-11 cursor-pointer items-center gap-2.5 text-[15px]">
              <input
                type="checkbox"
                className="size-[22px] flex-none accent-primary"
                checked={elegidas.includes(id)}
                onChange={(e) =>
                  setElegidas((previas) =>
                    e.target.checked ? [...previas, id] : previas.filter((otra) => otra !== id),
                  )
                }
              />
              {nombre}
            </label>
          ))}
        </div>
      </fieldset>
      <AvisoDeError mensaje={error} />
    </ConfirmarModal>
  )
}
