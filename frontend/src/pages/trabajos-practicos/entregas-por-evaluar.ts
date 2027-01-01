import { Circle, Clock, Lock, LockOpen, Pencil, RotateCcw, type LucideIcon } from "lucide-react"

import { obtenerTablero, type GrupoDelTablero, type Tablero } from "@/lib/evaluaciones-api"
import type { GrupoDelTableroFinal } from "@/lib/final-api"
import type { Entrega, TrabajoPractico } from "@/lib/trabajos-practicos-api"

import { enLista, nombreDePila } from "./nombres"
import type { Tono } from "./piezas"

export interface EntregaElegida {
  entrega: Entrega
  /** `null` si la entrega está anulada en la comisión. */
  tablero: Tablero | null
}

/** Le toca a quien mira y todavía no confirmó su evaluación. */
export function porEvaluar({ me_toca, confirme, estado }: GrupoDelTablero) {
  return me_toca && !confirme && estado !== "cerrada"
}

/** Ya confirmaron todos y falta cerrarla, por primera vez o de nuevo. */
export function listaParaCerrar({ me_toca, estado, docentes }: GrupoDelTablero) {
  return (
    me_toca &&
    (estado === "lista_para_cerrar" ||
      (estado === "reabierta" && docentes.every(({ confirmo }) => confirmo)))
  )
}

/**
 * La entrega pedida o, si no se pidió ninguna, la primera con grupos sin evaluar. Si no queda nada por
 * evaluar, la última vigente.
 */
export async function elegirEntrega(
  { id: trabajoId, entregas, aplicaciones }: TrabajoPractico,
  comisionId: string,
  entregaPedida: string | null,
  signal: AbortSignal,
): Promise<EntregaElegida> {
  const anuladas = aplicaciones.find((a) => a.comision_id === comisionId)?.entregas_anuladas ?? []
  const abrir = async (entrega: Entrega): Promise<EntregaElegida> => ({
    entrega,
    tablero: anuladas.includes(entrega.id)
      ? null
      : await obtenerTablero(trabajoId, comisionId, entrega.id, signal),
  })
  const pedida = entregas.find(({ id }) => id === entregaPedida)
  if (pedida) return abrir(pedida)

  const vigentes = entregas.filter(({ id }) => !anuladas.includes(id))
  if (vigentes.length === 0) return abrir(entregas[0])
  const abiertas = await Promise.all(vigentes.map(abrir))
  return (
    abiertas.find(({ tablero }) => tablero?.grupos.some(porEvaluar)) ?? abiertas[abiertas.length - 1]
  )
}

export interface EstadoDescripto {
  texto: string
  tono: Tono
  icono: LucideIcon
}

/** Cómo se dice el estado de un grupo en la lista. */
export function describirEstado(grupo: GrupoDelTablero, criterios: number): EstadoDescripto {
  const { docentes } = grupo
  switch (grupo.estado) {
    case "sin_empezar":
      return { texto: "Sin empezar", tono: "gris", icono: Circle }
    case "a_medias":
      return {
        texto: `${grupo.criterios_marcados} de ${criterios} criterios`,
        tono: "ambar",
        icono: Pencil,
      }
    case "falta_otro_docente":
      return {
        texto: `Falta ${enLista(
          docentes
            .filter(({ confirmo }) => !confirmo)
            .map(({ nombre }) => ({ nombre: nombreDePila(nombre) })),
        )}`,
        tono: "azul",
        icono: Clock,
      }
    case "lista_para_cerrar":
      return { texto: "Lista para cerrar", tono: "azul", icono: LockOpen }
    case "cerrada":
      return { texto: "Cerrada", tono: "verde", icono: Lock }
    case "reabierta":
      return { texto: "Reabierta", tono: "ambar", icono: RotateCcw }
    case "sin_evaluar":
      return { texto: "Sin evaluar", tono: "gris", icono: Circle }
    case "con_confirmaciones":
      return {
        texto: `Confirmaron ${docentes.filter(({ confirmo }) => confirmo).length} de ${docentes.length}`,
        tono: "gris",
        icono: Clock,
      }
  }
}

/** Cómo se dice el estado de la nota final de un grupo. */
export function describirEstadoFinal({ estado, pendientes }: GrupoDelTableroFinal): EstadoDescripto {
  switch (estado) {
    case "con_pendientes":
      return {
        texto: `${pendientes} pendiente${pendientes > 1 ? "s" : ""}`,
        tono: "gris",
        icono: Clock,
      }
    case "lista_para_cerrar":
      return { texto: "Lista para cerrar", tono: "azul", icono: LockOpen }
    case "cerrada":
      return { texto: "Cerrada", tono: "verde", icono: Lock }
    case "reabierta":
      return { texto: "Reabierta", tono: "ambar", icono: RotateCcw }
  }
}
