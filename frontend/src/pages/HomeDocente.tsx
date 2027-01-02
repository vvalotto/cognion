import { useNavigate } from "react-router"

import { obtenerNombre } from "@/lib/session"
import { Card } from "@/components/ui/card"

interface CardAcceso {
  icono: string
  titulo: string
  descripcion: string
  to: string
}

const CARDS: CardAcceso[] = [
  {
    icono: "📚",
    titulo: "Banco de Preguntas",
    descripcion: "Cargar, editar y filtrar preguntas por materia",
    to: "/materias",
  },
  {
    icono: "📝",
    titulo: "Actividades",
    descripcion: "Crear y administrar actividades de evaluación",
    to: "/actividad-evaluativa/materias",
  },
  {
    icono: "👥",
    titulo: "Trabajos prácticos",
    descripcion: "Armar grupos, evaluar con rúbricas y cerrar las notas",
    to: "/trabajos-practicos",
  },
  {
    icono: "📊",
    titulo: "Reportes",
    descripcion: "Desempeño por comisión, por alumno, por tema y ranking de preguntas falladas",
    to: "/analytics",
  },
]

/**
 * Home del Docente (`#home-docente`, `wireframes-portal-entrada.md` §2.1, `US-ADJ-28`).
 *
 * Saludo con el nombre de la cuenta ("Hola, {nombre}"; "Hola, Docente" si el token no lo trae).
 * El nombre sale del token (claim `nombre`), igual que el encabezado.
 */
export function HomeDocente() {
  const navigate = useNavigate()

  return (
    <div>
      <h1 className="text-lg font-semibold">Hola, {obtenerNombre() ?? "Docente"}</h1>
      <p className="mt-1 text-sm text-muted-foreground">Accesos directos a las áreas del Docente.</p>

      <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
        {CARDS.map((card) => (
          <Card
            key={card.to}
            role="button"
            tabIndex={0}
            className="cursor-pointer p-5 transition-colors hover:border-primary"
            onClick={() => navigate(card.to)}
            onKeyDown={(e) => {
              if (e.key === "Enter") navigate(card.to)
            }}
          >
            <p className="mb-2 text-xl">{card.icono}</p>
            <p className="font-semibold">{card.titulo}</p>
            <p className="mt-1 text-xs text-muted-foreground">{card.descripcion}</p>
          </Card>
        ))}
      </div>
    </div>
  )
}
