import {
  Check,
  Clock,
  CloudCheck,
  CloudOff,
  MessageSquare,
  Pencil,
  Star,
  UserCheck,
  X,
  type LucideIcon,
} from "lucide-react"
import { useCallback, useId, useRef, useState } from "react"
import { useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import type { EstadoDeGuardado } from "@/lib/cola-de-guardado"
import type { Evaluacion, Valor } from "@/lib/evaluaciones-api"
import { useAvisoAlSalir } from "@/lib/use-aviso-al-salir"
import { cn } from "@/lib/utils"

import { enLista } from "./nombres"
import { AreaDeTexto, Aviso, AvisoDeError, BarraDeAvance, Pila } from "./piezas"
import { rutaDeInicio } from "./rutas"
import { useEvaluacion } from "./use-evaluacion"

const VALORES: { valor: Valor; nombre: string; icono: LucideIcon; marcado: string }[] = [
  { valor: "insuficiente", nombre: "Insuficiente", icono: X, marcado: "border-[#b42318] bg-[#b42318]" },
  { valor: "alcanzado", nombre: "Alcanzado", icono: Check, marcado: "border-[#1d75b5] bg-[#1d75b5]" },
  { valor: "superado", nombre: "Superado", icono: Star, marcado: "border-[#2b7a4b] bg-[#2b7a4b]" },
]

/** «Evaluar»: un toque por criterio, sin menús, con el avance y la acción principal fijos abajo (`RF-30`). */
export function EvaluarTrabajoPractico() {
  const { comisionId, grupoId, entregaId } = useParams<{
    comisionId: string
    grupoId: string
    entregaId: string
  }>()
  if (!comisionId || !grupoId || !entregaId) return null
  return <Evaluar key={`${grupoId}-${entregaId}`} {...{ comisionId, grupoId, entregaId }} />
}

function Evaluar({
  comisionId,
  grupoId,
  entregaId,
}: {
  comisionId: string
  grupoId: string
  entregaId: string
}) {
  const navigate = useNavigate()
  const guardado = useEvaluacion(grupoId, entregaId)
  const { evaluacion, falloAlCargar, pendientes, estado, rechazo } = guardado
  const [falta, setFalta] = useState<string | null>(null)
  const [sinGuardar, setSinGuardar] = useState(false)
  const tarjetas = useRef(new Map<string, HTMLElement>())
  const salida = useAvisoAlSalir(pendientes.length > 0)
  const cerrarAviso = useCallback(() => setSinGuardar(false), [])
  const inicio = rutaDeInicio(comisionId, entregaId)

  function terminar({ criterios, confirmada }: Evaluacion) {
    const primero = criterios.find(({ valor }) => valor === null)
    if (primero) {
      setFalta(primero.id)
      const tarjeta = tarjetas.current.get(primero.id)
      tarjeta?.querySelector("button")?.focus({ preventScroll: true })
      tarjeta?.scrollIntoView?.({ block: "center" })
      return
    }
    void guardado.terminar(
      () =>
        void navigate(inicio, {
          state: { aviso: confirmada ? "Corregiste tu evaluación." : "Confirmaste tu evaluación." },
        }),
      () => setSinGuardar(true),
    )
  }

  return (
    <div className="pb-32">
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: rutaDeInicio(comisionId) },
          { label: evaluacion?.entrega_nombre ?? "Entrega", to: inicio },
          { label: evaluacion?.grupo_nombre ?? "Grupo" },
        ]}
      />
      {!evaluacion && falloAlCargar && <AvisoDeError mensaje={falloAlCargar} />}
      {!evaluacion && !falloAlCargar && <p className="text-sm text-muted-foreground">Cargando…</p>}
      {evaluacion && (
        <>
          <div className="mb-3.5 flex items-center gap-3">
            <div className="min-w-0 flex-1">
              <h1 className="text-[21px] font-semibold">{evaluacion.grupo_nombre}</h1>
              <p className="text-[13px] text-muted-foreground">{enLista(evaluacion.integrantes)}</p>
            </div>
            <Pila personas={evaluacion.integrantes} />
          </div>
          {evaluacion.confirmada && (
            <Aviso icono={Pencil}>
              Estás corrigiendo tu evaluación. Cada cambio queda registrado y la nota se recalcula.
            </Aviso>
          )}
          <AvisoDeError mensaje={rechazo} />
          {evaluacion.criterios.map((criterio, indice) => (
            <Criterio
              key={criterio.id}
              ref={(tarjeta) => {
                if (tarjeta) tarjetas.current.set(criterio.id, tarjeta)
                else tarjetas.current.delete(criterio.id)
              }}
              numero={indice + 1}
              criterio={criterio}
              falta={falta === criterio.id && criterio.valor === null}
              sinGuardar={estado === "sin-conexion" && pendientes.includes(criterio.id)}
              onMarcar={(valor) => valor !== criterio.valor && guardado.marcar(criterio.id, valor)}
            />
          ))}
          <Observacion
            texto={evaluacion.observacion}
            onCambiar={guardado.anotar}
            onSalir={guardado.apurar}
          />
          <OtrosDocentes evaluacion={evaluacion} />
          <Pie
            evaluacion={evaluacion}
            estado={estado}
            ocupado={guardado.ocupado}
            onTerminar={() => terminar(evaluacion)}
          />
        </>
      )}
      {sinGuardar && (
        <ConfirmarModal
          titulo="Todavía no se guardó todo"
          etiquetaConfirmar=""
          soloAviso
          botonesGrandes
          onConfirmar={cerrarAviso}
          onCancelar={cerrarAviso}
        >
          Sin conexión no se puede confirmar. Dejá la pantalla abierta: se guarda solo cuando vuelva.
        </ConfirmarModal>
      )}
      {salida.preguntando && (
        <ConfirmarModal
          titulo="Todavía no se guardó todo"
          etiquetaConfirmar="Salir sin guardar"
          variante="peligro"
          botonesGrandes
          onConfirmar={salida.salir}
          onCancelar={salida.quedarse}
        >
          Si salís ahora, se pierde lo que falta guardar.
        </ConfirmarModal>
      )}
    </div>
  )
}

