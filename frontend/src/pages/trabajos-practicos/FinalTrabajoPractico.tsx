import {
  Clock,
  Eye,
  Lock,
  Mic,
  Package,
  RotateCcw,
  UserCheck,
  UserX,
} from "lucide-react"
import { useCallback, useState } from "react"
import { useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { ApiError } from "@/lib/api-client"
import {
  cerrarFinal,
  evaluarMaterial,
  marcarAusencia,
  obtenerFinal,
  ponerOral,
  reabrirFinal,
  type CambioFinal,
  type Final,
  type FinalDeEstudiante,
} from "@/lib/final-api"
import { obtenerTrabajo } from "@/lib/trabajos-practicos-api"
import { useAccion } from "@/lib/use-accion"
import { useConsulta } from "@/lib/use-consulta"
import { cn } from "@/lib/utils"

import { BotonesDeValor } from "./BotonesDeValor"
import { CalculoDeLaNota } from "./CalculoDeLaNota"
import { Historial } from "./Historial"
import { enLista, nombreDePila } from "./nombres"
import { Aviso, AvisoDeError, BOTON_DE_BLOQUE, Iniciales, MenuDelTrabajo, PELIGRO, Titulo } from "./piezas"
import { ENTREGA_FINAL, rutaDeInicio } from "./rutas"
import { nombreDeValor, VALORES } from "./valores"

/** Hace un cambio y muestra lo que devolvió el servidor; un rechazo vuelve a pedir la evaluación. */
type Hacer = (operacion: (signal?: AbortSignal) => Promise<Final>, alTerminar?: () => void) => void

interface Parametros {
  trabajoId: string
  comisionId: string
  grupoId: string
}

/** «Entrega final»: el material del grupo, el oral de cada estudiante y su nota (`RF-32`, `RF-33`). */
export function FinalTrabajoPractico() {
  const { trabajoId, comisionId, grupoId } = useParams<Partial<Parametros> & Record<string, string>>()
  if (!trabajoId || !comisionId || !grupoId) return null
  return <EntregaFinal key={grupoId} {...{ trabajoId, comisionId, grupoId }} />
}

function EntregaFinal({ trabajoId, comisionId, grupoId }: Parametros) {
  const { datos: final, error, actualizar, recargar } = useConsulta(
    useCallback((signal: AbortSignal) => obtenerFinal(grupoId, signal), [grupoId]),
  )
  const { datos: abierta, error: errorDelTrabajo } = useConsulta(
    useCallback(
      async (signal: AbortSignal) => {
        const { aplicaciones } = await obtenerTrabajo(trabajoId, signal)
        return aplicaciones.some((una) => una.comision_id === comisionId && una.abierta)
      },
      [trabajoId, comisionId],
    ),
  )
  const { ejecutar, ocupado, error: rechazo, limpiarError } = useAccion()
  const hacer: Hacer = (operacion, alTerminar) =>
    void ejecutar(
      (signal) =>
        operacion(signal).catch((motivo: unknown) => {
          recargar()
          throw motivo
        }),
      (nueva) => {
        actualizar(nueva)
        alTerminar?.()
      },
    )
  const fallo = error ?? errorDelTrabajo

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: rutaDeInicio(comisionId) },
          { label: "Entrega final", to: rutaDeInicio(comisionId, ENTREGA_FINAL) },
          { label: final?.grupo_nombre ?? "Grupo" },
        ]}
      />
      <MenuDelTrabajo trabajoId={trabajoId} comisionId={comisionId} actual="evaluar" />
      {fallo !== null && (
        <AvisoDeError
          mensaje={fallo instanceof ApiError ? fallo.message : "No se pudo cargar la entrega final."}
        />
      )}
      {!final && fallo === null && <p className="text-sm text-muted-foreground">Cargando…</p>}
      {final && (
        <ConLaFinal
          final={final}
          comisionCerrada={abierta === false}
          mia={final.me_toca && abierta === true}
          {...{ hacer, ocupado, rechazo, limpiarError }}
        />
      )}
    </div>
  )
}

interface Estado {
  hacer: Hacer
  ocupado: boolean
  rechazo: string | null
  limpiarError: () => void
}

