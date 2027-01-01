import {
  Ban,
  CalendarPlus,
  ChevronRight,
  ClipboardCheck,
  Copy,
  GraduationCap,
  Lock,
  Mic,
  Package,
  Percent,
  Plus,
} from "lucide-react"
import { useCallback, useState, type ReactNode } from "react"
import { Link, useLocation, useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  aplicarAComision,
  cambiarTrabajo,
  copiarTrabajo,
  listarComisionesSinTrabajo,
  obtenerTrabajo,
  type Entrega,
  type Pesos,
  type TrabajoPractico,
} from "@/lib/trabajos-practicos-api"
import { useAccion } from "@/lib/use-accion"
import { useConsulta } from "@/lib/use-consulta"
import { cn } from "@/lib/utils"

import { ElegirModal } from "./ElegirModal"
import {
  Aviso,
  AvisoDeError,
  BOTON_DE_BLOQUE,
  CAMPO,
  MenuDelTrabajo,
  Redondel,
  type Tono,
} from "./piezas"
import { rutaDeRubricas } from "./rutas"

const PARTES = [
  { clave: "entregas", nombre: "Entregas", icono: ClipboardCheck, color: "bg-[#9cc4e4] text-[#0d3a5c]" },
  { clave: "oral", nombre: "Oral", icono: Mic, color: "bg-[#f0ddb3] text-[#5d3d08]" },
  { clave: "material", nombre: "Material", icono: Package, color: "bg-[#94cba9] text-[#123f24]" },
] as const satisfies { clave: keyof Pesos; nombre: string; icono: unknown; color: string }[]

/** «Entregas y rúbricas»: la cursada como línea de tiempo, los pesos y las comisiones (`RF-27`). */
export function RubricasTrabajoPractico() {
  const { trabajoId, comisionId } = useParams<{ trabajoId: string; comisionId: string }>()
  const aviso = (useLocation().state as { aviso?: string } | null)?.aviso
  const { datos: trabajo, error, actualizar } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (trabajoId ? obtenerTrabajo(trabajoId, signal) : null),
      [trabajoId],
    ),
  )
  if (!trabajoId || !comisionId) return null
  const editable = trabajo?.aplicaciones.some((aplicacion) => aplicacion.abierta) ?? false

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: `/trabajos-practicos?comision=${comisionId}` },
          { label: "Rúbricas" },
        ]}
      />
      <MenuDelTrabajo trabajoId={trabajoId} comisionId={comisionId} actual="rubricas" />
      <h1 className="text-[21px] font-semibold">Entregas y rúbricas</h1>
      {aviso && (
        <Aviso tono="verde" role="status">
          {aviso}
        </Aviso>
      )}
      {error !== null && <AvisoDeError mensaje="No se pudo cargar el trabajo práctico." />}
      {trabajo === null && error === null && (
        <p className="text-sm text-muted-foreground">Cargando…</p>
      )}
      {trabajo && (
        <>
          {!editable && (
            <Aviso tono="gris" icono={Lock}>
              Sus comisiones están cerradas: el trabajo práctico queda solo para consultar.
            </Aviso>
          )}
          <Nombre key={trabajo.nombre} trabajo={trabajo} editable={editable} onCambio={actualizar} />
          <Titulo>Recorrido de la cursada</Titulo>
          <Recorrido trabajo={trabajo} comisionId={comisionId} editable={editable} />
          <Titulo>
            <Percent aria-hidden="true" className="size-4" />
            Cuánto pesa cada parte
          </Titulo>
          <PesosDeLaNota
            key={JSON.stringify(trabajo.pesos)}
            trabajo={trabajo}
            editable={editable}
            onCambio={actualizar}
          />
          <Titulo>Dónde se usa</Titulo>
          <DondeSeUsa trabajo={trabajo} onCambio={actualizar} />
        </>
      )}
    </div>
  )
}

function Titulo({ children }: { children: ReactNode }) {
  return <h2 className="mt-6 mb-2.5 flex items-center gap-1.5 text-[15px] font-semibold">{children}</h2>
}

interface ParteProps {
  trabajo: TrabajoPractico
  editable: boolean
  onCambio: (trabajo: TrabajoPractico) => void
}

function Nombre({ trabajo, editable, onCambio }: ParteProps) {
  const [nombre, setNombre] = useState(trabajo.nombre)
  const { ejecutar, ocupado, error } = useAccion()

  return (
    <form
      className="mt-3 flex flex-col gap-1.5"
      onSubmit={(evento) => {
        evento.preventDefault()
        void ejecutar((signal) => cambiarTrabajo(trabajo.id, { nombre }, signal), onCambio)
      }}
    >
      <Label htmlFor="tp-nombre">Nombre del trabajo práctico</Label>
      <Input
        id="tp-nombre"
        className={CAMPO}
        maxLength={200}
        disabled={!editable}
        value={nombre}
        onChange={(e) => setNombre(e.target.value)}
      />
      {nombre !== trabajo.nombre && (
        <Button type="submit" className={BOTON_DE_BLOQUE} disabled={ocupado || !nombre.trim()}>
          Guardar nombre
        </Button>
      )}
      <AvisoDeError mensaje={error} />
    </form>
  )
}

