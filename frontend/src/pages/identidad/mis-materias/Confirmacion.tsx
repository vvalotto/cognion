import { useEffect, useRef, type ReactNode } from "react"

import { Button } from "@/components/ui/button"
import type { ComisionParaEstudiante } from "@/lib/identidad-estudiante-api"

import type { Accion } from "./acciones"
import { Detalle } from "./Detalle"

/** Diálogo de confirmación de cada acción (`wireframes-identidad-mis-materias.md` §6). */
export function Confirmacion({
  accion,
  enviando,
  onConfirmar,
  onCancelar,
}: {
  accion: Accion
  enviando: boolean
  onConfirmar: () => void
  onCancelar: () => void
}) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    ref.current?.focus()
  }, [])
  const { titulo, cuerpo, boton } = textos(accion)

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div
        ref={ref}
        role="dialog"
        aria-modal="true"
        aria-labelledby="confirmacion-titulo"
        tabIndex={-1}
        className="w-full max-w-sm rounded-xl bg-card p-5 shadow-lg outline-none"
        onKeyDown={(e) => {
          if (e.key === "Escape" && !enviando) onCancelar()
        }}
      >
        <h2 id="confirmacion-titulo" className="font-semibold">
          {titulo}
        </h2>
        {cuerpo}
        <div className="mt-4 flex justify-end gap-2">
          <Button variant="outline" disabled={enviando} onClick={onCancelar}>
            Cancelar
          </Button>
          <Button
            variant={accion.tipo === "dejar" ? "destructive-solid" : "default"}
            disabled={enviando}
            onClick={onConfirmar}
          >
            {boton}
          </Button>
        </div>
      </div>
    </div>
  )
}

function textos(accion: Accion): { titulo: string; cuerpo: ReactNode; boton: string } {
  switch (accion.tipo) {
    case "anotarse":
      return {
        titulo: `Anotarme en ${accion.comision.materia}`,
        boton: "Anotarme",
        cuerpo: (
          <>
            <div className="mt-2">
              <Detalle comision={accion.comision} />
            </div>
            <p className="mt-3 text-sm text-muted-foreground">
              Vas a ver las actividades de esta comisión, y su docente va a ver tu nombre y tus
              resultados en ella.
            </p>
          </>
        ),
      }
    case "dejar":
      return {
        titulo: `Dejar ${accion.comision.materia}`,
        boton: "Dejar la materia",
        cuerpo: (
          <>
            <div className="mt-2">
              <Detalle comision={accion.comision} />
            </div>
            <p className="mt-3 text-sm text-muted-foreground">
              Dejás de ver sus actividades y de recibir sus avisos.{" "}
              <strong>Lo que ya rendiste no se borra</strong>: lo vas a encontrar en Cursadas
              anteriores.
            </p>
          </>
        ),
      }
    case "cambiar":
      return {
        titulo: `Cambiar de comisión en ${accion.destino.materia}`,
        boton: "Cambiarme",
        cuerpo: (
          <>
            <Extremo rotulo="Dejás:" comision={accion.origen} />
            <Extremo rotulo="Pasás a:" comision={accion.destino} />
            <p className="mt-3 text-sm text-muted-foreground">
              Se hace en un solo paso. Lo que ya rendiste en la comisión anterior no se borra y
              queda en Cursadas anteriores.
            </p>
          </>
        ),
      }
  }
}

function Extremo({ rotulo, comision }: { rotulo: string; comision: ComisionParaEstudiante }) {
  return (
    <p className="mt-3 text-sm">
      {rotulo}
      <br />
      <strong>{comision.horario}</strong>
      {comision.docentes.length > 0 && ` · ${comision.docentes.join(", ")}`}
    </p>
  )
}
