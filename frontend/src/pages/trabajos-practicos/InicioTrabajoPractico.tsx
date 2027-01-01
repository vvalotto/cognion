import { ChevronRight, Copy, ListChecks, Lock, Plus } from "lucide-react"
import { useCallback, useState } from "react"
import { Link, useNavigate, useSearchParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select } from "@/components/ui/select"
import {
  copiarTrabajo,
  definirTrabajo,
  listarComisionesDelDocente,
  listarTrabajosDeComision,
  listarTrabajosDeMateria,
  type ComisionDelDocente,
  type TrabajoPractico,
} from "@/lib/trabajos-practicos-api"
import { useAccion } from "@/lib/use-accion"
import { useConsulta } from "@/lib/use-consulta"

import { ElegirModal } from "./ElegirModal"
import {
  Aviso,
  AvisoDeError,
  BOTON_DE_BLOQUE,
  CAMPO,
  MenuDelTrabajo,
  Redondel,
} from "./piezas"
import { rutaDeRubricas } from "./rutas"

/** Entrada a los trabajos prácticos del Docente: elige la comisión y define, copia o abre el trabajo. */
export function InicioTrabajoPractico() {
  const [parametros, setParametros] = useSearchParams()
  const { datos: comisiones, error } = useConsulta(listarComisionesDelDocente)
  const comision =
    comisiones?.find((una) => una.id === parametros.get("comision")) ?? comisiones?.[0] ?? null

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
      {comision && (
        <>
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
          <TrabajoDeLaComision key={comision.id} comision={comision} />
        </>
      )}
    </div>
  )
}

function TrabajoDeLaComision({ comision }: { comision: ComisionDelDocente }) {
  const { datos: trabajos, error } = useConsulta(
    useCallback((signal: AbortSignal) => listarTrabajosDeComision(comision.id, signal), [comision.id]),
  )

  if (error !== null) return <AvisoDeError mensaje="No se pudo cargar el trabajo práctico." />
  if (trabajos === null) return <p className="mt-4 text-sm text-muted-foreground">Cargando…</p>
  const trabajo = trabajos[0]
  if (!trabajo) return <SinTrabajo comision={comision} />

  const cantidad = trabajo.cantidad_entregas
  return (
    <>
      <MenuDelTrabajo trabajoId={trabajo.id} comisionId={comision.id} />
      <Link to={rutaDeRubricas(trabajo.id, comision.id)} className="block">
        <Card className="flex items-center gap-3 p-3.5 hover:bg-muted">
          <Redondel tono="azul">
            <ListChecks />
          </Redondel>
          <div className="min-w-0 flex-1">
            <h1 className="text-lg font-semibold">{trabajo.nombre}</h1>
            <p className="text-[13px] text-muted-foreground">
              {cantidad === 0
                ? "Todavía no tiene entregas"
                : `${cantidad} ${cantidad === 1 ? "entrega" : "entregas"}`}
            </p>
          </div>
          <ChevronRight aria-hidden="true" className="size-4 flex-none" />
        </Card>
      </Link>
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
