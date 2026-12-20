import { useCallback, useState } from "react"

import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { ApiError } from "@/lib/api-client"
import { darDeBajaEstudiante, tieneEvaluacionSinTerminar } from "@/lib/identidad-comisiones-api"
import type {
  ComisionParaEstudiante,
  CursadaAnterior,
} from "@/lib/identidad-estudiante-api"
import {
  cambiarDeComisionCuenta,
  inscribirCuenta,
  listarComisionesDeCuenta,
} from "@/lib/inscripciones-de-cuenta-api"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

interface Props {
  usuarioId: string
  nombre: string
  /** Una cuenta inactiva no ofrece inscribir. */
  activa: boolean
}

type Dialogo =
  | { tipo: "inscribir"; comisionId: string }
  | { tipo: "baja"; comision: ComisionParaEstudiante }
  | { tipo: "bloqueado" }

const MOTIVOS = { cerrada: "Cerrada", la_dejaste: "Dejada", de_baja: "De baja" }

/** Comisiones de un estudiante, con las acciones del Administrador (`US-13.3.2`). */
export function InscripcionesDeCuenta({ usuarioId, nombre, activa }: Props) {
  const consultar = useCallback(
    (senal: AbortSignal) => listarComisionesDeCuenta(usuarioId, senal),
    [usuarioId],
  )
  const { datos: comisiones, error: errorDeCarga, recargar } = useConsulta(consultar)
  const [dialogo, setDialogo] = useState<Dialogo | null>(null)
  const [ocupado, setOcupado] = useState(false)
  const [aviso, setAviso] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const senalDeEnvio = useSenalDeEnvio(usuarioId)
  const cerrar = useCallback(() => setDialogo(null), [])

  async function enviar(accion: (senal?: AbortSignal) => Promise<void>, hecho: string) {
    if (ocupado) return
    setOcupado(true)
    const senal = senalDeEnvio()
    let siguiente: Dialogo | null = null
    try {
      await accion(senal)
      setAviso(hecho)
    } catch (err) {
      if (senal?.aborted) return
      if (tieneEvaluacionSinTerminar(err)) {
        siguiente = { tipo: "bloqueado" }
      } else if (err instanceof ApiError) {
        setError(err.message)
      } else {
        throw err
      }
    } finally {
      setOcupado(false)
    }
    setDialogo(siguiente)
    recargar()
  }

  function abrir(nuevo: Dialogo) {
    setAviso(null)
    setError(null)
    setDialogo(nuevo)
  }

  if (!comisiones) {
    return errorDeCarga instanceof ApiError ? (
      <Alerta texto={errorDeCarga.message} />
    ) : (
      <p className="mt-4 text-sm text-muted-foreground">Cargando…</p>
    )
  }

  const { cursando, abiertas, anteriores } = comisiones

  return (
    <>
      {aviso && (
        <div role="status" className="mt-4 rounded-lg border border-border bg-muted px-3 py-2 text-sm">
          {aviso}
        </div>
      )}
      {error && <Alerta texto={error} />}

      <h2 className="mt-6 text-sm font-semibold">Cursando</h2>
      {cursando.length === 0 && (
        <p className="mt-2 text-sm text-muted-foreground">No está cursando ninguna materia.</p>
      )}
      {cursando.map((comision) => (
        <Card key={comision.id} className="mt-2 flex flex-row flex-wrap items-center justify-between gap-2 p-4">
          <div className="text-sm">
            <p className="font-semibold">{comision.materia}</p>
            <p>{[comision.horario, comision.docentes.join(", ")].filter(Boolean).join(" · ")}</p>
          </div>
          <Button
            variant="outline"
            size="sm"
            className="border-destructive text-destructive hover:bg-destructive/10 hover:text-destructive"
            aria-label={`Dar de baja de ${comision.materia}`}
            onClick={() => abrir({ tipo: "baja", comision })}
          >
            Dar de baja
          </Button>
        </Card>
      ))}
      {activa && (
        <Button
          variant="outline"
          className="mt-3 w-full"
          onClick={() => abrir({ tipo: "inscribir", comisionId: abiertas[0]?.id ?? "" })}
        >
          Inscribir en una comisión
        </Button>
      )}

      <Anteriores cursadas={anteriores} />

      {dialogo?.tipo === "inscribir" && (
        <Inscribir
          abiertas={abiertas}
          cursando={cursando}
          comisionId={dialogo.comisionId}
          ocupado={ocupado}
          onElegir={(comisionId) => setDialogo({ tipo: "inscribir", comisionId })}
          onCancelar={cerrar}
          onConfirmar={(elegida) => {
            const destino = `${elegida.materia} · ${elegida.horario}`
            const [accion, hecho] = elegida.ya_cursa_la_materia
              ? [cambiarDeComisionCuenta, `Cambiaste a ${nombre} a ${destino}.`]
              : [inscribirCuenta, `Inscribiste a ${nombre} en ${destino}.`]
            void enviar((senal) => accion(usuarioId, elegida.id, senal), hecho)
          }}
        />
      )}
      {dialogo?.tipo === "baja" && (
        <ConfirmarModal
          titulo={`¿Dar de baja de ${dialogo.comision.materia}?`}
          etiquetaConfirmar="Dar de baja"
          variante="peligro"
          ocupado={ocupado}
          onCancelar={cerrar}
          onConfirmar={() => {
            const { comision } = dialogo
            void enviar(
              (senal) => darDeBajaEstudiante(comision.id, usuarioId, senal),
              `Diste de baja a ${nombre} de ${comision.materia}.`,
            )
          }}
        >
          <p>
            Deja de ver sus actividades y avisos. <strong>Lo que ya rindió no se borra.</strong>
          </p>
        </ConfirmarModal>
      )}
      {dialogo?.tipo === "bloqueado" && (
        <ConfirmarModal
          titulo={`No se puede dar de baja a ${nombre} todavía`}
          etiquetaConfirmar=""
          soloAviso
          onConfirmar={cerrar}
          onCancelar={cerrar}
        >
          <p>
            Tiene una evaluación en curso o suspendida. Vas a poder cuando la finalice o venza la
            actividad.
          </p>
        </ConfirmarModal>
      )}
    </>
  )
}

