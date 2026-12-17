import { ApiError } from "@/lib/api-client"
import {
  anotarse,
  cambiarDeComision,
  dejarLaMateria,
  type ComisionParaEstudiante,
} from "@/lib/identidad-estudiante-api"

/** Lo que el Estudiante puede hacer desde Mis materias; cada acción pide confirmación. */
export type Accion =
  | { tipo: "anotarse"; comision: ComisionParaEstudiante }
  | { tipo: "dejar"; comision: ComisionParaEstudiante }
  | { tipo: "cambiar"; origen: ComisionParaEstudiante; destino: ComisionParaEstudiante }

/** Ejecuta la acción confirmada y devuelve el aviso que se muestra al terminar. */
export async function ejecutar(accion: Accion): Promise<string> {
  switch (accion.tipo) {
    case "anotarse":
      await anotarse(accion.comision.id)
      return `Listo, ya estás cursando ${accion.comision.materia}.`
    case "dejar":
      await dejarLaMateria(accion.comision.id)
      return `Dejaste ${accion.comision.materia}.`
    case "cambiar":
      await cambiarDeComision(accion.destino.id)
      return "Listo, cambiaste de comisión."
  }
}

const SIN_CONEXION = {
  anotarse: "No pudimos anotarte. Revisá tu conexión e intentá de nuevo.",
  dejar: "No pudimos dar de baja la materia. Revisá tu conexión e intentá de nuevo.",
  cambiar: "No pudimos cambiarte de comisión. Revisá tu conexión e intentá de nuevo.",
}

/** El mensaje a mostrar cuando la acción falló. */
export function mensajeDeError(accion: Accion, error: unknown): string {
  if (!(error instanceof ApiError)) return SIN_CONEXION[accion.tipo]
  const actividades = actividadesSinTerminar(error.detail)
  if (actividades.length === 0) return error.message
  const [pronombre, antesDe] = [
    actividades.length === 1 ? "Terminala" : "Terminalas",
    accion.tipo === "cambiar" ? "antes de cambiar de comisión" : "antes de dejar la materia",
  ]
  return `Tenés sin terminar ${actividades.join(", ")}. ${pronombre} ${antesDe}.`
}

function actividadesSinTerminar(detalle: unknown): string[] {
  if (!detalle || typeof detalle !== "object") return []
  const { codigo, actividades } = detalle as { codigo?: unknown; actividades?: unknown }
  if (codigo !== "tiene_evaluacion_sin_terminar" || !Array.isArray(actividades)) return []
  return actividades.map((titulo) => String(titulo) || "una actividad")
}
