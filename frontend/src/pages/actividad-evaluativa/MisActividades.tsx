import { useEffect, useState } from "react"
import { useNavigate } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { listarMisMaterias, type MateriaEstudianteResponse } from "@/lib/identidad-estudiante-api"
import { ActividadesDeMateria } from "@/pages/actividad-evaluativa/ActividadesDeMateria"

/**
 * «Mis actividades» del Estudiante (`#actividades`, `US-13.2.4`): las de todas las materias que
 * cursa en una sola pantalla, cada una bajo su materia.
 */
export function MisActividades() {
  const navigate = useNavigate()
  const [materias, setMaterias] = useState<MateriaEstudianteResponse[] | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    listarMisMaterias(controller.signal)
      .then(setMaterias)
      .catch(() => {})
    return () => controller.abort()
  }, [])

  return (
    <div>
      <Breadcrumb items={[{ label: "Actividad evaluativa" }, { label: "Mis actividades" }]} />
      <h1 className="text-lg font-semibold">Mis actividades</h1>
      {materias === null ? (
        <p className="mt-2 text-sm text-muted-foreground">Cargando…</p>
      ) : materias.length === 0 ? (
        <div className="mt-4 rounded-xl border p-6 text-center">
          <p className="text-sm text-muted-foreground">
            Las actividades aparecen cuando te anotás en una comisión.
          </p>
          <Button className="mt-3" onClick={() => navigate("/mis-materias")}>
            Ir a Mis materias
          </Button>
        </div>
      ) : (
        <>
          <p className="mt-1 text-sm text-muted-foreground">
            Las de todas las materias que estás cursando.
          </p>
          {materias.map((materia) => (
            <section key={materia.id} className="mt-6" aria-label={materia.nombre}>
              <h2 className="text-base font-semibold">{materia.nombre}</h2>
              <ActividadesDeMateria materiaId={materia.id} />
            </section>
          ))}
        </>
      )}
    </div>
  )
}
