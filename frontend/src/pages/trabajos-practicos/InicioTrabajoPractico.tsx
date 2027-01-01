import { Ban, Copy, GraduationCap, ListChecks, Lock, Plus } from "lucide-react"
import { useCallback, useState, type ReactNode } from "react"
import { Link, useLocation, useNavigate, useSearchParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select } from "@/components/ui/select"
import type { GrupoDelTablero } from "@/lib/evaluaciones-api"
import { obtenerTableroFinal } from "@/lib/final-api"
import {
  copiarTrabajo,
  definirTrabajo,
  listarComisionesDelDocente,
  listarTrabajosDeComision,
  listarTrabajosDeMateria,
  obtenerTrabajo,
  type ComisionDelDocente,
  type Entrega,
  type TrabajoPractico,
} from "@/lib/trabajos-practicos-api"
import { useAccion } from "@/lib/use-accion"
import { useConsulta } from "@/lib/use-consulta"
import { cn } from "@/lib/utils"

import { ElegirModal } from "./ElegirModal"
import {
  describirEstado,
  describirEstadoFinal,
  elegirEntrega,
  listaParaCerrar,
  porEvaluar,
  type EntregaElegida,
} from "./entregas-por-evaluar"
import { ListaDeGrupos } from "./ListaDeGrupos"
import {
  Aviso,
  AvisoDeError,
  BOTON_DE_BLOQUE,
  CAMPO,
  MenuDelTrabajo,
  Redondel,
} from "./piezas"
import {
  ENTREGA_FINAL,
  rutaDeEvaluar,
  rutaDeFinal,
  rutaDeGrupos,
  rutaDeInicio,
  rutaDeRevisar,
  rutaDeRubricas,
} from "./rutas"
import { escribirNota } from "./valores"

const ENLACE = "font-semibold text-primary underline underline-offset-2"

/**
 * Entrada a los trabajos prácticos del Docente: elige la comisión y, según tenga o no un trabajo, muestra lo
 * que hay para evaluar o deja definir o copiar uno.
 */
export function InicioTrabajoPractico() {
  const [parametros, setParametros] = useSearchParams()
  const { datos: comisiones, error } = useConsulta(listarComisionesDelDocente)
  const comision =
    comisiones?.find((una) => una.id === parametros.get("comision")) ?? comisiones?.[0] ?? null

  if (comision)
    return (
      <InicioDeLaComision comision={comision} entregaPedida={parametros.get("entrega")}>
        <Select
          aria-label="Comisión"
          className={CAMPO}
          value={comision.id}
          onChange={(e) => setParametros({ comision: e.target.value }, { replace: true })}
        >
          {comisiones?.map((una) => (
            <option key={una.id} value={una.id}>
              {una.materiaNombre} · {una.horario}
              {una.cerrada ? " (cerrada)" : ""}
            </option>
          ))}
        </Select>
      </InicioDeLaComision>
    )
  return (
    <div>
      <Breadcrumb grande items={[{ label: "Trabajos prácticos" }]} />
      {error !== null && <AvisoDeError mensaje="No se pudieron cargar tus comisiones." />}
      {comisiones === null && error === null && (
        <p className="text-sm text-muted-foreground">Cargando…</p>
      )}
      {comisiones?.length === 0 && (
        <Aviso tono="gris">Todavía no tenés comisiones asignadas. Las asigna el administrador.</Aviso>
      )}
    </div>
  )
}

