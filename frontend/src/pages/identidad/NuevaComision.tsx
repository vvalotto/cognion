import { useState, type FormEvent } from "react"
import { useNavigate, useSearchParams } from "react-router"

import { rutaMateria, useNombreMateria } from "@/pages/identidad/useNombreMateria"
import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select } from "@/components/ui/select"
import { listarMaterias } from "@/lib/banco-preguntas-api"
import { crearComision } from "@/lib/identidad-comisiones-api"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

/**
 * Pantalla de alta de Comisión (§3.2 `wireframes-portal-entrada.md`) — consume
 * `POST /comisiones` (`US-ADJ-24`). Materia preseleccionada si se llega con `?materiaId=`.
 */
export function NuevaComision() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const materiaPreseleccionada = searchParams.get("materiaId") ?? ""

  const { datos: materias } = useConsulta(listarMaterias)
  const [materiaElegida, setMateriaElegida] = useState("")
  // Sin elección todavía: la de `?materiaId=` y, si no vino, la primera de la lista.
  const materiaId = materiaElegida || materiaPreseleccionada || (materias?.[0]?.id ?? "")
  const nombreMateria = useNombreMateria(materiaId)
  const [horario, setHorario] = useState("")
  const senalDeEnvio = useSenalDeEnvio()

  function volverAlListado() {
    void navigate(rutaMateria(materiaId))
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const senal = senalDeEnvio()
    try {
      const comision = await crearComision(materiaId, horario, senal)
      void navigate(`/comisiones/${comision.id}`)
    } catch (err) {
      if (senal?.aborted) return
      throw err
    }
  }

  return (
    <div>
      <Breadcrumb
        items={[
          { label: "Materias", to: "/materias" },
          { label: nombreMateria ?? "…", to: rutaMateria(materiaId) },
          { label: "Nueva Comisión" },
        ]}
      />
      <h1 className="text-lg font-semibold">Crear comisión</h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Sin docente asignado todavía — esa acción se hace después, desde el detalle de la
        comisión.
      </p>

      <Card className="mt-4">
        <CardContent>
          <form className="flex flex-col gap-5" onSubmit={handleSubmit}>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="nueva-comision-materia">Materia</Label>
              <Select
                id="nueva-comision-materia"
                required
                value={materiaId}
                onChange={(e) => setMateriaElegida(e.target.value)}
              >
                {materias === null ? (
                  <option value="">Cargando…</option>
                ) : (
                  materias.map((materia) => (
                    <option key={materia.id} value={materia.id}>
                      {materia.nombre}
                    </option>
                  ))
                )}
              </Select>
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="nueva-comision-horario">Horario</Label>
              <Input
                id="nueva-comision-horario"
                type="text"
                required
                placeholder="Ej. Lunes y Miércoles 18–20hs"
                value={horario}
                onChange={(event) => setHorario(event.target.value)}
              />
            </div>
            <div className="flex gap-2">
              <Button type="submit" disabled={!materiaId}>
                Crear Comisión
              </Button>
              <Button type="button" variant="outline" onClick={volverAlListado}>
                Cancelar
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