/** Cómo se ve una entrega en el recorrido, según su estado en esta comisión. */
function aspecto(entrega: Entrega, anulada: boolean, posicion: number, editable: boolean) {
  if (anulada) return { tono: "rojo" as Tono, marca: <Ban />, estado: "anulada en esta comisión" }
  if (entrega.rubrica_fija) return { tono: "verde" as Tono, marca: <Lock />, estado: "rúbrica fija" }
  return {
    tono: "gris" as Tono,
    marca: posicion,
    estado: editable ? "se puede editar" : "solo para consultar",
  }
}

const TARJETA = "flex items-center justify-between gap-2.5 p-3.5"

function Recorrido({
  trabajo,
  comisionId,
  editable,
}: {
  trabajo: TrabajoPractico
  comisionId: string
  editable: boolean
}) {
  const anuladas =
    trabajo.aplicaciones.find((a) => a.comision_id === comisionId)?.entregas_anuladas ?? []
  const base = `/trabajos-practicos/${trabajo.id}/comisiones/${comisionId}/entregas`

  return (
    <ol>
      {trabajo.entregas.map((entrega, indice) => {
        const { tono, marca, estado } = aspecto(
          entrega,
          anuladas.includes(entrega.id),
          indice + 1,
          editable,
        )
        const cantidad = entrega.criterios.length
        return (
          <Parada key={entrega.id} tono={tono} marca={marca}>
            <Link to={`${base}/${entrega.id}`} className="block">
              <Card className={cn(TARJETA, "min-h-16 hover:bg-muted")}>
                <span className="min-w-0">
                  <b className="font-semibold">{entrega.nombre}</b>
                  <span className="block text-[13px] text-muted-foreground">
                    {cantidad} {cantidad === 1 ? "criterio" : "criterios"} · {estado}
                  </span>
                </span>
                <ChevronRight aria-hidden="true" className="size-4 flex-none" />
              </Card>
            </Link>
          </Parada>
        )
      })}
      {editable && (
        <Parada tono="azul" marca={<Plus />}>
          <Link to={`${base}/nueva`} className="block">
            <Card className={cn(TARJETA, "min-h-16 border-dashed hover:bg-muted")}>
              <b className="font-semibold">Agregar una entrega</b>
            </Card>
          </Link>
        </Parada>
      )}
      <Parada tono="azul" marca={<GraduationCap />} ultima>
        <Card className="p-3.5">
          <b className="font-semibold">Entrega final</b>
          <span className="block text-[13px] text-muted-foreground">
            Oral de cada estudiante y material del grupo
          </span>
        </Card>
      </Parada>
    </ol>
  )
}

function Parada({
  tono,
  marca,
  ultima = false,
  children,
}: {
  tono: Tono
  marca: ReactNode
  ultima?: boolean
  children: ReactNode
}) {
  return (
    <li className="relative pb-3.5 pl-[54px]">
      {!ultima && (
        <span aria-hidden="true" className="absolute top-5 -bottom-5 left-[19px] w-0.5 bg-border" />
      )}
      <Redondel tono={tono} className="absolute top-2.5 left-0">
        {marca}
      </Redondel>
      {children}
    </li>
  )
}

function PesosDeLaNota({ trabajo, editable, onCambio }: ParteProps) {
  const [textos, setTextos] = useState(() => ({
    entregas: String(trabajo.pesos.entregas),
    oral: String(trabajo.pesos.oral),
    material: String(trabajo.pesos.material),
  }))
  const { ejecutar, ocupado, error } = useAccion()
  const pesos: Pesos = {
    entregas: Number(textos.entregas),
    oral: Number(textos.oral),
    material: Number(textos.material),
  }
  const suma = pesos.entregas + pesos.oral + pesos.material
  const cambio = PARTES.some(({ clave }) => pesos[clave] !== trabajo.pesos[clave])

  return (
    <Card className="p-3.5">
      <form
        onSubmit={(evento) => {
          evento.preventDefault()
          void ejecutar((signal) => cambiarTrabajo(trabajo.id, { pesos }, signal), onCambio)
        }}
      >
        <div
          aria-hidden="true"
          className="flex h-[30px] overflow-hidden rounded-md bg-[#e9eef2] text-xs font-semibold"
        >
          {PARTES.map(({ clave, color }) => (
            <span
              key={clave}
              className={cn("flex items-center justify-center", color)}
              style={{ width: `${pesos[clave]}%` }}
            >
              {pesos[clave] >= 10 && `${pesos[clave]} %`}
            </span>
          ))}
        </div>
        {PARTES.map(({ clave, nombre, icono: Icono }) => (
          <div key={clave} className="mt-2 flex items-center justify-between gap-2.5">
            <label htmlFor={`peso-${clave}`} className="flex items-center gap-1.5">
              <Icono aria-hidden="true" className="size-5" />
              {nombre}
            </label>
            <Input
              id={`peso-${clave}`}
              inputMode="numeric"
              aria-label={`${nombre}, en porcentaje`}
              className={cn(CAMPO, "w-24")}
              disabled={!editable}
              value={textos[clave]}
              onChange={(e) => {
                const soloDigitos = e.target.value.replace(/\D/g, "").slice(0, 3)
                setTextos((previos) => ({ ...previos, [clave]: soloDigitos }))
              }}
            />
          </div>
        ))}
        <p
          role="status"
          className={cn("mt-2 text-[13px]", suma === 100 ? "text-muted-foreground" : "font-semibold text-destructive")}
        >
          Suman {suma} %{suma === 100 ? "." : ": tienen que sumar 100 %."}
        </p>
        {cambio && (
          <Button type="submit" className={BOTON_DE_BLOQUE} disabled={ocupado || suma !== 100}>
            Guardar pesos
          </Button>
        )}
        <AvisoDeError mensaje={error} />
      </form>
    </Card>
  )
}

