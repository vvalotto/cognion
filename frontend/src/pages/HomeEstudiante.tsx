import { useNavigate } from "react-router"

import { obtenerNombre } from "@/lib/session"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { listarComisionesDelEstudiante, listarMisMaterias } from "@/lib/identidad-estudiante-api"
import { useConsulta } from "@/lib/use-consulta"

interface CardAcceso {
  icono: string
  titulo: string
  descripcion: string
  to: string
}

const CARDS: CardAcceso[] = [
  {
    icono: "📚",
    titulo: "Mis materias",
    descripcion: "Ver qué curso y anotarme en una comisión",
    to: "/mis-materias",
  },
  {
    icono: "📝",
    titulo: "Mis Actividades",
    descripcion: "Ver y rendir las actividades disponibles",
    to: "/mis-actividades",
  },
  {
    icono: "👥",
    titulo: "Trabajos prácticos",
    descripcion: "Ver mi grupo y las notas de cada entrega",
    to: "/mis-trabajos-practicos",
  },
  {
    icono: "📊",
    titulo: "Mi Desempeño",
    descripcion: "Ver el resultado acumulado de mis evaluaciones",
    to: "/analytics/mi-desempeno",
  },
]

/**
 * Home del Estudiante (`#home-estudiante`, `wireframes-portal-entrada.md` §2.2, `US-ADJ-29`).
 *
 * Saludo con el nombre de la cuenta ("Hola, {nombre}"; "Hola, Estudiante" si el token no lo trae); el nombre sale del token, como en `HomeDocente.tsx`.
 *
 * Sin ninguna inscripción muestra el estado vacío en lugar de los accesos (`US-13.2.1`). Hasta
 * saberlo no muestra ninguno de los dos; si la consulta falla, muestra los accesos.
 */
export function HomeEstudiante() {
  const { datos: materias, cargando } = useConsulta(listarMisMaterias)
  const sinMaterias = materias?.length === 0

  // El título queda montado en los tres estados; cambia solo lo que va debajo.
  return (
    <div>
      <h1 className="text-lg font-semibold">Hola, {obtenerNombre() ?? "Estudiante"}</h1>
      {!cargando && (sinMaterias ? <SinMaterias /> : <Accesos />)}
    </div>
  )
}

function SinMaterias() {
  const navigate = useNavigate()

  return (
    <>
      <p className="mt-1 text-sm text-muted-foreground">Tu cuenta está lista.</p>

      <div className="mt-6 text-center">
        <p className="mb-2 text-4xl" aria-hidden="true">
          📚
        </p>
        <h2 className="font-semibold">Todavía no cursás ninguna materia</h2>
        <p className="mt-1 text-sm text-muted-foreground">
          Anotate en tus comisiones para ver las actividades y rendirlas.
        </p>
        <Button className="mt-4" onClick={() => void navigate("/mis-materias")}>
          Ir a Mis materias
        </Button>
      </div>
    </>
  )
}

function Accesos() {
  const navigate = useNavigate()
  const { datos } = useConsulta(listarComisionesDelEstudiante)
  // Cursando es en comisión abierta; quien solo tiene cursadas cerradas ve los accesos sin la cuenta.
  const cursando = new Set(datos?.cursando.map((comision) => comision.materia_id)).size

  return (
    <>
      <p className="mt-1 text-sm text-muted-foreground">
        {cursando > 0
          ? `Estás cursando ${cursando} ${cursando === 1 ? "materia" : "materias"}.`
          : "Accesos directos a tus áreas."}
      </p>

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
    </>
  )
}
