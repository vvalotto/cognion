/** Dirección de «Rúbricas» de un trabajo, visto desde una comisión. */
export function rutaDeRubricas(trabajoId: string, comisionId: string) {
  return `/trabajos-practicos/${trabajoId}/comisiones/${comisionId}/rubricas`
}