/** `mia`: la puede cerrar o reabrir quien mira. Mientras está cerrada no se carga nada. */
function ConLaFinal({
  final,
  comisionCerrada,
  mia,
  ...estado
}: { final: Final; comisionCerrada: boolean; mia: boolean } & Estado) {
  const { hacer, ocupado, rechazo } = estado
  const [abierto, setAbierto] = useState<string | null>(null)
  const [dialogo, setDialogo] = useState(false)
  const editable = mia && final.estado !== "cerrada"

  return (
    <>
      <h1 className="text-[21px] font-semibold">{final.grupo_nombre}</h1>
      <p className="text-[13px] text-muted-foreground">Oral de cada estudiante y material del grupo</p>
      {comisionCerrada && (
        <Aviso icono={Lock}>La comisión está cerrada: la entrega final queda solo para consultar.</Aviso>
      )}
      {final.estado === "cerrada" && (
        <Aviso tono="verde" icono={Lock}>
          Nota final cerrada por {final.cerrada_por}. Cada estudiante ya ve la suya.
        </Aviso>
      )}
      {final.estado === "reabierta" && (
        <Aviso icono={RotateCcw}>Reabierta: los estudiantes ven «En revisión».</Aviso>
      )}
      <Titulo>
        <Package aria-hidden="true" className="size-5" />
        Material del grupo
      </Titulo>
      <Card className="p-3.5">
        <BotonesDeValor
          etiqueta="Material del grupo"
          elegido={final.material}
          deshabilitado={!editable || ocupado}
          onElegir={(valor) => hacer((signal) => evaluarMaterial(final.grupo_id, valor, signal))}
        />
      </Card>
      <Titulo>
        <Mic aria-hidden="true" className="size-5" />
        Oral, por estudiante
      </Titulo>
      {!dialogo && <AvisoDeError mensaje={rechazo} />}
      <ul className="flex flex-col gap-2.5">
        {final.estudiantes.map((estudiante) => (
          <Estudiante
            key={estudiante.id}
            estudiante={estudiante}
            final={final}
            editable={editable}
            abierto={abierto === estudiante.id}
            onAbrir={(abrir) => setAbierto(abrir ? estudiante.id : null)}
            onDialogo={setDialogo}
            {...estado}
          />
        ))}
      </ul>
      <Historial
        cambios={final.historial.map((cambio) => ({ ...cambio, texto: describirCambio(cambio) }))}
      />
      {mia && <CerrarOReabrir final={final} onDialogo={setDialogo} {...estado} />}
    </>
  )
}

const NOTAS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

