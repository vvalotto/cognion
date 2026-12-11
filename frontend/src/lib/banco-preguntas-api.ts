import { ApiError, apiFetch } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

export type Dificultad = Esquema<"Dificultad">
export type Importancia = Esquema<"Importancia">

export interface MateriaResponse {
  id: string
  nombre: string
  bancoId: string
}

export interface MateriaListItemResponse {
  id: string
  nombre: string
  bancoId: string
  cantidadPreguntasActivas: number
  activa: boolean
}

export interface Opcion {
  texto: string
  esCorrecta: boolean
}

export interface PreguntaOpcionMultipleResponse {
  id: string
  bancoId: string
  texto: string
  opciones: Opcion[]
  unidadTematica: string
  tema: string
  dificultad: Dificultad
  importancia: Importancia
  activa: boolean
}

export interface PreguntaVerdaderoFalsoResponse {
  id: string
  bancoId: string
  texto: string
  respuestaCorrecta: boolean
  unidadTematica: string
  tema: string
  dificultad: Dificultad
  importancia: Importancia
  activa: boolean
}

export type PreguntaResponse = PreguntaOpcionMultipleResponse | PreguntaVerdaderoFalsoResponse

export interface FiltrosBanco {
  unidad?: string
  tema?: string
  dificultad?: Dificultad
  importancia?: Importancia
}

/** Opt-in (US-ADJ-03): si se omiten, `filtrarBanco` devuelve el banco completo sin paginar. */
export interface PaginacionBanco {
  pagina: number
  tamanioPagina: number
}

export interface PreguntasPaginadas {
  preguntas: PreguntaResponse[]
  total: number
}

export interface CargarPreguntaOpcionMultipleBody {
  bancoId: string
  texto: string
  opciones: Opcion[]
  unidadTematica: string
  tema: string
  dificultad: Dificultad
  importancia: Importancia
}

export interface CargarPreguntaVerdaderoFalsoBody {
  bancoId: string
  texto: string
  respuestaCorrecta: boolean
  unidadTematica: string
  tema: string
  dificultad: Dificultad
  importancia: Importancia
}

export interface EditarPreguntaBody {
  texto: string
  unidadTematica: string
  tema: string
  dificultad: Dificultad
  importancia: Importancia
  opciones?: Opcion[]
  respuestaCorrecta?: boolean
}

type MateriaApiResponse = Esquema<"MateriaResponse">

type MateriaListItemApiResponse = Esquema<"MateriaListItemResponse">

type PreguntaOpcionMultipleApiResponse = Esquema<"PreguntaOpcionMultipleResponse">

type PreguntaVerdaderoFalsoApiResponse = Esquema<"PreguntaVerdaderoFalsoResponse">

type PreguntaApiResponse = PreguntaOpcionMultipleApiResponse | PreguntaVerdaderoFalsoApiResponse

type PreguntasPaginadasApiResponse = Esquema<"PreguntasPaginadasResponse">

function esOpcionMultipleApi(
  pregunta: PreguntaApiResponse,
): pregunta is PreguntaOpcionMultipleApiResponse {
  return "opciones" in pregunta
}

function mapearPregunta(pregunta: PreguntaApiResponse): PreguntaResponse {
  if (esOpcionMultipleApi(pregunta)) {
    return {
      id: pregunta.id,
      bancoId: pregunta.banco_id,
      texto: pregunta.texto,
      opciones: pregunta.opciones.map((o) => ({ texto: o.texto, esCorrecta: o.es_correcta })),
      unidadTematica: pregunta.unidad_tematica,
      tema: pregunta.tema,
      dificultad: pregunta.dificultad,
      importancia: pregunta.importancia,
      activa: pregunta.activa,
    }
  }
  return {
    id: pregunta.id,
    bancoId: pregunta.banco_id,
    texto: pregunta.texto,
    respuestaCorrecta: pregunta.respuesta_correcta,
    unidadTematica: pregunta.unidad_tematica,
    tema: pregunta.tema,
    dificultad: pregunta.dificultad,
    importancia: pregunta.importancia,
    activa: pregunta.activa,
  }
}

/** Cliente API del BC Banco de Preguntas — reutiliza `apiFetch` (JWT/401/403 de `US-1.1.6`). */

