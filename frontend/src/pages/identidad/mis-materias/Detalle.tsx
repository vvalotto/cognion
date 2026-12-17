import type { ComisionParaEstudiante } from "@/lib/identidad-estudiante-api"

function docentesDe(docentes: string[]): string | null {
  if (docentes.length === 0) return null
  const rotulo = docentes.length === 1 ? "Docente" : "Docentes"
  return `${rotulo}: ${docentes.join(", ")}`
}

/** Horario y docentes de una comisión, como se muestran en tarjetas y diálogos. */
export function Detalle({ comision }: { comision: ComisionParaEstudiante }) {
  return (
    <div className="text-sm">
      <p>{comision.horario}</p>
      <p className="text-muted-foreground">{docentesDe(comision.docentes)}</p>
    </div>
  )
}
