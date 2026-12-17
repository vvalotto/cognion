import { useState } from "react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import {
  listarComisionesDelEstudiante,
  type ComisionParaEstudiante,
} from "@/lib/identidad-estudiante-api"
import { useConsulta } from "@/lib/use-consulta"

import { ejecutar, mensajeDeError, type Accion } from "./mis-materias/acciones"
import { Confirmacion } from "./mis-materias/Confirmacion"
import { CursadasAnteriores } from "./mis-materias/CursadasAnteriores"
import { Detalle } from "./mis-materias/Detalle"

type Aviso = { tipo: "exito" | "error"; texto: string }

/**
 * «Mis materias» del Estudiante (`#materias`, `wireframes-identidad-mis-materias.md` §5,
 * `US-13.2.2`, `US-13.2.3`): lo que cursa, las comisiones abiertas en las que se puede anotar o a
 * las que se puede cambiar, y sus cursadas anteriores.
 */
export function MisMaterias() {
  const { datos, error, cargando, recargar } = useConsulta(listarComisionesDelEstudiante)
  const [accion, setAccion] = useState<Accion | null>(null)
  const [enviando, setEnviando] = useState(false)
  const [aviso, setAviso] = useState<Aviso | null>(null)

  async function confirmar() {
    if (!accion || enviando) return
    setEnviando(true)
    try {
      setAviso({ tipo: "exito", texto: await ejecutar(accion) })
    } catch (e) {
      setAviso({ tipo: "error", texto: mensajeDeError(accion, e) })
    } finally {
      setEnviando(false)
      setAccion(null)
      recargar()
    }
  }

  function pedir(nueva: Accion) {
    setAviso(null)
    setAccion(nueva)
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
              <div className="flex flex-wrap items-center justify-between gap-2">
                <Detalle comision={comision} />
                <Button variant="destructive" onClick={() => pedir({ tipo: "dejar", comision })}>
                  Dejar la materia
                </Button>
              </div>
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
                  <p className="mt-1 text-xs text-muted-foreground">
                    Ya cursás esta materia. Podés pasarte a otra comisión.
                  </p>
                )}
              </div>
              {comisiones.map((comision) => (
                <div
                  key={comision.id}
                  className="flex flex-wrap items-center justify-between gap-2"
                >
                  <Detalle comision={comision} />
                  <BotonDeOferta comision={comision} cursando={datos.cursando} onPedir={pedir} />
                </div>
              ))}
            </Card>
          ))}

          <CursadasAnteriores cursadas={datos.anteriores} />
        </>
      )}
      {error !== null && datos && (
        <p role="alert" className="mt-4 text-sm text-muted-foreground">
          No pudimos actualizar la lista.
        </p>
      )}

      {accion && (
        <Confirmacion
          accion={accion}
          enviando={enviando}
          onConfirmar={() => void confirmar()}
          onCancelar={() => setAccion(null)}
        />
      )}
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

function BotonDeOferta({
  comision,
  cursando,
  onPedir,
}: {
  comision: ComisionParaEstudiante
  cursando: ComisionParaEstudiante[]
  onPedir: (accion: Accion) => void
}) {
  const origen = cursando.find((c) => c.materia_id === comision.materia_id)
  if (origen) {
    return (
      <Button variant="outline" onClick={() => onPedir({ tipo: "cambiar", origen, destino: comision })}>
        Cambiarme a esta
      </Button>
    )
  }
  if (comision.ya_cursa_la_materia) return null
  return <Button onClick={() => onPedir({ tipo: "anotarse", comision })}>Anotarme</Button>
}
