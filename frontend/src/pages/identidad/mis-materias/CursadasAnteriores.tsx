import { useNavigate } from "react-router"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import type { CursadaAnterior } from "@/lib/identidad-estudiante-api"

const ROTULOS = {
  cerrada: { etiqueta: "Cerrada", verbo: "Cerrada en", color: "estado-inactiva" as const },
  la_dejaste: { etiqueta: "La dejaste", verbo: "La dejaste en", color: "estado-en-espera" as const },
  de_baja: { etiqueta: "De baja", verbo: "De baja desde", color: "estado-en-espera" as const },
}

function cuando(cursada: CursadaAnterior): string | null {
  if (!cursada.fecha) return null
  const mes = new Intl.DateTimeFormat("es-AR", { month: "long", year: "numeric" }).format(
    new Date(cursada.fecha),
  )
  return `${ROTULOS[cursada.motivo].verbo} ${mes}`
}

/** Comisiones que el Estudiante dejó o que ya se cerraron; solo de consulta (`US-13.2.3`). */
export function CursadasAnteriores({ cursadas }: { cursadas: CursadaAnterior[] }) {
  const navigate = useNavigate()
  if (cursadas.length === 0) return null
  return (
    <>
      <h2 className="mt-6 text-sm font-semibold">Cursadas anteriores</h2>
      {cursadas.map((cursada) => (
        <Card key={cursada.id} className="mt-2 gap-1 p-4">
          <p className="flex items-center gap-2 font-semibold">
            {cursada.materia}
            <Badge variant={ROTULOS[cursada.motivo].color}>{ROTULOS[cursada.motivo].etiqueta}</Badge>
          </p>
          <div className="text-sm">
            <p>{[cursada.horario, cursada.docentes.join(", ")].filter(Boolean).join(" · ")}</p>
            <p className="text-muted-foreground">{cuando(cursada)}</p>
          </div>
          <p className="text-xs text-muted-foreground">Solo consulta: no se puede rendir.</p>
          <div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate(`/analytics/mi-desempeno?comision=${cursada.id}`)}
            >
              Ver mi desempeño
            </Button>
          </div>
        </Card>
      ))}
    </>
  )
}