/** `children` es el selector de comisión, que va entre la ruta y el menú. */
function InicioDeLaComision({
  comision,
  entregaPedida,
  children,
}: {
  comision: ComisionDelDocente
  entregaPedida: string | null
  children: ReactNode
}) {
  const aviso = (useLocation().state as { aviso?: string } | null)?.aviso
  const { datos, error } = useConsulta(
    useCallback(
      async (signal: AbortSignal) => {
        const [resumen] = await listarTrabajosDeComision(comision.id, signal)
        return { trabajo: resumen ? await obtenerTrabajo(resumen.id, signal) : null }
      },
      [comision.id],
    ),
  )
  const trabajo = datos?.trabajo
  const enFinal = entregaPedida === ENTREGA_FINAL
  const { datos: vista, error: errorDelTablero } = useConsulta(
    useCallback(
      (signal: AbortSignal) =>
        trabajo && trabajo.entregas.length > 0 && !enFinal
          ? elegirEntrega(trabajo, comision.id, entregaPedida, signal)
          : null,
      [trabajo, comision.id, entregaPedida, enFinal],
    ),
  )
  const fallo = error !== null || errorDelTablero !== null
  const titulo = enFinal && trabajo ? "Entrega final" : vista?.entrega.nombre

  return (
    <div>
      <Breadcrumb
        grande
        items={
          titulo
            ? [
                { label: "Trabajos prácticos", to: rutaDeInicio(comision.id) },
                { label: titulo },
              ]
            : [{ label: "Trabajos prácticos" }]
        }
      />
      {children}
      {trabajo && (
        <MenuDelTrabajo trabajoId={trabajo.id} comisionId={comision.id} actual="evaluar" />
      )}
      {aviso && (
        <Aviso tono="verde" role="status">
          {aviso}
        </Aviso>
      )}
      {fallo && <AvisoDeError mensaje="No se pudo cargar el trabajo práctico." />}
      {datos && !trabajo && <SinTrabajo comision={comision} />}
      {trabajo?.entregas.length === 0 && (
        <Aviso tono="gris" icono={ListChecks}>
          «{trabajo.nombre}» todavía no tiene entregas.{" "}
          <Link className={ENLACE} to={rutaDeRubricas(trabajo.id, comision.id)}>
            Agregá la primera en Rúbricas
          </Link>
          .
        </Aviso>
      )}
      {trabajo && trabajo.entregas.length > 0 && !fallo && (
        <>
          {comision.cerrada && (
            <Aviso icono={Lock}>
              La comisión está cerrada: el trabajo práctico queda solo para consultar.
            </Aviso>
          )}
          <PestanasDeEntregas
            entregas={trabajo.entregas}
            comisionId={comision.id}
            actual={vista?.entrega.id ?? entregaPedida}
          />
          {enFinal ? (
            <GruposDeLaFinal trabajo={trabajo} comision={comision} />
          ) : vista ? (
            <GruposDeLaEntrega trabajo={trabajo} comision={comision} {...vista} />
          ) : (
            <p className="text-sm text-muted-foreground">Cargando…</p>
          )}
        </>
      )}
      {!datos && !fallo && <p className="mt-4 text-sm text-muted-foreground">Cargando…</p>}
    </div>
  )
}

function PestanasDeEntregas({
  entregas,
  comisionId,
  actual,
}: {
  entregas: Entrega[]
  comisionId: string
  actual: string | null
}) {
  const pestana = (id: string, contenido: ReactNode) => (
    <Link
      key={id}
      replace
      to={rutaDeInicio(comisionId, id)}
      aria-current={id === actual ? "page" : undefined}
      className={cn(
        "inline-flex min-h-11 flex-none items-center gap-1.5 rounded-full border px-3.5 text-sm",
        id === actual
          ? "border-primary bg-primary font-semibold text-primary-foreground"
          : "border-[#c6ced5] bg-card hover:bg-muted",
      )}
    >
      {contenido}
    </Link>
  )
  return (
    <nav aria-label="Entregas" className="-mx-6 mb-3.5 flex gap-1.5 overflow-x-auto px-6 py-0.5">
      {entregas.map(({ id, nombre }, indice) => pestana(id, `${indice + 1}. ${nombre}`))}
      {pestana(
        ENTREGA_FINAL,
        <>
          <GraduationCap aria-hidden="true" className="size-4" />
          Entrega final
        </>,
      )}
    </nav>
  )
}

