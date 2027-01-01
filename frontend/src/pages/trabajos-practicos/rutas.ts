const base = (trabajoId: string, comisionId: string) =>
  `/trabajos-practicos/${trabajoId}/comisiones/${comisionId}`

/** Dirección de «Rúbricas» de un trabajo, visto desde una comisión. */
export function rutaDeRubricas(trabajoId: string, comisionId: string) {
  return `${base(trabajoId, comisionId)}/rubricas`
}

/** Dirección de «Grupos» de una comisión. */
export function rutaDeGrupos(trabajoId: string, comisionId: string) {
  return `${base(trabajoId, comisionId)}/grupos`
}
