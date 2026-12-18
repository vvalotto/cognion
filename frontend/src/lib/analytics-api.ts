import { apiDescargar, apiFetch, type ArchivoDescargado } from "@/lib/api-client"
import type { Esquema } from "@/lib/api-contract"

export interface EvaluacionDesempenoResponse {
  evaluacionId: string
  actividadId: string
  finalizadaEn: string
  cantidadCorrectas: number
  cantidadIncorrectas: number
  /** Del propio detalle (`US-13.2.4`): sirve aunque la actividad ya no figure entre las visibles. */
  actividadTitulo: string
  actividadApertura: string | null
}

export interface ResumenDesempenoResponse {
  totalCorrectas: number
  totalIncorrectas: number
  porcentajeAcierto: number
  cantidadEvaluaciones: number
}

export interface SesionEnVivoDesempenoResponse {
  sesionId: string
  comisionHorario: string
  finalizadaEn: string
  cantidadPreguntas: number
  cantidadCorrectas: number
  cantidadIncorrectas: number
  puntajeFinal: number
  posicion: number
  totalParticipantes: number
}

export interface DesempenoEstudianteResponse {
  evaluaciones: EvaluacionDesempenoResponse[]
  resumen: ResumenDesempenoResponse
  sesionesEnVivo: SesionEnVivoDesempenoResponse[]
}

export interface TasaErrorTemaResponse {
  unidadTematica: string
  tema: string
  cantidadRespuestas: number
  cantidadIncorrectas: number
  tasaError: number
}

export interface DesempenoComisionFilaResponse {
  estudianteId: string
  nombre: string
  porcentajeAciertosAcumulado: number | null
  actividadesPendientes: number
}

export interface EvolucionTemporalPuntoResponse {
  actividadId: string
  tituloActividad: string
  finalizadaEn: string
  porcentajeAcierto: number
}

export interface EvolucionTemporalComisionPuntoResponse {
  actividadId: string
  tituloActividad: string
  porcentajeAciertosPromedio: number
}

export interface RankingPreguntaFalladaResponse {
  preguntaId: string
  enunciado: string
  unidadTematica: string
  tema: string
  cantidadPresentaciones: number
  cantidadFallos: number
  tasaError: number
}

export interface CompletitudFilaResponse {
  estudianteId: string
  nombre: string
  estado: string
}

export interface CompletitudResumenResponse {
  finalizadas: number
  enCurso: number
  suspendidas: number
  sinIniciar: number
}

export interface CompletitudPorActividadResponse {
  detalle: CompletitudFilaResponse[]
  resumen: CompletitudResumenResponse
}

type DesempenoEstudianteApiResponse = Esquema<"DesempenoEstudianteResponse">

type TasaErrorTemaApiResponse = Esquema<"TasaErrorTemaResponse">

type DesempenoComisionFilaApiResponse = Esquema<"DesempenoComisionFilaResponse">

type EvolucionTemporalPuntoApiResponse = Esquema<"EvolucionTemporalPuntoResponse">

type EvolucionTemporalComisionPuntoApiResponse = Esquema<"EvolucionTemporalComisionPuntoResponse">

type CompletitudPorActividadApiResponse = Esquema<"CompletitudPorActividadResponse">

type RankingPreguntaFalladaApiResponse = Esquema<"RankingPreguntaFalladaResponse">

function mapearDesempenoEstudiante(
  response: DesempenoEstudianteApiResponse,
): DesempenoEstudianteResponse {
  return {
    evaluaciones: response.evaluaciones.map((e) => ({
      evaluacionId: e.evaluacion_id,
      actividadId: e.actividad_id,
      finalizadaEn: e.finalizada_en,
      cantidadCorrectas: e.cantidad_correctas,
      cantidadIncorrectas: e.cantidad_incorrectas,
      actividadTitulo: e.actividad_titulo ?? "",
      actividadApertura: e.actividad_apertura ?? null,
    })),
    resumen: {
      totalCorrectas: response.resumen.total_correctas,
      totalIncorrectas: response.resumen.total_incorrectas,
      porcentajeAcierto: response.resumen.porcentaje_acierto,
      cantidadEvaluaciones: response.resumen.cantidad_evaluaciones,
    },
    sesionesEnVivo: response.sesiones_en_vivo.map((s) => ({
      sesionId: s.sesion_id,
      comisionHorario: s.comision_horario,
      finalizadaEn: s.finalizada_en,
      cantidadPreguntas: s.cantidad_preguntas,
      cantidadCorrectas: s.cantidad_correctas,
      cantidadIncorrectas: s.cantidad_incorrectas,
      puntajeFinal: s.puntaje_final,
      posicion: s.posicion,
      totalParticipantes: s.total_participantes,
    })),
  }
}