/** Lo que hay para evaluar en una entrega (`RF-30`). */
function GruposDeLaEntrega({
  trabajo,
  comision,
  entrega,
  tablero,
}: { trabajo: TrabajoPractico; comision: ComisionDelDocente } & EntregaElegida) {
  // Lo que le falta evaluar abre «Evaluar»; todo lo demás, y una comisión cerrada, abre «Revisar».
  const destinoDe = (grupo: GrupoDelTablero) =>
    (porEvaluar(grupo) && !comision.cerrada ? rutaDeEvaluar : rutaDeRevisar)(
      trabajo.id,
      comision.id,
      grupo.id,
      entrega.id,
    )
  return (
    <>
      <h1 className="text-[21px] font-semibold">{entrega.nombre}</h1>
      {tablero ? (
        <ListaDeGrupos
          grupos={tablero.grupos.map((grupo) => ({
            ...grupo,
            estado: describirEstado(grupo, entrega.criterios.length),
            hecho: !porEvaluar(grupo),
            cerrado: grupo.estado === "cerrada",
            listo: listaParaCerrar(grupo),
            empezado: grupo.estado === "a_medias",
            nota: grupo.nota && escribirNota(grupo.nota.valor),
            destino: destinoDe(grupo),
          }))}
          avance={(hechos, total) =>
            hechos === total
              ? "Evaluaste a todos tus grupos"
              : `Evaluaste ${hechos} de ${total} grupos`
          }
          soloConsulta={comision.cerrada}
          armar={rutaDeGrupos(trabajo.id, comision.id)}
        />
      ) : (
        <Aviso icono={Ban}>
          Esta entrega está anulada en esta comisión: no cuenta para la nota. Lo que ya se evaluó se
          conserva.
        </Aviso>
      )}
    </>
  )
}

/** La entrega final: a qué grupos les faltan notas y cuáles se pueden cerrar (`RF-32`). */
function GruposDeLaFinal({
  trabajo,
  comision,
}: {
  trabajo: TrabajoPractico
  comision: ComisionDelDocente
}) {
  const { datos: grupos, error } = useConsulta(
    useCallback(
      (signal: AbortSignal) => obtenerTableroFinal(trabajo.id, comision.id, signal),
      [trabajo.id, comision.id],
    ),
  )
  return (
    <>
      <h1 className="text-[21px] font-semibold">Entrega final</h1>
      {error !== null && <AvisoDeError mensaje="No se pudo cargar la entrega final." />}
      {!grupos && error === null && <p className="text-sm text-muted-foreground">Cargando…</p>}
      {grupos && (
        <ListaDeGrupos
          grupos={grupos.map((grupo) => ({
            ...grupo,
            estado: describirEstadoFinal(grupo),
            hecho: grupo.pendientes === 0,
            cerrado: grupo.estado === "cerrada",
            listo: grupo.me_toca && grupo.pendientes === 0 && grupo.estado !== "cerrada",
            destino: rutaDeFinal(trabajo.id, comision.id, grupo.id),
          }))}
          avance={(hechos, total) =>
            hechos === total
              ? "Tus grupos tienen todas las notas"
              : `Con todas las notas ${hechos} de ${total} grupos`
          }
          soloConsulta={comision.cerrada}
          armar={rutaDeGrupos(trabajo.id, comision.id)}
        />
      )}
    </>
  )
}

