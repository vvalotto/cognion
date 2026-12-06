import { useState } from "react"

import { Button } from "@/components/ui/button"
import { descargarConstancia } from "@/lib/actividad-evaluativa-api"
import { guardarArchivo } from "@/lib/guardar-archivo"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

type Estado =
  | { tipo: "libre" }
  | { tipo: "preparando" }
  | { tipo: "descargado"; nombre: string }
  | { tipo: "error" }

const NOMBRE_POR_DEFECTO = "evaluacion.pdf"

interface BotonDescargarConstanciaProps {
  evaluacionId: string
}

/**
 * Botón «Descargar PDF» de la revisión del estudiante (`US-MF-03`, `#est-revision`): pide la constancia al
 * servidor, la guarda con el nombre que este indica y avisa el resultado. Cualquier falla se muestra con
 * el mismo mensaje y deja reintentar.
 */
export function BotonDescargarConstancia({ evaluacionId }: BotonDescargarConstanciaProps) {
  const [estado, setEstado] = useState<Estado>({ tipo: "libre" })
  const senalDeEnvio = useSenalDeEnvio(evaluacionId)

  async function handleDescargar() {
    if (estado.tipo === "preparando") return
    setEstado({ tipo: "preparando" })
    const signal = senalDeEnvio()
    try {
      const archivo = await descargarConstancia(evaluacionId, signal)
      if (signal?.aborted) return
      const nombre = archivo.nombre ?? NOMBRE_POR_DEFECTO
      guardarArchivo(archivo.contenido, nombre)
      setEstado({ tipo: "descargado", nombre })
    } catch {
      if (signal?.aborted) return
      setEstado({ tipo: "error" })
    }
  }

  const preparando = estado.tipo === "preparando"

  return (
    <div className="flex flex-col gap-2 sm:items-end">
      <Button
        variant="outline"
        className="w-full sm:w-auto"
        disabled={preparando}
        onClick={() => void handleDescargar()}
      >
        {preparando ? "Preparando PDF…" : "Descargar PDF"}
      </Button>
      {estado.tipo === "descargado" && (
        <p
          role="status"
          className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          Se descargó <strong>{estado.nombre}</strong>. Si no lo ves, revisá la carpeta de descargas.
        </p>
      )}
      {estado.tipo === "error" && (
        <p
          role="alert"
          className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-destructive"
        >
          No pudimos preparar el PDF. Probá de nuevo en unos minutos.
        </p>
      )}
    </div>
  )
}
