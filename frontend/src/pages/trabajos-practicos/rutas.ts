const base = (trabajoId: string, comisionId: string) =>
  `/trabajos-practicos/${trabajoId}/comisiones/${comisionId}`

/** Las comisiones del docente en una materia, con el trabajo práctico de cada una. */
export const rutaDeMateria = (materiaId: string) => `/trabajos-practicos/materias/${materiaId}`

/** Inicio de la comisión: lo que hay para evaluar, en una entrega o en la que siga. */
export function rutaDeInicio(comisionId: string, entregaId?: string) {
  const comision = `/trabajos-practicos?comision=${comisionId}`
  return entregaId ? `${comision}&entrega=${entregaId}` : comision
}

/** La pestaña «Entrega final» del inicio, en el lugar del id de una entrega. */
export const ENTREGA_FINAL = "final"

/** El oral de cada estudiante, el material y la nota final de un grupo. */
export function rutaDeFinal(trabajoId: string, comisionId: string, grupoId: string) {
  return `${base(trabajoId, comisionId)}/grupos/${grupoId}/final`
}

/** La pantalla «Evaluar»: es la única sin menús (`AppLayout`). */
export const PATRON_DE_EVALUAR =
  "/trabajos-practicos/:trabajoId/comisiones/:comisionId/grupos/:grupoId/entregas/:entregaId/evaluacion"

export function rutaDeEvaluar(
  trabajoId: string,
  comisionId: string,
  grupoId: string,
  entregaId: string,
) {
  return `${base(trabajoId, comisionId)}/grupos/${grupoId}/entregas/${entregaId}/evaluacion`
}

/** La nota de un grupo en una entrega, para revisarla y cerrarla. */
export function rutaDeRevisar(
  trabajoId: string,
  comisionId: string,
  grupoId: string,
  entregaId: string,
) {
  return `${base(trabajoId, comisionId)}/grupos/${grupoId}/entregas/${entregaId}/revision`
}

/** Dirección de «Rúbricas» de un trabajo, visto desde una comisión. */
export function rutaDeRubricas(trabajoId: string, comisionId: string) {
  return `${base(trabajoId, comisionId)}/rubricas`
}

/** Dirección de «Grupos» de una comisión. */
export function rutaDeGrupos(trabajoId: string, comisionId: string) {
  return `${base(trabajoId, comisionId)}/grupos`
}

/** Dirección de «Resumen» de una comisión. */
export function rutaDeResumen(trabajoId: string, comisionId: string) {
  return `${base(trabajoId, comisionId)}/resumen`
}
