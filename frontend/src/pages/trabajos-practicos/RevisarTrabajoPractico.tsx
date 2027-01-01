import {
  Ban,
  Clock,
  Eye,
  History,
  Lock,
  LockOpen,
  MessageSquare,
  Pencil,
  Play,
  RotateCcw,
  Users,
} from "lucide-react"
import { useCallback, useState } from "react"
import { Link, useLocation, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button, buttonVariants } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import type { Valor } from "@/lib/evaluaciones-api"
import {
  cerrarEntrega,
  reabrirEntrega,
  type CambioDeEvaluacion,
  type Nota,
  type NotasDeEntrega,
  type Revision,
} from "@/lib/revision-api"
import { useAccion } from "@/lib/use-accion"
import { cn } from "@/lib/utils"

import { enLista, nombreDePila } from "./nombres"
import { Aviso, AvisoDeError, BOTON_DE_BLOQUE, MenuDelTrabajo, Titulo } from "./piezas"
import { rutaDeEvaluar, rutaDeInicio } from "./rutas"
import { useRevision } from "./use-revision"
import { escribirNota, ORDEN_DE_VALORES, VALORES } from "./valores"

interface Parametros {
  trabajoId: string
  comisionId: string
  grupoId: string
  entregaId: string
}

/** «Revisar»: la nota de un grupo, de dónde sale, y cerrarla o reabrirla (`RF-31`). */
export function RevisarTrabajoPractico() {
  const { trabajoId, comisionId, grupoId, entregaId } = useParams<Partial<Parametros> & Record<string, string>>()
  if (!trabajoId || !comisionId || !grupoId || !entregaId) return null
  return (
    <Revisar
      key={`${grupoId}-${entregaId}`}
      {...{ trabajoId, comisionId, grupoId, entregaId }}
    />
  )
}

function Revisar(parametros: Parametros) {
  const { trabajoId, comisionId, grupoId, entregaId } = parametros
  const avisoInicial = (useLocation().state as { aviso?: string } | null)?.aviso ?? null
  const [aviso, setAviso] = useState(avisoInicial)
  const { revision, actualizar, recargar, contexto, fallo } = useRevision(parametros)
  const editable = contexto?.editable ?? false

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: rutaDeInicio(comisionId) },
          { label: revision?.entrega_nombre ?? "Entrega", to: rutaDeInicio(comisionId, entregaId) },
          { label: revision?.grupo_nombre ?? "Grupo" },
        ]}
      />
      <MenuDelTrabajo trabajoId={trabajoId} comisionId={comisionId} actual="evaluar" />
      <AvisoDeError mensaje={fallo} />
      {!revision && !fallo && <p className="text-sm text-muted-foreground">Cargando…</p>}
      {revision && (
        <>
          <h1 className="text-[21px] font-semibold">{revision.grupo_nombre}</h1>
          <p className="text-[13px] text-muted-foreground">{enLista(revision.integrantes)}</p>
          {aviso && (
            <Aviso tono="verde" role="status">
              {aviso}
            </Aviso>
          )}
          {contexto?.anulada && (
            <Aviso icono={Ban}>
              Esta entrega está anulada en esta comisión: no cuenta para la nota. Lo que ya se evaluó se
              conserva.
            </Aviso>
          )}
          {contexto?.comisionCerrada && (
            <Aviso icono={Lock}>La comisión está cerrada: la entrega queda solo para consultar.</Aviso>
          )}
          {revision.notas ? (
            <Notas revision={revision} notas={revision.notas} />
          ) : (
            <SinVerNotas
              revision={revision}
              evaluar={
                editable ? rutaDeEvaluar(trabajoId, comisionId, grupoId, entregaId) : undefined
              }
            />
          )}
          {editable && revision.me_toca && revision.notas && (
            <Acciones
              revision={revision}
              nota={revision.notas.nota}
              corregir={rutaDeEvaluar(trabajoId, comisionId, grupoId, entregaId)}
              onRechazo={recargar}
              onCambio={(nueva, mensaje) => {
                actualizar(nueva)
                setAviso(mensaje)
              }}
            />
          )}
          {contexto?.siguiente && (
            <Link
              to={rutaDeEvaluar(trabajoId, comisionId, contexto.siguiente.id, entregaId)}
              className={cn(
                buttonVariants({ variant: revision.estado === "cerrada" ? "default" : "outline" }),
                BOTON_DE_BLOQUE,
              )}
            >
              <Play aria-hidden="true" />
              Evaluar {contexto.siguiente.nombre}
            </Link>
          )}
        </>
      )}
    </div>
  )
}