function Alerta({ texto }: { texto: string }) {
  return (
    <div
      role="alert"
      className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
    >
      {texto}
    </div>
  )
}

interface PropsDeInscribir {
  abiertas: ComisionParaEstudiante[]
  cursando: ComisionParaEstudiante[]
  comisionId: string
  ocupado: boolean
  onElegir: (comisionId: string) => void
  onConfirmar: (elegida: ComisionParaEstudiante) => void
  onCancelar: () => void
}

function Inscribir(props: PropsDeInscribir) {
  const elegida = props.abiertas.find((c) => c.id === props.comisionId)
  const actual = props.cursando.find((c) => c.materia_id === elegida?.materia_id)
  return (
    <ConfirmarModal
      titulo="Inscribir en una comisión"
      etiquetaConfirmar={elegida?.ya_cursa_la_materia ? "Cambiar de comisión" : "Inscribir"}
      ocupado={props.ocupado}
      soloAviso={!elegida}
      onCancelar={props.onCancelar}
      onConfirmar={() => elegida && props.onConfirmar(elegida)}
    >
      {elegida ? (
        <>
          <p>Solo aparecen comisiones abiertas.</p>
          <select
            aria-label="Comisión"
            className="mt-2 w-full rounded-lg border border-border bg-background px-3 py-2"
            value={props.comisionId}
            onChange={(evento) => props.onElegir(evento.target.value)}
          >
            {props.abiertas.map((comision) => (
              <option key={comision.id} value={comision.id}>
                {comision.materia} · {comision.horario}
              </option>
            ))}
          </select>
          {actual && (
            <p className="mt-2">
              Ya cursa {actual.materia} en <strong>{actual.horario}</strong>. Se la cambia de
              comisión; lo rendido no se borra.
            </p>
          )}
        </>
      ) : (
        <p>No hay comisiones abiertas en las que se pueda inscribir.</p>
      )}
    </ConfirmarModal>
  )
}

function Anteriores({ cursadas }: { cursadas: CursadaAnterior[] }) {
  if (cursadas.length === 0) return null
  return (
    <>
      <h2 className="mt-6 text-sm font-semibold">Cursadas anteriores</h2>
      {cursadas.map((cursada) => (
        <Card key={cursada.id} className="mt-2 flex flex-row items-center justify-between gap-2 p-4">
          <p className="text-sm">
            {[
              cursada.materia,
              cursada.horario,
              cursada.fecha && new Date(cursada.fecha).getFullYear(),
            ]
              .filter(Boolean)
              .join(" · ")}
          </p>
          <Badge variant="estado-inactiva" className="shrink-0 whitespace-nowrap">{MOTIVOS[cursada.motivo]}</Badge>
        </Card>
      ))}
    </>
  )
}
