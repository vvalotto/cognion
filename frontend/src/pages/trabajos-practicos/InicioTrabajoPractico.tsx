import {
  Ban,
  ChevronRight,
  Copy,
  ListChecks,
  Lock,
  LockOpen,
  Pencil,
  Play,
  Plus,
  Users,
} from "lucide-react"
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
  elegirEntrega,
  listaParaCerrar,
  porEvaluar,
  type EntregaElegida,
  type EstadoDescripto,
} from "./entregas-por-evaluar"
import { enLista } from "./nombres"
import {
  Aviso,
  AvisoDeError,
  BarraDeAvance,
  BOTON_DE_BLOQUE,
  CAMPO,
  MenuDelTrabajo,
  Pila,
  Redondel,
  Titulo,
} from "./piezas"
import {
  rutaDeEvaluar,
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
  const { datos: vista, error: errorDelTablero } = useConsulta(
    useCallback(
      (signal: AbortSignal) =>
        trabajo && trabajo.entregas.length > 0
          ? elegirEntrega(trabajo, comision.id, entregaPedida, signal)
          : null,
      [trabajo, comision.id, entregaPedida],
    ),
  )
  const fallo = error !== null || errorDelTablero !== null

  return (
    <div>
      <Breadcrumb
        grande
        items={
          vista
            ? [
                { label: "Trabajos prácticos", to: rutaDeInicio(comision.id) },
                { label: vista.entrega.nombre },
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
          {vista ? (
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
  return (
    <nav aria-label="Entregas" className="-mx-6 mb-3.5 flex gap-1.5 overflow-x-auto px-6 py-0.5">
      {entregas.map(({ id, nombre }, indice) => (
        <Link
          key={id}
          replace
          to={rutaDeInicio(comisionId, id)}
          aria-current={id === actual ? "page" : undefined}
          className={cn(
            "inline-flex min-h-11 flex-none items-center rounded-full border px-3.5 text-sm",
            id === actual
              ? "border-primary bg-primary font-semibold text-primary-foreground"
              : "border-[#c6ced5] bg-card hover:bg-muted",
          )}
        >
          {indice + 1}. {nombre}
        </Link>
      ))}
    </nav>
  )
}

/** Primero lo que falta evaluar y al final lo cerrado. */
const orden = (grupo: GrupoDelTablero) =>
  porEvaluar(grupo) ? 0 : grupo.estado === "cerrada" ? 2 : 1

/** Lo que hay para evaluar en una entrega: el avance, el próximo grupo y los demás (`RF-30`). */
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
  const tarjeta = (grupo: GrupoDelTablero) => (
    <TarjetaDeGrupo
      key={grupo.id}
      grupo={grupo}
      estado={describirEstado(grupo, entrega.criterios.length)}
      destino={destinoDe(grupo)}
    />
  )
  const mios = tablero?.grupos.filter(({ me_toca }) => me_toca) ?? []
  const ajenos = tablero?.grupos.filter(({ me_toca }) => !me_toca) ?? []
  const evaluados = mios.filter((grupo) => !porEvaluar(grupo)).length
  const sigue = comision.cerrada
    ? undefined
    : (mios.find(porEvaluar) ?? mios.find(listaParaCerrar))
  const resto = mios
    .filter((grupo) => grupo !== sigue)
    .sort((uno, otro) => orden(uno) - orden(otro))

  return (
    <>
      <h1 className="text-[21px] font-semibold">{entrega.nombre}</h1>
      {!tablero && (
        <Aviso icono={Ban}>
          Esta entrega está anulada en esta comisión: no cuenta para la nota. Lo que ya se evaluó se
          conserva.
        </Aviso>
      )}
      {tablero?.grupos.length === 0 && (
        <Aviso tono="gris" icono={Users}>
          Todavía no hay grupos armados.{" "}
          <Link className={ENLACE} to={rutaDeGrupos(trabajo.id, comision.id)}>
            Armalos en Grupos
          </Link>
          .
        </Aviso>
      )}
      {ajenos.length > 0 && mios.length === 0 && (
        <p className="mb-3.5 text-sm text-muted-foreground">
          No tenés grupos asignados en esta entrega.
        </p>
      )}
      {mios.length > 0 && (
        <>
          <p className="my-1.5 flex justify-between gap-2.5 text-[13px] text-muted-foreground">
            <span>
              {evaluados === mios.length
                ? "Evaluaste a todos tus grupos"
                : `Evaluaste ${evaluados} de ${mios.length} grupos`}
            </span>
            <span>{Math.round((evaluados / mios.length) * 100)} %</span>
          </p>
          <BarraDeAvance hechos={evaluados} total={mios.length} />
        </>
      )}
      {sigue && (
        <Sigue
          grupo={sigue}
          estado={describirEstado(sigue, entrega.criterios.length).texto}
          destino={destinoDe(sigue)}
        />
      )}
      {resto.length > 0 && (
        <>
          <Titulo>{sigue ? "Tus otros grupos" : "Tus grupos"}</Titulo>
          <ul className="flex flex-col gap-2.5">{resto.map(tarjeta)}</ul>
        </>
      )}
      {ajenos.length > 0 && (
        <Card className="mt-2.5 p-0">
          <details>
            <summary className="flex min-h-[52px] cursor-pointer items-center gap-1.5 px-3.5 text-sm font-semibold">
              <Users aria-hidden="true" className="size-4" />
              Grupos de otros docentes ({ajenos.length})
            </summary>
            <ul className="flex flex-col gap-2.5 px-3.5 pb-3.5">{ajenos.map(tarjeta)}</ul>
          </details>
        </Card>
      )}
    </>
  )
}

/** El próximo grupo a evaluar o a cerrar, destacado. */
function Sigue({
  grupo,
  estado,
  destino,
}: {
  grupo: GrupoDelTablero
  estado: string
  destino: string
}) {
  const empezado = grupo.estado === "a_medias"
  const [Icono, accion] = !porEvaluar(grupo)
    ? [LockOpen, "Revisar y cerrar"]
    : empezado
      ? [Pencil, "Seguir evaluando"]
      : [Play, "Evaluar"]
  return (
    <section
      aria-label="Sigue"
      className="my-3.5 rounded-[14px] bg-[#145683] p-4 text-white [&_p]:text-[13px] [&_p]:text-[#d6e7f3]"
    >
      <div className="flex items-center gap-3">
        <div className="min-w-0 flex-1">
          <p>Sigue{empezado && ` · ${estado}`}</p>
          <h2 className="my-0.5 text-[22px] font-bold">{grupo.nombre}</h2>
          <p>{enLista(grupo.integrantes)}</p>
        </div>
        <Pila personas={grupo.integrantes} />
      </div>
      <Link
        to={destino}
        className="mt-3 flex min-h-[46px] w-full items-center justify-center gap-2 rounded-lg bg-white text-[15px] font-semibold text-[#145683] hover:bg-[#e7f1f9]"
      >
        <Icono aria-hidden="true" className="size-5" />
        {accion}
      </Link>
    </section>
  )
}

function TarjetaDeGrupo({
  grupo,
  estado: { texto, tono, icono: Icono },
  destino,
}: {
  grupo: GrupoDelTablero
  estado: EstadoDescripto
  destino: string
}) {
  const contenido = (
    <Card className="flex min-h-16 items-center gap-3 p-3.5 hover:bg-muted">
      <Redondel tono={tono}>
        <Icono />
      </Redondel>
      <span className="min-w-0 flex-1">
        <b className="font-semibold">{grupo.nombre}</b>{" "}
        <span className="text-[13px] text-muted-foreground">· {texto}</span>
        <span className="block text-[13px] text-muted-foreground">{enLista(grupo.integrantes)}</span>
      </span>
      {grupo.nota && <b>{escribirNota(grupo.nota.valor)}</b>}
      <ChevronRight aria-hidden="true" className="size-4 flex-none" />
    </Card>
  )
  return (
    <li>
      <Link to={destino} className="block">
        {contenido}
      </Link>
    </li>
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