function Criterio({
  ref,
  numero,
  criterio,
  falta,
  sinGuardar,
  onMarcar,
}: {
  ref: (tarjeta: HTMLElement | null) => void
  numero: number
  criterio: Evaluacion["criterios"][number]
  falta: boolean
  sinGuardar: boolean
  onMarcar: (valor: Valor) => void
}) {
  const marcado = criterio.valor !== null
  return (
    <Card
      ref={ref}
      className={cn("mb-3 p-3.5", falta && "border-destructive ring-2 ring-destructive/30")}
    >
      <div className="mb-2.5 flex items-start gap-2.5 text-[15px] leading-snug font-medium">
        <span
          aria-hidden="true"
          className={cn(
            "inline-flex size-[26px] flex-none items-center justify-center rounded-full text-[13px] font-bold",
            marcado ? "bg-[#2b7a4b] text-white" : "bg-[#e9eef2] text-[#4a535b]",
          )}
        >
          {marcado ? <Check className="size-4" /> : numero}
        </span>
        <span>{criterio.texto}</span>
      </div>
      <div role="group" aria-label={criterio.texto} className="grid grid-cols-3 gap-[7px]">
        {VALORES.map(({ valor, nombre, icono: Icono, marcado: clases }) => {
          const elegido = criterio.valor === valor
          return (
            <button
              key={valor}
              type="button"
              aria-pressed={elegido}
              onClick={() => onMarcar(valor)}
              className={cn(
                "flex min-h-[60px] touch-manipulation flex-col items-center justify-center gap-[3px] rounded-lg border-[1.5px] px-0.5 py-1 text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
                elegido ? cn("font-bold text-white", clases) : "border-[#c6ced5] bg-card font-medium",
                elegido &&
                  sinGuardar &&
                  "opacity-60 outline-2 outline-offset-1 outline-[#7a5210] outline-dashed",
              )}
            >
              <Icono aria-hidden="true" className="size-5" />
              {nombre}
            </button>
          )
        })}
      </div>
      {falta && <p className="mt-1.5 text-[13px] text-destructive">Falta marcar este criterio.</p>}
      {sinGuardar && <p className="sr-only">Sin guardar.</p>}
    </Card>
  )
}