/** Quien no confirmó, o no evalúa al grupo, no ve ninguna nota antes del cierre. */
function SinVerNotas({
  revision: { me_toca, docentes },
  evaluar,
}: {
  revision: Revision
  evaluar?: string
}) {
  return (
    <>
      <Aviso tono="gris" icono={Eye}>
        {me_toca
          ? "Primero confirmá tu evaluación."
          : docentes.length === 0
            ? "Este grupo todavía no tiene docentes que lo evalúen."
            : `Este grupo lo ${docentes.length > 1 ? "evalúan" : "evalúa"} ${enLista(docentes)}. Vas a ver las notas cuando cierren la entrega.`}
      </Aviso>
      {me_toca && evaluar && (
        <Link to={evaluar} className={cn(buttonVariants(), BOTON_DE_BLOQUE)}>
          <Play aria-hidden="true" />
          Evaluar
        </Link>
      )}
    </>
  )
}

const quienesFaltan = ({ docentes }: Revision) => docentes.filter(({ confirmo }) => !confirmo)

function Notas({ revision, notas }: { revision: Revision; notas: NotasDeEntrega }) {
  const conObservacion = notas.docentes.filter(({ observacion }) => observacion !== "")
  return (
    <>
      <Card className="mt-3.5 gap-0 p-3.5">
        <p className="flex items-center justify-between gap-2.5">
          <b>{revision.estado === "cerrada" ? "Nota de la entrega" : "Nota provisoria"}</b>
          <Nivel nivel={notas.nota.nivel} />
        </p>
        <Escala nota={notas.nota} />
      </Card>
      <EstadoDeLaNota revision={revision} />
      <Titulo>
        <Users aria-hidden="true" className="size-5" />
        Qué puso cada docente
      </Titulo>
      <TablaDeValores revision={revision} notas={notas} />
      {conObservacion.length > 0 && (
        <>
          <Titulo>
            <MessageSquare aria-hidden="true" className="size-5" />
            Observaciones
          </Titulo>
          {conObservacion.map(({ docente_id, nombre, observacion }) => (
            <Card key={docente_id} className="mb-2.5 gap-0 p-3.5">
              <b>{nombre}</b>
              <p className="text-[13px] whitespace-pre-line text-muted-foreground">{observacion}</p>
            </Card>
          ))}
        </>
      )}
      <Historial cambios={notas.historial} />
    </>
  )
}

function EstadoDeLaNota({ revision }: { revision: Revision }) {
  if (revision.estado === "cerrada")
    return (
      <Aviso tono="verde" icono={Lock}>
        Cerrada por {revision.cerrada_por}. El grupo ya ve su nota.
      </Aviso>
    )
  const faltan = quienesFaltan(revision)
  return (
    <>
      {revision.estado === "reabierta" && (
        <Aviso icono={RotateCcw}>Reabierta: el grupo ve «En revisión», sin nota.</Aviso>
      )}
      {faltan.length > 0 ? (
        <Aviso icono={Clock}>
          Falta {enLista(faltan)}. La nota cambia cuando {faltan.length > 1 ? "confirmen" : "confirme"}.
        </Aviso>
      ) : (
        <Aviso tono="gris" icono={LockOpen}>
          Confirmaron todos. El grupo todavía no ve la nota: falta cerrarla.
        </Aviso>
      )}
    </>
  )
}

function Nivel({ nivel }: { nivel: Valor }) {
  const { nombre, suave, icono: Icono } = VALORES[nivel]
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[13px] font-semibold",
        suave,
      )}
    >
      <Icono aria-hidden="true" className="size-4" />
      {nombre}
    </span>
  )
}

const TRAMOS = [
  { nombre: "Insuf.", ancho: "25%", color: "border-[#e9a29b]" },
  { nombre: "Alcanzado", ancho: "50%", color: "border-[#9cc4e4]" },
  { nombre: "Superado", ancho: "25%", color: "border-[#94cba9]" },
]
const CORTES = [
  { valor: "4", en: "2%" },
  { valor: "5,5", en: "25%" },
  { valor: "8,5", en: "75%" },
  { valor: "10", en: "98%" },
]