function DondeSeUsa({
  trabajo,
  onCambio,
}: {
  trabajo: TrabajoPractico
  onCambio: (trabajo: TrabajoPractico) => void
}) {
  const navigate = useNavigate()
  const [dialogo, setDialogo] = useState<"aplicar" | "copiar" | null>(null)
  const { ejecutar, ocupado, error, limpiarError } = useAccion()
  const cerrar = useCallback(() => {
    setDialogo(null)
    limpiarError()
  }, [limpiarError])

  function elegir(comisionId: string) {
    if (dialogo === "aplicar") {
      void ejecutar(
        (signal) => aplicarAComision(trabajo.id, comisionId, signal),
        (actualizado) => {
          onCambio(actualizado)
          cerrar()
        },
      )
    } else {
      void ejecutar(
        (signal) => copiarTrabajo(trabajo.id, comisionId, signal),
        (copia) => {
          cerrar()
          void navigate(rutaDeRubricas(copia.id, comisionId), {
            state: { aviso: "Se creó la copia. Los cambios que hagas acá no tocan el original." },
          })
        },
      )
    }
  }

  return (
    <>
      <ul className="flex flex-col gap-2.5">
        {trabajo.aplicaciones.map((aplicacion) => (
          <li key={aplicacion.comision_id}>
            <Card className="p-3.5">
              <b className="font-semibold">{aplicacion.horario}</b>
              <span className="block text-[13px] text-muted-foreground">
                {trabajo.materia_nombre}
                {!aplicacion.abierta && " · cerrada"}
              </span>
            </Card>
          </li>
        ))}
      </ul>
      <Button
        type="button"
        variant="outline"
        className={BOTON_DE_BLOQUE}
        onClick={() => setDialogo("aplicar")}
      >
        <CalendarPlus aria-hidden="true" />
        Aplicar a otra comisión
      </Button>
      <Button
        type="button"
        variant="outline"
        className={BOTON_DE_BLOQUE}
        onClick={() => setDialogo("copiar")}
      >
        <Copy aria-hidden="true" />
        Copiar para otra cursada
      </Button>
      {dialogo && (
        <ElegirComision
          materiaId={trabajo.materia_id}
          modo={dialogo}
          ocupado={ocupado}
          error={error}
          onElegir={elegir}
          onCancelar={cerrar}
        />
      )}
    </>
  )
}

function ElegirComision({
  materiaId,
  modo,
  error,
  ...resto
}: {
  materiaId: string
  modo: "aplicar" | "copiar"
  ocupado: boolean
  error: string | null
  onElegir: (comisionId: string) => void
  onCancelar: () => void
}) {
  const { datos: comisiones, error: errorDeCarga } = useConsulta(
    useCallback((signal: AbortSignal) => listarComisionesSinTrabajo(materiaId, signal), [materiaId]),
  )
  const textos =
    modo === "aplicar"
      ? {
          titulo: "Aplicar a otra comisión",
          explicacion: "Usa las mismas entregas y rúbricas: un cambio vale para todas.",
          etiquetaConfirmar: "Aplicar",
        }
      : {
          titulo: "Copiar para otra cursada",
          explicacion: "Crea un trabajo nuevo que se edita aparte. Este no cambia.",
          etiquetaConfirmar: "Copiar",
        }

  return (
    <ElegirModal
      {...textos}
      {...resto}
      opciones={comisiones?.map(({ id, horario }) => ({ id, titulo: horario })) ?? null}
      sinOpciones="No tenés otra comisión abierta de esta materia sin trabajo práctico."
      error={errorDeCarga !== null ? "No se pudieron cargar las comisiones." : error}
    />
  )
}