function Observacion({
  texto,
  onCambiar,
  onSalir,
}: {
  texto: string
  onCambiar: (texto: string) => void
  onSalir: () => void
}) {
  const campo = useId()
  return (
    <>
      <label htmlFor={campo} className="mt-4 mb-1.5 flex items-center gap-1.5 text-[13px] font-medium">
        <MessageSquare aria-hidden="true" className="size-4" />
        Observación (opcional)
      </label>
      <AreaDeTexto
        id={campo}
        rows={3}
        maxLength={2000}
        value={texto}
        onChange={(e) => onCambiar(e.target.value)}
        onBlur={onSalir}
      />
      <p className="mt-1 text-[13px] text-muted-foreground">Solo la ven los docentes.</p>
    </>
  )
}

function OtrosDocentes({ evaluacion: { otros_docentes, confirmada } }: { evaluacion: Evaluacion }) {
  if (otros_docentes.length === 0) return null
  return (
    <>
      <ul className="mt-1.5 flex flex-wrap gap-1.5">
        {otros_docentes.map(({ id, nombre, confirmo }) => {
          const Icono = confirmo ? UserCheck : Clock
          return (
            <li
              key={id}
              className="inline-flex items-center gap-1.5 rounded-full border border-border bg-card px-2.5 py-1 text-[13px]"
            >
              <Icono aria-hidden="true" className="size-4" />
              {nombre}: {confirmo ? "ya confirmó" : "todavía no confirmó"}
            </li>
          )
        })}
      </ul>
      {!confirmada && (
        <p className="mt-1.5 text-[13px] text-muted-foreground">
          Vas a ver lo que puso cada uno cuando confirmes.
        </p>
      )}
    </>
  )
}

const TEXTO_DE_ESTADO: Record<EstadoDeGuardado, string> = {
  quieto: "",
  guardando: "Guardando…",
  guardado: "Guardado",
  "sin-conexion": "Sin conexión: no se guardó. Reintentando…",
}

/** Fijo abajo, al alcance del pulgar: avance, estado del guardado y la acción principal. */
function Pie({
  evaluacion: { criterios, confirmada },
  estado,
  ocupado,
  onTerminar,
}: {
  evaluacion: Evaluacion
  estado: EstadoDeGuardado
  ocupado: boolean
  onTerminar: () => void
}) {
  const marcados = criterios.filter(({ valor }) => valor !== null).length
  return (
    <div className="fixed inset-x-0 bottom-0 z-20 border-t border-border bg-card px-4 pt-2 pb-[calc(10px+env(safe-area-inset-bottom))] shadow-[0_-2px_8px_rgba(0,0,0,.06)]">
      <div className="mx-auto max-w-[728px]">
        <BarraDeAvance hechos={marcados} total={criterios.length} />
        <div className="my-1.5 flex justify-between gap-3 text-[13px] text-muted-foreground">
          <span>
            {marcados} de {criterios.length} criterios
          </span>
          <span
            role="status"
            className={cn(
              "inline-flex items-center gap-1 text-right",
              estado === "sin-conexion" && "font-semibold text-destructive",
              estado === "guardado" && "text-[#14532d] dark:text-[#94cba9]",
            )}
          >
            {estado === "sin-conexion" && <CloudOff aria-hidden="true" className="size-4 flex-none" />}
            {estado === "guardado" && <CloudCheck aria-hidden="true" className="size-4 flex-none" />}
            {TEXTO_DE_ESTADO[estado]}
          </span>
        </div>
        <Button
          type="button"
          className="h-auto min-h-[46px] w-full gap-2 text-[15px] font-semibold"
          disabled={ocupado}
          onClick={onTerminar}
        >
          <Check aria-hidden="true" />
          {confirmada ? "Terminar la corrección" : "Confirmar mi evaluación"}
        </Button>
      </div>
    </div>
  )
}