function Estudiante({
  estudiante,
  final,
  editable,
  abierto,
  onAbrir,
  onDialogo,
  hacer,
  ocupado,
  rechazo,
  limpiarError,
}: {
  estudiante: FinalDeEstudiante
  final: Final
  editable: boolean
  abierto: boolean
  onAbrir: (abrir: boolean) => void
  onDialogo: (abierto: boolean) => void
} & Estado) {
  const { id, nombre, ausente, mi_oral } = estudiante
  const [confirmando, setConfirmando] = useState(false)
  const preguntar = useCallback(
    (abrir: boolean) => {
      setConfirmando(abrir)
      onDialogo(abrir)
      limpiarError()
    },
    [onDialogo, limpiarError],
  )
  const ocultar = useCallback(() => preguntar(false), [preguntar])

  return (
    <li>
      <Card className="gap-0 p-3.5">
        <div className="flex items-center gap-3">
          <Iniciales nombre={nombre} />
          <div className="min-w-0 flex-1">
            <b className="font-semibold">{nombre}</b>
            <p className="text-[13px] text-muted-foreground">{describirOral(estudiante)}</p>
          </div>
          {editable && (
            <Button
              type="button"
              variant="outline"
              className="h-11 flex-none"
              aria-expanded={abierto}
              aria-label={`${abierto ? "Listo" : mi_oral || ausente ? "Cambiar" : "Poner nota"}, ${nombre}`}
              onClick={() => onAbrir(!abierto)}
            >
              {abierto ? "Listo" : mi_oral || ausente ? "Cambiar" : "Poner nota"}
            </Button>
          )}
        </div>
        {editable && abierto && (
          <div>
            {!ausente && (
              <div
                role="group"
                aria-label={`Nota oral de ${nombre}`}
                className="my-2.5 grid grid-cols-5 gap-[7px]"
              >
                {NOTAS.map((nota) => (
                  <button
                    key={nota}
                    type="button"
                    aria-pressed={mi_oral === nota}
                    disabled={ocupado}
                    onClick={() => hacer((signal) => ponerOral(final.grupo_id, id, nota, signal))}
                    className={cn(
                      "min-h-[52px] touch-manipulation rounded-lg border-[1.5px] text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
                      mi_oral === nota
                        ? "border-[#1d75b5] bg-[#1d75b5] font-bold text-white"
                        : "border-[#c6ced5] bg-card font-medium",
                    )}
                  >
                    {nota}
                  </button>
                ))}
              </div>
            )}
            <Button
              type="button"
              variant="outline"
              className={cn("mt-2 h-11", !ausente && PELIGRO)}
              disabled={ocupado}
              onClick={() =>
                ausente
                  ? hacer((signal) => marcarAusencia(final.grupo_id, id, false, signal))
                  : preguntar(true)
              }
            >
              {ausente ? <UserCheck aria-hidden="true" /> : <UserX aria-hidden="true" />}
              {ausente ? "Sí se presentó" : "No se presentó al oral"}
            </Button>
          </div>
        )}
        <div className="mt-3 border-t border-border pt-2.5">
          <NotaDelEstudiante estudiante={estudiante} meToca={final.me_toca} />
        </div>
      </Card>
      {confirmando && !ausente && (
        <ConfirmarModal
          titulo={`¿${nombre} no se presentó al oral?`}
          etiquetaConfirmar="Marcar ausente"
          variante="peligro"
          ocupado={ocupado}
          botonesGrandes
          onConfirmar={() =>
            hacer(
              (signal) => marcarAusencia(final.grupo_id, id, true, signal),
              () => {
                ocultar()
                onAbrir(false)
              },
            )
          }
          onCancelar={ocultar}
        >
          Su nota final queda en <b>4, Insuficiente</b>, sin importar las entregas ni el material. Se puede
          deshacer antes de cerrar.
          <AvisoDeError mensaje={rechazo} />
        </ConfirmarModal>
      )}
    </li>
  )
}

/** Lo que puso cada docente, o quiénes ya pusieron la suya si todavía no se puede ver. */
function describirOral({ ausente, mi_oral, otros_orales }: FinalDeEstudiante) {
  if (ausente) return "Ausente al oral"
  const vistos = otros_orales
    .filter(({ nota }) => nota !== null)
    .map(({ nombre, nota }) => `${nombreDePila(nombre)}: ${nota}`)
  const partes = mi_oral ? [`Tu nota: ${mi_oral}`, ...vistos] : vistos
  if (partes.length > 0) return partes.join(" · ")
  if (otros_orales.length === 0) return "Sin nota oral"
  const quienes = enLista(otros_orales.map(({ nombre }) => ({ nombre: nombreDePila(nombre) })))
  return `${quienes} ya ${otros_orales.length > 1 ? "pusieron" : "puso"} su nota`
}

function NotaDelEstudiante({
  estudiante: { falta, nota, nota_oculta, ausente },
  meToca,
}: {
  estudiante: FinalDeEstudiante
  meToca: boolean
}) {
  const gris = "flex gap-1.5 text-[13px] text-muted-foreground"
  if (nota_oculta)
    return (
      <p className={gris}>
        <Eye aria-hidden="true" className="mt-px size-4 flex-none" />
        {meToca
          ? "Vas a ver el cálculo cuando pongas tu nota, o al cerrar."
          : "Vas a ver la nota cuando la cierren."}
      </p>
    )
  if (!nota)
    return (
      <p className={gris}>
        <Clock aria-hidden="true" className="mt-px size-4 flex-none" />
        <span>Nota final pendiente: falta {enLista(falta.map((nombre) => ({ nombre })))}.</span>
      </p>
    )
  const { nombre, suave } = VALORES[nota.nivel]
  return (
    <>
      <div className="flex items-center justify-between gap-2.5">
        {ausente ? (
          <span className="text-[13px] text-muted-foreground">
            Ausente al oral: no cuentan las entregas ni el material.
          </span>
        ) : (
          <b>Nota final</b>
        )}
        <span className={cn("flex-none rounded-[7px] px-3 py-1.5 text-sm font-semibold", suave)}>
          {nota.valor} · {nombre}
        </span>
      </div>
      {nota.calculo && <CalculoDeLaNota calculo={nota.calculo} />}
    </>
  )
}

