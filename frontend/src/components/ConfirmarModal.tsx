import { useEffect, useId, useRef, type ReactNode } from "react"

import { Button } from "@/components/ui/button"

interface ConfirmarModalProps {
  titulo: string
  children: ReactNode
  etiquetaConfirmar: string
  /** `peligro` pinta la confirmación en rojo (una acción seria, aunque reversible). */
  variante?: "normal" | "peligro"
  ocupado?: boolean
  /** Sin acción que confirmar: el diálogo solo informa y se cierra con «Entendido». */
  soloAviso?: boolean
  /** Falta elegir o completar algo dentro del diálogo. */
  confirmarDeshabilitado?: boolean
  /** Botones de 44 px, para pantallas que se usan desde el celular. */
  botonesGrandes?: boolean
  onConfirmar: () => void
  onCancelar: () => void
}

/**
 * Diálogo modal de confirmación (`US-MF-04a`, `wireframes-identidad.md` §6.8): se cierra con `Esc`, deja
 * el foco en «Cancelar» al abrirse y lo devuelve al botón que lo abrió al cerrarse.
 */
export function ConfirmarModal({
  titulo,
  children,
  etiquetaConfirmar,
  variante = "normal",
  ocupado = false,
  soloAviso = false,
  confirmarDeshabilitado = false,
  botonesGrandes = false,
  onConfirmar,
  onCancelar,
}: ConfirmarModalProps) {
  const idTitulo = useId()
  const altoDeBoton = botonesGrandes ? "h-11 px-4" : undefined
  const cancelarRef = useRef<HTMLButtonElement | null>(null)

  useEffect(() => {
    const previo = document.activeElement as HTMLElement | null
    cancelarRef.current?.focus()
    return () => previo?.focus()
  }, [])

  useEffect(() => {
    function alTeclear(evento: KeyboardEvent) {
      if (evento.key === "Escape" && !ocupado) onCancelar()
    }
    document.addEventListener("keydown", alTeclear)
    return () => document.removeEventListener("keydown", alTeclear)
  }, [onCancelar, ocupado])

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby={idTitulo}
        className="w-full max-w-md rounded-xl bg-card p-5 shadow-lg"
      >
        <h2 id={idTitulo} className="text-base font-semibold">
          {titulo}
        </h2>
        <div className="mt-2 text-sm">{children}</div>
        <div className="mt-4 flex justify-end gap-2">
          <Button
            type="button"
            variant="outline"
            className={altoDeBoton}
            ref={cancelarRef}
            disabled={ocupado}
            onClick={onCancelar}
          >
            {soloAviso ? "Entendido" : "Cancelar"}
          </Button>
          {!soloAviso && (
            <Button
              type="button"
              variant={variante === "peligro" ? "destructive-solid" : "default"}
              className={altoDeBoton}
              disabled={ocupado || confirmarDeshabilitado}
              onClick={onConfirmar}
            >
              {etiquetaConfirmar}
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}
