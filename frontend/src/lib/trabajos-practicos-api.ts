import { apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"
import { listarMaterias } from "@/lib/banco-preguntas-api"
import { listarComisionesPorMateria } from "@/lib/identidad-comisiones-api"

/** Cliente de los trabajos prácticos (`US-14.1.1`). Todas las operaciones son del docente. */
export type TrabajoPractico = Esquema<"TrabajoPracticoResponse">
export type TrabajoPracticoResumen = Esquema<"TrabajoPracticoResumenResponse">
export type Entrega = Esquema<"EntregaResponse">
export type Pesos = Esquema<"PesosSchema">
export type ContenidoDeEntrega = Esquema<"EntregaRequest">

const RUTA = "/trabajos-practicos"

/** El trabajo de una comisión: lista vacía si no tiene. */
export function listarTrabajosDeComision(comisionId: string, signal?: AbortSignal) {
  return apiFetch<TrabajoPracticoResumen[]>(`${RUTA}?comision_id=${comisionId}`, { signal })
}

export function listarTrabajosDeMateria(materiaId: string, signal?: AbortSignal) {
  return apiFetch<TrabajoPracticoResumen[]>(`${RUTA}?materia_id=${materiaId}`, { signal })
}

export function obtenerTrabajo(trabajoId: string, signal?: AbortSignal) {
  return apiFetch<TrabajoPractico>(`${RUTA}/${trabajoId}`, { signal })
}

export function definirTrabajo(comisionId: string, nombre: string, signal?: AbortSignal) {
  return apiFetch<TrabajoPractico>(RUTA, {
    method: "POST",
    body: { comision_id: comisionId, nombre } satisfies Esquema<"DefinirTrabajoPracticoRequest">,
    signal,
  })
}

/** Cambia el nombre, los pesos o ambos. */
export function cambiarTrabajo(
  trabajoId: string,
  cambios: { nombre?: string; pesos?: Pesos },
  signal?: AbortSignal,
) {
  return apiFetch<TrabajoPractico>(`${RUTA}/${trabajoId}`, {
    method: "PATCH",
    body: cambios satisfies Partial<Esquema<"CambiarTrabajoPracticoRequest">>,
    signal,
  })
}

/** Agrega una entrega (`entregaId` en `null`) o cambia una existente, en todas las comisiones. */
export function guardarEntrega(
  trabajoId: string,
  entregaId: string | null,
  contenido: ContenidoDeEntrega,
  signal?: AbortSignal,
) {
  const entregas = `${RUTA}/${trabajoId}/entregas`
  return apiFetch<TrabajoPractico>(entregaId ? `${entregas}/${entregaId}` : entregas, {
    method: entregaId ? "PUT" : "POST",
    body: contenido,
    signal,
  })
}

/** Usa el mismo trabajo, con la misma rúbrica, en otra comisión de la materia. */
export function aplicarAComision(trabajoId: string, comisionId: string, signal?: AbortSignal) {
  return apiFetch<TrabajoPractico>(`${RUTA}/${trabajoId}/aplicaciones`, {
    method: "POST",
    body: { comision_id: comisionId } satisfies Esquema<"ComisionDestinoRequest">,
    signal,
  })
}

/** Crea un trabajo nuevo para la comisión; devuelve la copia. */
export function copiarTrabajo(trabajoId: string, comisionId: string, signal?: AbortSignal) {
  return apiFetch<TrabajoPractico>(`${RUTA}/${trabajoId}/copias`, {
    method: "POST",
    body: { comision_id: comisionId } satisfies Esquema<"ComisionDestinoRequest">,
    signal,
  })
}

/** La entrega deja de contar en esa comisión. No se deshace. */
export function anularEntrega(
  trabajoId: string,
  comisionId: string,
  entregaId: string,
  signal?: AbortSignal,
) {
  return apiFetch<TrabajoPractico>(
    `${RUTA}/${trabajoId}/aplicaciones/${comisionId}/anulaciones`,
    {
      method: "POST",
      body: { entrega_id: entregaId } satisfies Esquema<"AnularEntregaRequest">,
      signal,
    },
  )
}

export interface ComisionDelDocente {
  id: string
  horario: string
  cerrada: boolean
  materiaId: string
  materiaNombre: string
}

/** Las comisiones habilitadas del docente en todas sus materias (el servidor ya filtra las suyas). */
export async function listarComisionesDelDocente(
  signal?: AbortSignal,
): Promise<ComisionDelDocente[]> {
  const materias = await listarMaterias(signal)
  const porMateria = await Promise.all(
    materias.map(async (materia) =>
      (await listarComisionesPorMateria(materia.id, signal)).map((comision) => ({
        id: comision.id,
        horario: comision.horario,
        cerrada: comision.cerrada,
        materiaId: materia.id,
        materiaNombre: materia.nombre,
      })),
    ),
  )
  return porMateria.flat()
}

/** Las comisiones del docente en la materia que están abiertas y todavía no tienen trabajo práctico. */
export async function listarComisionesSinTrabajo(
  materiaId: string,
  signal?: AbortSignal,
): Promise<{ id: string; horario: string }[]> {
  const [comisiones, trabajos] = await Promise.all([
    listarComisionesPorMateria(materiaId, signal),
    listarTrabajosDeMateria(materiaId, signal),
  ])
  const conTrabajo = new Set(trabajos.flatMap((trabajo) => trabajo.comisiones_ids))
  return comisiones.filter((comision) => !comision.cerrada && !conTrabajo.has(comision.id))
}
