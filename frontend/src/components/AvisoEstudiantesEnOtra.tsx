import type { EstudianteEnOtraComision } from "@/lib/identidad-comisiones-api"

interface Props {
  /** El título del rechazo: depende de si se quiso reabrir o activar. */
  titulo: string
  estudiantes: EstudianteEnOtraComision[]
}

/** Quiénes impiden abrir la comisión y en qué horario cursan la materia (`US-13.3.3`). */
export function AvisoEstudiantesEnOtra({ titulo, estudiantes }: Props) {
  return (
    <div
      role="alert"
      className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
    >
      <p>
        <strong>{titulo}</strong> Estos estudiantes ya cursan la materia en otra comisión abierta:
      </p>
      <ul className="mt-1 list-disc pl-5">
        {estudiantes.map((estudiante, indice) => (
          <li key={indice}>
            {estudiante.nombre} — {estudiante.horario}
          </li>
        ))}
      </ul>
    </div>
  )
}