/** Cliente API de consulta de desempeño del Estudiante en BC Analytics (`US-4.1.2`). */
export async function obtenerMiDesempeno(
  materiaId: string,
  signal?: AbortSignal,
  comisionId?: string,
): Promise<DesempenoEstudianteResponse> {
  const consulta = comisionId ? `?comision_id=${encodeURIComponent(comisionId)}` : ""
  const response = await apiFetch<DesempenoEstudianteApiResponse>(
    `/analytics/materias/${materiaId}/mi-desempeno${consulta}`,
    { signal },
  )
  return mapearDesempenoEstudiante(response)
}

/** Cliente API de consulta del Docente al desempeño de un Estudiante elegido (`US-4.2.1`, RF-16). */
export async function obtenerDesempenoDeEstudiante(
  materiaId: string,
  estudianteId: string,
  signal?: AbortSignal,
): Promise<DesempenoEstudianteResponse> {
  const response = await apiFetch<DesempenoEstudianteApiResponse>(
    `/analytics/materias/${materiaId}/estudiantes/${estudianteId}/desempeno`,
    { signal },
  )
  return mapearDesempenoEstudiante(response)
}

function mapearTasaErrorTema(response: TasaErrorTemaApiResponse): TasaErrorTemaResponse {
  return {
    unidadTematica: response.unidad_tematica,
    tema: response.tema,
    cantidadRespuestas: response.cantidad_respuestas,
    cantidadIncorrectas: response.cantidad_incorrectas,
    tasaError: response.tasa_error,
  }
}

/** Cliente API de tasa de error por unidad/tema de una materia, agregada o por comisión (`US-4.2.4`, RF-17). */
export async function obtenerTasaErrorPorTema(
  materiaId: string,
  comisionId?: string,
  signal?: AbortSignal,
): Promise<TasaErrorTemaResponse[]> {
  const query = comisionId ? `?comision_id=${comisionId}` : ""
  const response = await apiFetch<TasaErrorTemaApiResponse[]>(
    `/analytics/materias/${materiaId}/tasa-error-por-tema${query}`,
    { signal },
  )
  return response.map(mapearTasaErrorTema)
}

function mapearDesempenoComisionFila(
  response: DesempenoComisionFilaApiResponse,
): DesempenoComisionFilaResponse {
  return {
    estudianteId: response.estudiante_id,
    nombre: response.nombre,
    porcentajeAciertosAcumulado: response.porcentaje_aciertos_acumulado,
    actividadesPendientes: response.actividades_pendientes,
  }
}

/** Cliente API de desempeño de todos los estudiantes de una comisión (`US-ADJ-44`, RF-20). */
export async function obtenerDesempenoPorComision(
  materiaId: string,
  comisionId: string,
  signal?: AbortSignal,
): Promise<DesempenoComisionFilaResponse[]> {
  const response = await apiFetch<DesempenoComisionFilaApiResponse[]>(
    `/analytics/materias/${materiaId}/comisiones/${comisionId}/desempeno`,
    { signal },
  )
  return response.map(mapearDesempenoComisionFila)
}

function mapearEvolucionTemporalPunto(
  response: EvolucionTemporalPuntoApiResponse,
): EvolucionTemporalPuntoResponse {
  return {
    actividadId: response.actividad_id,
    tituloActividad: response.titulo_actividad,
    finalizadaEn: response.finalizada_en,
    porcentajeAcierto: response.porcentaje_acierto,
  }
}

