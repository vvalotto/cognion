import { useEffect, useRef, useState } from "react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { ApiError } from "@/lib/api-client"
import {
  anotarse,
  listarComisionesDelEstudiante,
  type ComisionParaEstudiante,
} from "@/lib/identidad-estudiante-api"
import { useConsulta } from "@/lib/use-consulta"

type Aviso = { tipo: "exito" | "error"; texto: string }

const ERROR_GENERICO = "No pudimos anotarte. Revisá tu conexión e intentá de nuevo."

/**
 * «Mis materias» del Estudiante (`#materias`, `wireframes-identidad-mis-materias.md` §5,
 * `US-13.2.2`): lo que cursa y las comisiones abiertas en las que se puede anotar.
 */
export function MisMaterias() {
  const { datos, error, cargando, recargar } = useConsulta(listarComisionesDelEstudiante)
  const [elegida, setElegida] = useState<ComisionParaEstudiante | null>(null)
  const [enviando, setEnviando] = useState(false)
  const [aviso, setAviso] = useState<Aviso | null>(null)

  async function confirmar() {
    if (!elegida || enviando) return
    setEnviando(true)
    try {
      await anotarse(elegida.id)
      setAviso({ tipo: "exito", texto: `Listo, ya estás cursando ${elegida.materia}.` })
    } catch (e) {
      setAviso({ tipo: "error", texto: e instanceof ApiError ? e.message : ERROR_GENERICO })
    } finally {
      setEnviando(false)
      setElegida(null)
      recargar()
    }
  }

  return (
    <div>
      <h1 className="text-lg font-semibold">Mis materias</h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Anotate en la comisión que cursás. Podés cursar varias materias, con una comisión por
        materia.
      </p>

      {aviso && (
        <div
          role={aviso.tipo === "error" ? "alert" : "status"}
          className={
            aviso.tipo === "error"
              ? "mt-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800"
              : "mt-4 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
          }
        >
          {aviso.texto}
        </div>
      )}

      {cargando && <p className="mt-6 text-sm text-muted-foreground">Cargando…</p>}
      {!cargando && !datos && (
        <div className="mt-6">
          <p role="alert" className="text-sm text-muted-foreground">
            No pudimos cargar tus materias.
          </p>
          <Button className="mt-2" variant="outline" onClick={recargar}>
            Reintentar
          </Button>
        </div>
      )}
      {datos && (
        <>
          <h2 className="mt-6 text-sm font-semibold">Cursando</h2>
          {datos.cursando.length === 0 && (
            <p className="mt-2 text-sm text-muted-foreground">
              Todavía no te anotaste en ninguna comisión.
            </p>
          )}
          {datos.cursando.map((comision) => (
            <Card key={comision.id} className="mt-2 gap-1 p-4">
              <p className="flex items-center gap-2 font-semibold">
                {comision.materia}
                <Badge>Cursando</Badge>
              </p>
              <Detalle comision={comision} />
            </Card>
          ))}

          <h2 className="mt-6 text-sm font-semibold">Comisiones abiertas</h2>
          {datos.abiertas.length === 0 && (
            <p className="mt-2 text-sm text-muted-foreground">
              No hay otras comisiones abiertas por ahora.
            </p>
          )}
          {porMateria(datos.abiertas).map(([materiaId, comisiones]) => (
            <Card key={materiaId} className="mt-2 gap-3 p-4">
              <div>
                <h3 className="font-semibold">{comisiones[0].materia}</h3>
                {comisiones[0].ya_cursa_la_materia && (
                  <p className="mt-1 text-xs text-muted-foreground">Ya cursás esta materia.</p>
                )}
              </div>
              {comisiones.map((comision) => (
                <div
                  key={comision.id}
                  className="flex flex-wrap items-center justify-between gap-2"
                >
                  <Detalle comision={comision} />
                  {!comision.ya_cursa_la_materia && (
                    <Button
                      onClick={() => {
                        setAviso(null)
                        setElegida(comision)
                      }}
                    >
                      Anotarme
                    </Button>
                  )}
                </div>
              ))}
            </Card>
          ))}
        </>
      )}
      {error !== null && datos && (
        <p role="alert" className="mt-4 text-sm text-muted-foreground">
          No pudimos actualizar la lista.
        </p>
      )}

      {elegida && (
        <Confirmacion
          comision={elegida}
          enviando={enviando}
          onConfirmar={() => void confirmar()}
          onCancelar={() => setElegida(null)}
        />
      )}
    </div>
  )
}

function docentesDe(comision: ComisionParaEstudiante): string | null {
  if (comision.docentes.length === 0) return null
  const rotulo = comision.docentes.length === 1 ? "Docente" : "Docentes"
  return `${rotulo}: ${comision.docentes.join(", ")}`
}

function Detalle({ comision }: { comision: ComisionParaEstudiante }) {
  return (
    <div className="text-sm">
      <p>{comision.horario}</p>
      <p className="text-muted-foreground">{docentesDe(comision)}</p>
    </div>
  )
}

function porMateria(
  comisiones: ComisionParaEstudiante[],
): [string, ComisionParaEstudiante[]][] {
  const grupos = new Map<string, ComisionParaEstudiante[]>()
  for (const comision of comisiones) {
    const grupo = grupos.get(comision.materia_id)
    if (grupo) grupo.push(comision)
    else grupos.set(comision.materia_id, [comision])
  }
  return [...grupos]
}

function Confirmacion({
  comision,
  enviando,
  onConfirmar,
  onCancelar,
}: {
  comision: ComisionParaEstudiante
  enviando: boolean
  onConfirmar: () => void
  onCancelar: () => void
}) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    ref.current?.focus()
  }, [])

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div
        ref={ref}
        role="dialog"
        aria-modal="true"
        aria-labelledby="anotarme-titulo"
        tabIndex={-1}
        className="w-full max-w-sm rounded-xl bg-card p-5 shadow-lg outline-none"
        onKeyDown={(e) => {
          if (e.key === "Escape" && !enviando) onCancelar()
        }}
      >
        <h2 id="anotarme-titulo" className="font-semibold">
          Anotarme en {comision.materia}
        </h2>
        <div className="mt-2">
          <Detalle comision={comision} />
        </div>
        <p className="mt-3 text-sm text-muted-foreground">
          Vas a ver las actividades de esta comisión, y su docente va a ver tu nombre y tus
          resultados en ella.
        </p>
        <div className="mt-4 flex justify-end gap-2">
          <Button variant="outline" disabled={enviando} onClick={onCancelar}>
            Cancelar
          </Button>
          <Button disabled={enviando} onClick={onConfirmar}>
            Anotarme
          </Button>
        </div>
      </div>
    </div>
  )
}
