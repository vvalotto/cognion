import { ChevronRight, ClipboardCheck, Info, Lock, Plus, TriangleAlert } from "lucide-react"
import { useCallback, useState } from "react"
import { Link, useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { armarGrupo, type Grupo, type Persona } from "@/lib/grupos-api"
import { useAccion } from "@/lib/use-accion"

import { ElegirVariosModal } from "./ElegirVariosModal"
import { enLista } from "./nombres"
import { Aviso, AvisoDeError, BOTON_DE_BLOQUE, Iniciales, MenuDelTrabajo } from "./piezas"
import { rutaDeGrupos } from "./rutas"
import { useGrupos } from "./use-grupos"

const cuantos = (n: number, uno: string, varios: string) => `${n} ${n === 1 ? uno : varios}`

/** «Grupos»: primero quiénes no tienen grupo y después cada grupo con sus docentes (`RF-28`, `RF-29`). */
export function GruposTrabajoPractico() {
  const { trabajoId, comisionId } = useParams<{ trabajoId: string; comisionId: string }>()
  const navigate = useNavigate()
  const { trabajo, grupos, abierta, fallo } = useGrupos(trabajoId, comisionId)
  const [armando, setArmando] = useState(false)
  const { ejecutar, ocupado, error, limpiarError } = useAccion()
  const cerrar = useCallback(() => {
    setArmando(false)
    limpiarError()
  }, [limpiarError])
  if (!trabajoId || !comisionId) return null
  const ruta = rutaDeGrupos(trabajoId, comisionId)
  const integrantes = grupos?.grupos.reduce((suma, grupo) => suma + grupo.integrantes.length, 0) ?? 0

  function armar(estudiantes: string[]) {
    void ejecutar(
      (signal) => armarGrupo(trabajoId!, comisionId!, estudiantes, signal),
      ({ grupos: todos }) =>
        void navigate(`${ruta}/${todos[todos.length - 1].id}`, {
          state: { aviso: "Grupo armado. Falta asignarle docentes." },
        }),
    )
  }

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: `/trabajos-practicos?comision=${comisionId}` },
          { label: "Grupos" },
        ]}
      />
      <MenuDelTrabajo trabajoId={trabajoId} comisionId={comisionId} actual="grupos" />
      <h1 className="text-[21px] font-semibold">Grupos</h1>
      {fallo && <AvisoDeError mensaje="No se pudieron cargar los grupos." />}
      {!fallo && !(trabajo && grupos) && <p className="text-sm text-muted-foreground">Cargando…</p>}
      {trabajo && grupos && (
        <>
          <p className="text-sm text-muted-foreground">
            {cuantos(grupos.grupos.length, "grupo", "grupos")} ·{" "}
            {cuantos(integrantes, "estudiante", "estudiantes")}
          </p>
          {!abierta && (
            <Aviso tono="gris" icono={Lock}>
              La comisión está cerrada: los grupos quedan solo para consultar.
            </Aviso>
          )}
          {grupos.sin_grupo.length > 0 && (
            <SinGrupo
              estudiantes={grupos.sin_grupo}
              onArmar={abierta && !grupos.evaluacion_empezada ? () => setArmando(true) : undefined}
            />
          )}
          {abierta && grupos.evaluacion_empezada && (
            <Aviso tono="gris" icono={Info}>
              Ya hay evaluaciones: podés cambiar a un estudiante de grupo, pero no sumar estudiantes nuevos.
            </Aviso>
          )}
          {grupos.grupos.length === 0 && grupos.sin_grupo.length === 0 && (
            <Aviso tono="gris" icono={Info}>
              La comisión todavía no tiene estudiantes inscriptos.
            </Aviso>
          )}
          <ul className="mt-3 flex flex-col gap-2.5">
            {grupos.grupos.map((grupo) => (
              <li key={grupo.id}>
                <TarjetaDeGrupo grupo={grupo} a={`${ruta}/${grupo.id}`} />
              </li>
            ))}
          </ul>
          {armando && (
            <ElegirVariosModal
              titulo="Armar un grupo"
              explicacion="Aparecen los estudiantes de la comisión que no tienen grupo."
              personas={grupos.sin_grupo}
              etiquetaConfirmar="Armar grupo"
              ocupado={ocupado}
              error={error}
              onElegir={armar}
              onCancelar={cerrar}
            />
          )}
        </>
      )}
    </div>
  )
}

function Pila({ personas }: { personas: Persona[] }) {
  const visibles = personas.slice(0, 5)
  return (
    <span className="flex flex-none -space-x-2.5">
      {visibles.map(({ id, nombre }) => (
        <Iniciales key={id} nombre={nombre} />
      ))}
    </span>
  )
}

function SinGrupo({ estudiantes, onArmar }: { estudiantes: Persona[]; onArmar?: () => void }) {
  return (
    <section
      aria-label="Estudiantes sin grupo"
      className="mt-3 rounded-xl border-2 border-dashed border-[#d9a441] bg-[#fdf5e8] p-3.5 dark:text-[#2b2b2b]"
    >
      <div className="flex items-center gap-2.5">
        <Pila personas={estudiantes} />
        <span className="min-w-0 flex-1">
          <b className="font-semibold">{estudiantes.length} sin grupo</b>
          <span className="block text-[13px]">{enLista(estudiantes)}</span>
        </span>
      </div>
      {onArmar && (
        <Button type="button" className={BOTON_DE_BLOQUE} onClick={onArmar}>
          <Plus aria-hidden="true" />
          Armar un grupo
        </Button>
      )}
    </section>
  )
}

const ETIQUETA = "inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-[12.5px]"

function TarjetaDeGrupo({ grupo, a }: { grupo: Grupo; a: string }) {
  return (
    <Link to={a} className="block">
      <Card className="p-3.5 hover:bg-muted">
        <span className="flex items-center justify-between gap-2.5">
          <b className="text-[17px] font-semibold">{grupo.nombre}</b>
          <ChevronRight aria-hidden="true" className="size-4 flex-none" />
        </span>
        <span className="mt-2 flex items-center gap-2.5">
          <Pila personas={grupo.integrantes} />
          <span className="min-w-0 flex-1 text-[13px] text-muted-foreground">
            {enLista(grupo.integrantes) || "Sin integrantes en la comisión"}
          </span>
        </span>
        <span className="mt-2.5 flex flex-wrap gap-1.5">
          {grupo.docentes.map(({ id, nombre }) => (
            <span key={id} className={`${ETIQUETA} bg-[#e9eef2] text-[#4a535b]`}>
              <ClipboardCheck aria-hidden="true" className="size-3.5" />
              {nombre}
            </span>
          ))}
          {grupo.docentes.length === 0 && (
            <span className={`${ETIQUETA} bg-[#fde3e3] text-[#991b1b]`}>
              <TriangleAlert aria-hidden="true" className="size-3.5" />
              Sin docentes asignados
            </span>
          )}
        </span>
      </Card>
    </Link>
  )
}