/** Cliente API de evolución temporal individual de un estudiante (`US-ADJ-45`, RF-21). */
export async function obtenerEvolucionTemporalEstudiante(
  materiaId: string,
  estudianteId: string,
  signal?: AbortSignal,
): Promise<EvolucionTemporalPuntoResponse[]> {
  const response = await apiFetch<EvolucionTemporalPuntoApiResponse[]>(
    `/analytics/materias/${materiaId}/estudiantes/${estudianteId}/evolucion-temporal`,
    { signal },
  )
  return response.map(mapearEvolucionTemporalPunto)
}

function mapearEvolucionTemporalComisionPunto(
  response: EvolucionTemporalComisionPuntoApiResponse,
): EvolucionTemporalComisionPuntoResponse {
  return {
    actividadId: response.actividad_id,
    tituloActividad: response.titulo_actividad,
    porcentajeAciertosPromedio: response.porcentaje_aciertos_promedio,
  }
}

/** Cliente API de evolución temporal promedio de una comisión (`US-ADJ-45`, RF-21). */
export async function obtenerEvolucionTemporalComision(
  materiaId: string,
  comisionId: string,
  signal?: AbortSignal,
): Promise<EvolucionTemporalComisionPuntoResponse[]> {
  const response = await apiFetch<EvolucionTemporalComisionPuntoApiResponse[]>(
    `/analytics/materias/${materiaId}/comisiones/${comisionId}/evolucion-temporal`,
    { signal },
  )
  return response.map(mapearEvolucionTemporalComisionPunto)
}

function mapearRankingPreguntaFallada(
  response: RankingPreguntaFalladaApiResponse,
): RankingPreguntaFalladaResponse {
  return {
    preguntaId: response.pregunta_id,
    enunciado: response.enunciado,
    unidadTematica: response.unidad_tematica,
    tema: response.tema,
    cantidadPresentaciones: response.cantidad_presentaciones,
    cantidadFallos: response.cantidad_fallos,
    tasaError: response.tasa_error,
  }
}

/** Cliente API de ranking de preguntas más falladas de una materia, agregado o por comisión (`US-ADJ-46`, RF-22). */
export async function obtenerRankingPreguntasFalladas(
  materiaId: string,
  comisionId?: string,
  signal?: AbortSignal,
): Promise<RankingPreguntaFalladaResponse[]> {
  const query = comisionId ? `?comision_id=${comisionId}` : ""
  const response = await apiFetch<RankingPreguntaFalladaApiResponse[]>(
    `/analytics/materias/${materiaId}/ranking-preguntas-falladas${query}`,
    { signal },
  )
  return response.map(mapearRankingPreguntaFallada)
}

function mapearCompletitudPorActividad(
  response: CompletitudPorActividadApiResponse,
): CompletitudPorActividadResponse {
  return {
    detalle: response.detalle.map((fila) => ({
      estudianteId: fila.estudiante_id,
      nombre: fila.nombre,
      estado: fila.estado,
    })),
    resumen: {
      finalizadas: response.resumen.finalizadas,
      enCurso: response.resumen.en_curso,
      suspendidas: response.resumen.suspendidas,
      sinIniciar: response.resumen.sin_iniciar,
    },
  }
}

/** Cliente API de completitud de una actividad puntual (`US-ADJ-51`, RF-23). */
export async function obtenerCompletitudPorActividad(
  actividadId: string,
  signal?: AbortSignal,
): Promise<CompletitudPorActividadResponse> {
  const response = await apiFetch<CompletitudPorActividadApiResponse>(
    `/analytics/actividades/${actividadId}/completitud`,
    { signal },
  )
  return mapearCompletitudPorActividad(response)
}

export interface FilaDeResultadoResponse {
  estudianteId: string
  nombre: string
  /** `null` = el componente no existe para la comisión (su peso pasó al otro). */
  evaluaciones: number | null
  enVivo: number | null
  final: number | null
}

export interface ResultadoDeCierreResponse {
  comisionId: string
  materiaNombre: string
  horario: string
  cerradaEn: string
  cerradaPorNombre: string
  politicaId: string
  pesoEvaluaciones: number
  noRealizadaCuentaCero: boolean
  calculadoEn: string
  actividades: { id: string; titulo: string }[]
  sesiones: { id: string; finalizadaEn: string }[]
  filas: FilaDeResultadoResponse[]
}

type ResultadoDeCierreApiResponse = Esquema<"ResultadoDeCierreResponse">