function describirCambio({ hecho, estudiante, anterior, nuevo }: CambioFinal) {
  const antes = anterior && ` (era ${nombreDeValor(anterior)})`
  switch (hecho) {
    case "material_evaluado":
      return `calificó el material: ${nombreDeValor(nuevo)}${antes}`
    case "oral_puesto":
      return `puso ${nuevo} en el oral de ${estudiante}${antes}`
    case "ausencia_marcada":
      return `marcó ausente a ${estudiante}`
    case "ausencia_quitada":
      return `quitó la ausencia de ${estudiante}`
    case "estudiante_recibido":
      return `pasó a ${estudiante} a este grupo, con su oral`
    case "nota_guardada":
      return `cerró la nota de ${estudiante} con ${nuevo}${antes}`
    case "final_cerrada":
      return "cerró la nota final"
    case "final_reabierta":
      return "reabrió la nota final"
  }
}

function CerrarOReabrir({
  final,
  onDialogo,
  hacer,
  ocupado,
  rechazo,
  limpiarError,
}: { final: Final; onDialogo: (abierto: boolean) => void } & Estado) {
  const { grupo_id, grupo_nombre, estudiantes } = final
  const cerrada = final.estado === "cerrada"
  const pendientes = estudiantes.filter(({ falta }) => falta.length > 0)
  const [dialogo, setDialogo] = useState<"cerrar" | "reabrir" | null>(null)
  const mostrar = useCallback(
    (cual: "cerrar" | "reabrir" | null) => {
      setDialogo(cual)
      onDialogo(cual !== null)
      limpiarError()
    },
    [onDialogo, limpiarError],
  )
  const ocultar = useCallback(() => mostrar(null), [mostrar])
  const vistas = Object.fromEntries(
    estudiantes.flatMap(({ id, nota }) => (nota ? [[id, nota.valor]] : [])),
  )

  return (
    <>
      {cerrada ? (
        <Button
          type="button"
          variant="outline"
          className={BOTON_DE_BLOQUE}
          onClick={() => mostrar("reabrir")}
        >
          <RotateCcw aria-hidden="true" />
          Reabrir la nota final
        </Button>
      ) : (
        <>
          {pendientes.length > 0 && (
            <p className="mt-3 text-[13px] text-muted-foreground">
              Para cerrar falta completar a {enLista(pendientes)}.
            </p>
          )}
          <Button
            type="button"
            className={BOTON_DE_BLOQUE}
            disabled={pendientes.length > 0}
            onClick={() => mostrar("cerrar")}
          >
            <Lock aria-hidden="true" />
            Cerrar y mostrar a los estudiantes
          </Button>
        </>
      )}
      {dialogo === "cerrar" && !cerrada && (
        <ConfirmarModal
          titulo={`¿Cerrar la nota final de ${grupo_nombre}?`}
          etiquetaConfirmar="Cerrar y mostrar"
          ocupado={ocupado}
          confirmarDeshabilitado={pendientes.length > 0}
          botonesGrandes
          onConfirmar={() => hacer((signal) => cerrarFinal(grupo_id, vistas, signal), ocultar)}
          onCancelar={ocultar}
        >
          <p>Cada estudiante va a ver la suya:</p>
          <ul className="my-2 list-disc pl-5">
            {estudiantes.map(({ id, nombre, nota }) => (
              <li key={id}>
                {nombre}:{" "}
                {nota ? (
                  <>
                    <b>{nota.valor}</b>, {VALORES[nota.nivel].nombre}
                  </>
                ) : (
                  "la vas a ver al cerrar"
                )}
              </li>
            ))}
          </ul>
          <p>Si hace falta corregir, se puede reabrir.</p>
          <AvisoDeError mensaje={rechazo} />
        </ConfirmarModal>
      )}
      {dialogo === "reabrir" && cerrada && (
        <ConfirmarModal
          titulo="¿Reabrir la nota final?"
          etiquetaConfirmar="Reabrir"
          ocupado={ocupado}
          botonesGrandes
          onConfirmar={() => hacer((signal) => reabrirFinal(grupo_id, signal), ocultar)}
          onCancelar={ocultar}
        >
          Los estudiantes ven «En revisión» hasta que la cierres de nuevo.
          <AvisoDeError mensaje={rechazo} />
        </ConfirmarModal>
      )}
    </>
  )
}
