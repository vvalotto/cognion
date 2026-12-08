import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

/** Cliente de la importación de preguntas desde JSON (`US-MF-01`). */

export type VistaPrevia = Esquema<"VistaPreviaImportacionResponse">
export type PreguntaPrevisualizada = Esquema<"PreguntaPrevisualizadaResponse">
export type ResultadoImportacion = Esquema<"ImportacionResponse">

export type ContenidoDeArchivo = Esquema<"ImportacionRequest">["archivo"]

export async function previsualizarImportacion(
  bancoId: string,
  archivo: ContenidoDeArchivo,
  signal?: AbortSignal,
): Promise<VistaPrevia> {
  return apiFetch<VistaPrevia>("/preguntas/importacion/vista-previa", {
    method: "POST",
    body: { banco_id: bancoId, archivo } satisfies Esquema<"ImportacionRequest">,
    signal,
  })
}

export async function importarPreguntas(
  bancoId: string,
  archivo: ContenidoDeArchivo,
  signal?: AbortSignal,
): Promise<ResultadoImportacion> {
  return apiFetch<ResultadoImportacion>("/preguntas/importacion", {
    method: "POST",
    body: { banco_id: bancoId, archivo } satisfies Esquema<"ImportacionRequest">,
    signal,
  })
}

/** El contenido del archivo si es un objeto JSON; `null` si no se puede leer como tal. */
export function interpretarArchivo(texto: string): ContenidoDeArchivo | null {
  try {
    const contenido: unknown = JSON.parse(texto)
    if (contenido === null || typeof contenido !== "object" || Array.isArray(contenido)) return null
    return contenido as ContenidoDeArchivo
  } catch {
    return null
  }
}