function SinTrabajo({ comision }: { comision: ComisionDelDocente }) {
  const navigate = useNavigate()
  const [dialogo, setDialogo] = useState<"definir" | "copiar" | null>(null)
  const abrir = (trabajo: TrabajoPractico) => navigate(rutaDeRubricas(trabajo.id, comision.id))
  const cerrar = useCallback(() => setDialogo(null), [])

  return (
    <Card className="mt-4 px-4 py-7 text-center">
      <Redondel tono="azul" className="mb-3 size-15 [&_svg]:size-7">
        <ListChecks />
      </Redondel>
      <h1 className="text-xl font-semibold">Esta comisión no tiene un trabajo práctico</h1>
      {comision.cerrada ? (
        <Aviso tono="gris" icono={Lock} className="text-left">
          La comisión está cerrada: no se puede definir uno.
        </Aviso>
      ) : (
        <>
          <p className="mt-1 text-[13px] text-muted-foreground">
            Definilo desde cero o copiá uno que ya usaste, con sus entregas y rúbricas.
          </p>
          <Button type="button" className={BOTON_DE_BLOQUE} onClick={() => setDialogo("definir")}>
            <Plus aria-hidden="true" />
            Definir trabajo práctico
          </Button>
          <Button
            type="button"
            variant="outline"
            className={BOTON_DE_BLOQUE}
            onClick={() => setDialogo("copiar")}
          >
            <Copy aria-hidden="true" />
            Copiar uno anterior
          </Button>
        </>
      )}
      {dialogo === "definir" && (
        <DefinirModal comisionId={comision.id} onDefinido={abrir} onCancelar={cerrar} />
      )}
      {dialogo === "copiar" && (
        <CopiarAnteriorModal comision={comision} onCopiado={abrir} onCancelar={cerrar} />
      )}
    </Card>
  )
}

function DefinirModal({
  comisionId,
  onDefinido,
  onCancelar,
}: {
  comisionId: string
  onDefinido: (trabajo: TrabajoPractico) => void
  onCancelar: () => void
}) {
  const [nombre, setNombre] = useState("")
  const { ejecutar, ocupado, error } = useAccion()
  const listo = nombre.trim() !== ""
  const definir = () => ejecutar((signal) => definirTrabajo(comisionId, nombre, signal), onDefinido)

  return (
    <ConfirmarModal
      titulo="Definir trabajo práctico"
      etiquetaConfirmar="Definir"
      ocupado={ocupado}
      confirmarDeshabilitado={!listo}
      botonesGrandes
      onConfirmar={() => void definir()}
      onCancelar={onCancelar}
    >
      <form
        className="flex flex-col gap-1.5 text-left"
        onSubmit={(evento) => {
          evento.preventDefault()
          if (listo && !ocupado) void definir()
        }}
      >
        <Label htmlFor="tp-nombre-nuevo">Nombre del trabajo práctico</Label>
        <Input
          id="tp-nombre-nuevo"
          className={CAMPO}
          maxLength={200}
          value={nombre}
          onChange={(e) => setNombre(e.target.value)}
        />
      </form>
      <AvisoDeError mensaje={error} />
    </ConfirmarModal>
  )
}

function CopiarAnteriorModal({
  comision,
  onCopiado,
  onCancelar,
}: {
  comision: ComisionDelDocente
  onCopiado: (trabajo: TrabajoPractico) => void
  onCancelar: () => void
}) {
  const { datos: trabajos, error: errorDeCarga } = useConsulta(
    useCallback(
      (signal: AbortSignal) => listarTrabajosDeMateria(comision.materiaId, signal),
      [comision.materiaId],
    ),
  )
  const { ejecutar, ocupado, error } = useAccion()

  return (
    <div className="text-left">
      <ElegirModal
        titulo="Copiar uno anterior"
        explicacion="Se copian las entregas, las rúbricas y los pesos. El original no cambia."
        opciones={
          trabajos?.map((trabajo) => ({
            id: trabajo.id,
            titulo: trabajo.nombre,
            detalle: `${trabajo.cantidad_entregas} ${trabajo.cantidad_entregas === 1 ? "entrega" : "entregas"}`,
          })) ?? null
        }
        sinOpciones={`Todavía no hay trabajos prácticos en ${comision.materiaNombre}.`}
        etiquetaConfirmar="Copiar"
        ocupado={ocupado}
        error={errorDeCarga !== null ? "No se pudieron cargar los trabajos." : error}
        onElegir={(id) =>
          void ejecutar((signal) => copiarTrabajo(id, comision.id, signal), onCopiado)
        }
        onCancelar={onCancelar}
      />
    </div>
  )
}