function mapearFila(f: Esquema<"FilaDeResultadoResponse">): FilaDeResultadoResponse {
  return {
    estudianteId: f.estudiante_id,
    nombre: f.nombre,
    evaluaciones: f.evaluaciones ?? null,
    enVivo: f.en_vivo ?? null,
    final: f.final ?? null,
  }
}

function mapearResultadoDeCierre(r: ResultadoDeCierreApiResponse): ResultadoDeCierreResponse {
  return {
    comisionId: r.comision_id,
    materiaNombre: r.materia_nombre,
    horario: r.horario,
    cerradaEn: r.cerrada_en,
    cerradaPorNombre: r.cerrada_por_nombre,
    politicaId: r.politica_id,
    pesoEvaluaciones: r.peso_evaluaciones,
    noRealizadaCuentaCero: r.no_realizada_cuenta_cero,
    calculadoEn: r.calculado_en,
    actividades: r.actividades.map((a) => ({ id: a.id, titulo: a.titulo })),
    sesiones: r.sesiones.map((s) => ({ id: s.id, finalizadaEn: s.finalizada_en })),
    filas: r.filas.map(mapearFila),
  }
}

/** Resultado final de una comisión cerrada; la primera vez lo calcula el servidor (`US-MF-04b`). */
export async function obtenerResultadoDeCierre(
  comisionId: string,
  signal?: AbortSignal,
): Promise<ResultadoDeCierreResponse> {
  const response = await apiFetch<ResultadoDeCierreApiResponse>(
    `/analytics/comisiones/${comisionId}/resultado-final`,
    { signal },
  )
  return mapearResultadoDeCierre(response)
}

/** Descarga el reporte PDF del resultado final de una comisión cerrada (`US-MF-04b`). */
export async function descargarReporteDeCierre(
  comisionId: string,
  signal?: AbortSignal,
): Promise<ArchivoDescargado> {
  return apiDescargar(`/analytics/comisiones/${comisionId}/resultado-final/reporte.pdf`, { signal })
}

/** Parámetros del cálculo del resultado final de una comisión (`US-MF-04c`). */
export interface ParametrosDeCalculo {
  /** Entre 0 y 1; las sesiones en vivo pesan el resto. */
  pesoEvaluaciones: number
  noRealizadaCuentaCero: boolean
}

type ParametrosApi = Esquema<"ParametrosDeCalculoResponse">

function mapearParametros(p: ParametrosApi): ParametrosDeCalculo {
  return {
    pesoEvaluaciones: p.peso_evaluaciones,
    noRealizadaCuentaCero: p.no_realizada_cuenta_cero,
  }
}

function cuerpoDeParametros(p: ParametrosDeCalculo): Esquema<"ParametrosDeCalculoRequest"> {
  return {
    peso_evaluaciones: p.pesoEvaluaciones,
    no_realizada_cuenta_cero: p.noRealizadaCuentaCero,
  }
}

export async function obtenerParametrosDeCalculo(
  comisionId: string,
  signal?: AbortSignal,
): Promise<ParametrosDeCalculo> {
  return mapearParametros(
    await apiFetch<ParametrosApi>(`/analytics/comisiones/${comisionId}/parametros-de-calculo`, {
      signal,
    }),
  )
}

export async function guardarParametrosDeCalculo(
  comisionId: string,
  parametros: ParametrosDeCalculo,
  signal?: AbortSignal,
): Promise<ParametrosDeCalculo> {
  return mapearParametros(
    await apiFetch<ParametrosApi>(`/analytics/comisiones/${comisionId}/parametros-de-calculo`, {
      method: "PUT",
      body: cuerpoDeParametros(parametros),
      signal,
    }),
  )
}

/** Lo que daría el cierre ahora con esos parámetros; no guarda nada. */
export async function preverResultadoDeCierre(
  comisionId: string,
  parametros: ParametrosDeCalculo,
  signal?: AbortSignal,
): Promise<FilaDeResultadoResponse[]> {
  const respuesta = await apiFetch<Esquema<"VistaPreviaResponse">>(
    `/analytics/comisiones/${comisionId}/resultado-final/vista-previa`,
    { method: "POST", body: cuerpoDeParametros(parametros), signal },
  )
  return respuesta.filas.map(mapearFila)
}