export async function crearMateria(
  nombre: string,
  signal?: AbortSignal,
): Promise<MateriaResponse> {
  const response = await apiFetch<MateriaApiResponse>("/materias", {
    method: "POST",
    body: { nombre } satisfies Esquema<"CrearMateriaRequest">,
    signal,
  })
  return { id: response.id, nombre: response.nombre, bancoId: response.banco_id }
}

export async function editarMateria(
  materiaId: string,
  nombre: string,
  signal?: AbortSignal,
): Promise<{ id: string; nombre: string }> {
  return apiFetch<Esquema<"MateriaBasicaResponse">>(`/materias/${materiaId}`, {
    method: "PATCH",
    body: { nombre } satisfies Esquema<"EditarMateriaRequest">,
    signal,
  })
}

/**
 * Elimina una materia, o la deshabilita si tiene preguntas cargadas o comisiones asociadas
 * (200 en ese caso; 204 sin cuerpo si se borró físicamente) — de cualquier forma, deja de
 * aparecer en el listado.
 */
export async function eliminarMateria(materiaId: string, signal?: AbortSignal): Promise<void> {
  await apiFetch<void>(`/materias/${materiaId}`, { method: "DELETE", signal })
}

/**
 * Lista las materias activas; con `incluirInactivas: true` también trae las deshabilitadas
 * — lo usa la pantalla de gestión de Materias, que permite reactivarlas.
 */
export async function listarMaterias(
  signal?: AbortSignal,
  incluirInactivas = false,
): Promise<MateriaListItemResponse[]> {
  const query = incluirInactivas ? "?incluir_inactivas=true" : ""
  const response = await apiFetch<MateriaListItemApiResponse[]>(`/materias${query}`, { signal })
  return response.map((materia) => ({
    id: materia.id,
    nombre: materia.nombre,
    bancoId: materia.banco_id,
    cantidadPreguntasActivas: materia.cantidad_preguntas_activas,
    activa: materia.activa,
  }))
}

/** Reactiva una materia deshabilitada. */
export async function activarMateria(
  materiaId: string,
  signal?: AbortSignal,
): Promise<Esquema<"MateriaBasicaResponse">> {
  return apiFetch<Esquema<"MateriaBasicaResponse">>(
    `/materias/${materiaId}/activar`,
    { method: "POST", signal },
  )
}

export async function filtrarBanco(
  bancoId: string,
  filtros: FiltrosBanco = {},
  paginacion?: PaginacionBanco,
  signal?: AbortSignal,
): Promise<PreguntasPaginadas> {
  const params = new URLSearchParams()
  if (filtros.unidad) params.set("unidad", filtros.unidad)
  if (filtros.tema) params.set("tema", filtros.tema)
  if (filtros.dificultad) params.set("dificultad", filtros.dificultad)
  if (filtros.importancia) params.set("importancia", filtros.importancia)
  if (paginacion) {
    params.set("pagina", String(paginacion.pagina))
    params.set("tamanio_pagina", String(paginacion.tamanioPagina))
  }

  const query = params.toString()
  const response = await apiFetch<PreguntasPaginadasApiResponse>(
    `/bancos/${bancoId}/preguntas${query ? `?${query}` : ""}`,
    { signal },
  )
  return { preguntas: response.preguntas.map(mapearPregunta), total: response.total }
}

export async function cargarPreguntaOpcionMultiple(
  body: CargarPreguntaOpcionMultipleBody,
  signal?: AbortSignal,
): Promise<PreguntaOpcionMultipleResponse> {
  const response = await apiFetch<PreguntaOpcionMultipleApiResponse>("/preguntas/opcion-multiple", {
    method: "POST",
    body: {
      banco_id: body.bancoId,
      texto: body.texto,
      opciones: body.opciones.map((o) => ({ texto: o.texto, es_correcta: o.esCorrecta })),
      unidad_tematica: body.unidadTematica,
      tema: body.tema,
      dificultad: body.dificultad,
      importancia: body.importancia,
    } satisfies Esquema<"CargarPreguntaOpcionMultipleRequest">,
    signal,
  })
  return mapearPregunta(response) as PreguntaOpcionMultipleResponse
}

