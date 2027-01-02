import { useId, useState } from "react"

import { ConfirmarModal } from "@/components/ConfirmarModal"

import { AvisoDeError } from "./piezas"

export interface Opcion {
  id: string
  titulo: string
  detalle?: string
}

/** Diálogo para elegir una opción de una lista: una comisión de destino o un trabajo para copiar. */
export function ElegirModal({
  titulo,
  explicacion,
  opciones,
  sinOpciones,
  etiquetaConfirmar,
  ocupado,
  error,
  onElegir,
  onCancelar,
}: {
  titulo: string
  explicacion: string
  /** `null` mientras se cargan. */
  opciones: Opcion[] | null
  sinOpciones: string
  etiquetaConfirmar: string
  ocupado: boolean
  error: string | null
  onElegir: (id: string) => void
  onCancelar: () => void
}) {
  const grupo = useId()
  const [elegida, setElegida] = useState<string | null>(null)
  const vacio = opciones?.length === 0

  return (
    <ConfirmarModal
      titulo={titulo}
      etiquetaConfirmar={etiquetaConfirmar}
      ocupado={ocupado}
      soloAviso={vacio}
      confirmarDeshabilitado={elegida === null}
      botonesGrandes
      onConfirmar={() => elegida && onElegir(elegida)}
      onCancelar={onCancelar}
    >
      {vacio ? (
        <p>{sinOpciones}</p>
      ) : (
        <fieldset>
          <legend>{explicacion}</legend>
          {opciones === null && !error && <p className="mt-2 text-muted-foreground">Cargando…</p>}
          <div className="mt-2 max-h-[45vh] overflow-y-auto">
            {opciones?.map((opcion) => (
              <label key={opcion.id} className="flex min-h-11 cursor-pointer items-center gap-3 py-1.5">
                <input
                  type="radio"
                  name={grupo}
                  className="size-5 flex-none accent-primary"
                  checked={elegida === opcion.id}
                  onChange={() => setElegida(opcion.id)}
                />
                <span>
                  <span className="text-[15px]">{opcion.titulo}</span>
                  {opcion.detalle && (
                    <span className="block text-[13px] text-muted-foreground">{opcion.detalle}</span>
                  )}
                </span>
              </label>
            ))}
          </div>
        </fieldset>
      )}
      <AvisoDeError mensaje={error} />
    </ConfirmarModal>
  )
}
