/** Datos de una actividad necesarios para nombrarla en los reportes. */
export interface ActividadNombrable {
  id: string
  titulo: string
  fechaApertura: string
}

/** El título es opcional: sin él se nombra por su apertura, como en los listados de actividades. */
export function nombreDeActividad(actividad: ActividadNombrable | undefined): string {
  if (!actividad) return "Evaluación"
  if (actividad.titulo) return actividad.titulo
  const apertura = new Date(actividad.fechaApertura).toLocaleString(undefined, {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  })
  return `Actividad del ${apertura}`
}