/** La nota sobre la escala de 4 a 10, con los cortes de cada nivel. */
function Escala({ nota: { valor } }: { nota: Nota }) {
  const lugar = Math.max(4, Math.min(96, ((Number(valor) - 4) / 6) * 100))
  return (
    <div className="mx-1 mt-9 text-xs">
      <div className="relative flex text-center">
        <span
          className="absolute -top-[30px] -translate-x-1/2 text-[15px] font-bold after:mx-auto after:mt-px after:block after:size-0 after:border-7 after:border-b-0 after:border-transparent after:border-t-current after:content-['']"
          style={{ left: `${lugar}%` }}
        >
          {escribirNota(valor)}
        </span>
        {TRAMOS.map(({ nombre, ancho, color }) => (
          <span
            key={nombre}
            aria-hidden="true"
            className={cn("border-t-10 pt-1.5", color)}
            style={{ width: ancho }}
          >
            {nombre}
          </span>
        ))}
      </div>
      <div aria-hidden="true" className="relative h-4 text-[11px] text-muted-foreground">
        {CORTES.map(({ valor: corte, en }) => (
          <span key={corte} className="absolute -translate-x-1/2" style={{ left: en }}>
            {corte}
          </span>
        ))}
      </div>
    </div>
  )
}

/** Los criterios por docente, coloreados por valor; cada celda lleva también su letra y su ícono. */
function TablaDeValores({ revision, notas }: { revision: Revision; notas: NotasDeEntrega }) {
  const { docentes } = revision
  const notaDe = (id: string) => notas.docentes.find(({ docente_id }) => docente_id === id)?.nota
  return (
    <>
      <Card className="gap-0 overflow-x-auto p-0">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border text-[13px] text-muted-foreground">
              <th className="py-2 pr-1.5 pl-3 text-left font-medium">Criterio</th>
              {docentes.map(({ id, nombre }) => (
                <th key={id} className="px-1 py-2 text-center font-medium">
                  {nombreDePila(nombre)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {notas.criterios.map(({ id, texto, valores }) => (
              <tr key={id}>
                <th className="py-2 pr-1.5 pl-3 text-left font-normal">{texto}</th>
                {docentes.map((docente) => (
                  <td key={docente.id} className="w-[62px] p-1">
                    <Celda valor={valores.find((uno) => uno.docente_id === docente.id)?.valor} />
                  </td>
                ))}
              </tr>
            ))}
            <tr>
              <th className="py-2.5 pr-1.5 pl-3 text-left">Nota</th>
              {docentes.map(({ id }) => {
                const nota = notaDe(id)
                return (
                  <td key={id} className="px-1 py-2.5 text-center font-semibold">
                    {nota ? escribirNota(nota.valor) : "–"}
                  </td>
                )
              })}
            </tr>
          </tbody>
        </table>
      </Card>
      <p className="mt-1.5 text-[13px] text-muted-foreground">
        I: Insuficiente (4) · A: Alcanzado (7) · S: Superado (10)
      </p>
    </>
  )
}

function Celda({ valor }: { valor?: Valor }) {
  const clase = "flex items-center justify-center gap-0.5 rounded-[7px] px-0.5 py-2 font-semibold"
  if (!valor) return <span className={cn(clase, "bg-[#f0f3f5] text-[#606870]")}>–</span>
  const { nombre, icono: Icono, suave } = VALORES[valor]
  return (
    <span className={cn(clase, suave)}>
      <Icono aria-hidden="true" className="size-4" />
      <span aria-hidden="true">{nombre.charAt(0)}</span>
      <span className="sr-only">{nombre}</span>
    </span>
  )
}

const nombreDeValor = (valor: string) =>
  ORDEN_DE_VALORES.includes(valor as Valor) ? VALORES[valor as Valor].nombre : valor

function describirCambio({ hecho, criterio, anterior, nuevo, nota }: CambioDeEvaluacion) {
  const resultado = nota === null ? "" : escribirNota(nota)
  const queda = resultado && `. La nota quedó en ${resultado}`
  switch (hecho) {
    case "evaluacion_confirmada":
      return `confirmó su evaluación${queda}`
    case "criterio_corregido":
      return `corrigió «${criterio}» de ${nombreDeValor(anterior)} a ${nombreDeValor(nuevo)}${queda}`
    case "observacion_corregida":
      return "cambió su observación"
    case "entrega_cerrada":
      return `cerró la entrega${resultado && ` con ${resultado}`}`
    case "entrega_reabierta":
      return "reabrió la entrega"
  }
}

const cuando = (en: string) =>
  new Date(en).toLocaleString("es-AR", {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  })

function Historial({ cambios }: { cambios: CambioDeEvaluacion[] }) {
  return (
    <Card className="mt-3 p-0">
      <details>
        <summary className="flex min-h-[52px] cursor-pointer items-center gap-1.5 px-3.5 text-sm font-semibold">
          <History aria-hidden="true" className="size-4" />
          Historial ({cambios.length})
        </summary>
        <ul className="flex flex-col gap-1.5 px-3.5 pb-3.5 text-[13px]">
          {cambios.map((cambio, indice) => (
            <li key={`${cambio.en}-${indice}`}>
              {cuando(cambio.en)} · {cambio.docente} {describirCambio(cambio)}
            </li>
          ))}
        </ul>
      </details>
    </Card>
  )
}

/** Corregir, cerrar o reabrir. Un rechazo vuelve a pedir la revisión: la nota que se ve es la de ahora. */
function Acciones({
  revision,
  nota,
  corregir,
  onCambio,
  onRechazo,
}: {
  revision: Revision
  nota: Nota
  corregir: string
  onCambio: (revision: Revision, aviso: string) => void
  onRechazo: () => void
}) {
  const { grupo_id, entrega_id, grupo_nombre } = revision
  const cerrada = revision.estado === "cerrada"
  const faltan = quienesFaltan(revision)
  const [dialogo, setDialogo] = useState<"cerrar" | "reabrir" | null>(null)
  const { ejecutar, ocupado, error, limpiarError } = useAccion()
  const ocultar = useCallback(() => {
    setDialogo(null)
    limpiarError()
  }, [limpiarError])

  function hacer(operacion: (signal?: AbortSignal) => Promise<Revision>, mensaje: string) {
    void ejecutar(
      (signal) =>
        operacion(signal).catch((rechazo: unknown) => {
          onRechazo()
          throw rechazo
        }),
      (nueva) => {
        ocultar()
        onCambio(nueva, mensaje)
      },
    )
  }

  // Si otro docente la cerró o la reabrió con el diálogo abierto, ya no hay nada que confirmar.
  const abierto = dialogo === (cerrada ? "reabrir" : "cerrar")
  return (
    <>
      {!abierto && <AvisoDeError mensaje={error} />}
      {cerrada ? (
        <Button
          type="button"
          variant="outline"
          className={BOTON_DE_BLOQUE}
          onClick={() => setDialogo("reabrir")}
        >
          <RotateCcw aria-hidden="true" />
          Reabrir la entrega
        </Button>
      ) : (
        <>
          <Link
            to={corregir}
            className={cn(buttonVariants({ variant: "outline" }), BOTON_DE_BLOQUE)}
          >
            <Pencil aria-hidden="true" />
            Corregir lo mío
          </Link>
          <Button type="button" className={BOTON_DE_BLOQUE} onClick={() => setDialogo("cerrar")}>
            <Lock aria-hidden="true" />
            Cerrar y mostrar al grupo
          </Button>
        </>
      )}
      {abierto && !cerrada && (
        <ConfirmarModal
          titulo={`¿Cerrar la entrega de ${grupo_nombre}?`}
          etiquetaConfirmar="Cerrar y mostrar"
          ocupado={ocupado}
          botonesGrandes
          onConfirmar={() =>
            hacer(
              (signal) => cerrarEntrega(grupo_id, entrega_id, nota.valor, signal),
              "Cerraste la entrega.",
            )
          }
          onCancelar={ocultar}
        >
          <p>
            El grupo va a ver su nota: <b>{escribirNota(nota.valor)}</b>, {VALORES[nota.nivel].nombre}.
          </p>
          {faltan.length > 0 && (
            <Aviso>
              <b>Falta {enLista(faltan)}.</b> Si cerrás ahora, no{" "}
              {faltan.length > 1 ? "cuentan" : "cuenta"} en el promedio.
            </Aviso>
          )}
          <p className="mt-2">Si hace falta corregir, se puede reabrir.</p>
          <AvisoDeError mensaje={error} />
        </ConfirmarModal>
      )}
      {abierto && cerrada && (
        <ConfirmarModal
          titulo={`¿Reabrir la entrega de ${grupo_nombre}?`}
          etiquetaConfirmar="Reabrir"
          ocupado={ocupado}
          botonesGrandes
          onConfirmar={() =>
            hacer(
              (signal) => reabrirEntrega(grupo_id, entrega_id, signal),
              "Reabriste la entrega.",
            )
          }
          onCancelar={ocultar}
        >
          El grupo deja de ver la nota y ve «En revisión» hasta que la cierres de nuevo. Queda registrado
          quién la reabrió y cuándo.
          <AvisoDeError mensaje={error} />
        </ConfirmarModal>
      )}
    </>
  )
}