export async function cargarPreguntaVerdaderoFalso(
  body: CargarPreguntaVerdaderoFalsoBody,
  signal?: AbortSignal,
): Promise<PreguntaVerdaderoFalsoResponse> {
  const response = await apiFetch<PreguntaVerdaderoFalsoApiResponse>("/preguntas/verdadero-falso", {
    method: "POST",
    body: {
      banco_id: body.bancoId,
      texto: body.texto,
      respuesta_correcta: body.respuestaCorrecta,
      unidad_tematica: body.unidadTematica,
      tema: body.tema,
      dificultad: body.dificultad,
      importancia: body.importancia,
    } satisfies Esquema<"CargarPreguntaVerdaderoFalsoRequest">,
    signal,
  })
  return mapearPregunta(response) as PreguntaVerdaderoFalsoResponse
}

/**
 * La pregunta está en uso (`US-RT-01`): una actividad que todavía puede iniciarse o una sesión en vivo
 * sin terminar la necesita. `message` es el texto que arma el servidor y se muestra tal cual.
 */
export class PreguntaEnUsoError extends Error {
  constructor(mensaje: string) {
    super(mensaje)
    this.name = "PreguntaEnUsoError"
  }
}

/** Otra edición o una baja se guardó antes (`409` que no es de uso): la versión vigente es otra. */
export class PreguntaYaModificadaError extends Error {
  constructor() {
    super("La pregunta ya fue modificada.")
    this.name = "PreguntaYaModificadaError"
  }
}

/** Convierte el `409` con `detail.codigo = "pregunta_en_uso"` en `PreguntaEnUsoError`; otro error sigue igual. */
function comoPreguntaEnUso(err: unknown): PreguntaEnUsoError | null {
  if (!(err instanceof ApiError) || err.status !== 409) return null
  const detalle = err.detail
  if (
    detalle &&
    typeof detalle === "object" &&
    (detalle as { codigo?: unknown }).codigo === "pregunta_en_uso"
  ) {
    return new PreguntaEnUsoError(String((detalle as { mensaje?: unknown }).mensaje ?? ""))
  }
  return null
}

/**
 * Edita la pregunta; el servidor crea una versión nueva y devuelve ésa (con otro id). Lanza
 * `PreguntaEnUsoError` si cambiar la unidad o el tema dejaría a una actividad sin preguntas y
 * `PreguntaYaModificadaError` si otra edición se adelantó.
 */
export async function editarPregunta(
  preguntaId: string,
  body: EditarPreguntaBody,
  signal?: AbortSignal,
): Promise<PreguntaResponse> {
  try {
    const response = await apiFetch<PreguntaApiResponse>(`/preguntas/${preguntaId}`, {
      method: "PUT",
      body: {
        texto: body.texto,
        unidad_tematica: body.unidadTematica,
        tema: body.tema,
        dificultad: body.dificultad,
        importancia: body.importancia,
        opciones: body.opciones?.map((o) => ({ texto: o.texto, es_correcta: o.esCorrecta })),
        respuesta_correcta: body.respuestaCorrecta,
      } satisfies Esquema<"EditarPreguntaRequest">,
      signal,
    })
    return mapearPregunta(response)
  } catch (err) {
    const enUso = comoPreguntaEnUso(err)
    if (enUso) throw enUso
    if (err instanceof ApiError && err.status === 409) throw new PreguntaYaModificadaError()
    throw err
  }
}

/** Da de baja la pregunta; lanza `PreguntaEnUsoError` si una actividad o una sesión la necesita (`US-RT-01`). */
export async function eliminarPregunta(preguntaId: string, signal?: AbortSignal): Promise<void> {
  try {
    await apiFetch<void>(`/preguntas/${preguntaId}`, { method: "DELETE", signal })
  } catch (err) {
    throw comoPreguntaEnUso(err) ?? err
  }
}

/** Valores únicos de unidad temática y tema ya usados en el banco — sugerencias de combobox (US-ADJ-02). */
export function derivarSugerencias(preguntas: PreguntaResponse[]): {
  unidades: string[]
  temas: string[]
} {
  return {
    unidades: [...new Set(preguntas.map((p) => p.unidadTematica))].sort(),
    temas: [...new Set(preguntas.map((p) => p.tema))].sort(),
  }
}
