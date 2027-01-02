import { ChevronRight, LockOpen, Pencil, Play, Users } from "lucide-react"
import { Link } from "react-router"

import { Card } from "@/components/ui/card"

import type { EstadoDescripto } from "./entregas-por-evaluar"
import { enLista } from "./nombres"
import { Aviso, BarraDeAvance, Pila, Redondel, Titulo } from "./piezas"

export interface GrupoParaEvaluar {
  id: string
  nombre: string
  integrantes: { id: string; nombre: string }[]
  me_toca: boolean
  estado: EstadoDescripto
  /** A quien mira no le queda nada por poner. */
  hecho: boolean
  cerrado: boolean
  /** Le toca y ya se puede cerrar. */
  listo: boolean
  empezado?: boolean
  nota?: string | null
  destino: string
}

/** Primero lo que falta y al final lo cerrado. */
const orden = ({ hecho, cerrado }: GrupoParaEvaluar) => (!hecho ? 0 : cerrado ? 2 : 1)

/** Los grupos de una entrega o de la entrega final: el avance, el que sigue y los demás. */
export function ListaDeGrupos({
  grupos,
  avance,
  soloConsulta,
  armar,
}: {
  grupos: GrupoParaEvaluar[]
  avance: (hechos: number, total: number) => string
  soloConsulta: boolean
  /** Dónde se arman los grupos, si todavía no hay. */
  armar: string
}) {
  const mios = grupos.filter(({ me_toca }) => me_toca)
  const ajenos = grupos.filter(({ me_toca }) => !me_toca)
  const hechos = mios.filter(({ hecho }) => hecho).length
  const sigue = soloConsulta
    ? undefined
    : (mios.find(({ hecho }) => !hecho) ?? mios.find(({ listo }) => listo))
  const resto = mios
    .filter((grupo) => grupo !== sigue)
    .sort((uno, otro) => orden(uno) - orden(otro))

  if (grupos.length === 0)
    return (
      <Aviso tono="gris" icono={Users}>
        Todavía no hay grupos armados.{" "}
        <Link className="font-semibold text-primary underline underline-offset-2" to={armar}>
          Armalos en Grupos
        </Link>
        .
      </Aviso>
    )
  return (
    <>
      {mios.length === 0 ? (
        <p className="mb-3.5 text-sm text-muted-foreground">
          No tenés grupos asignados en esta entrega.
        </p>
      ) : (
        <>
          <p className="my-1.5 flex justify-between gap-2.5 text-[13px] text-muted-foreground">
            <span>{avance(hechos, mios.length)}</span>
            <span>{Math.round((hechos / mios.length) * 100)} %</span>
          </p>
          <BarraDeAvance hechos={hechos} total={mios.length} />
        </>
      )}
      {sigue && <Sigue grupo={sigue} />}
      {resto.length > 0 && (
        <>
          <Titulo>{sigue ? "Tus otros grupos" : "Tus grupos"}</Titulo>
          <Tarjetas grupos={resto} />
        </>
      )}
      {ajenos.length > 0 && (
        <Card className="mt-2.5 p-0">
          <details>
            <summary className="flex min-h-[52px] cursor-pointer items-center gap-1.5 px-3.5 text-sm font-semibold">
              <Users aria-hidden="true" className="size-4" />
              Grupos de otros docentes ({ajenos.length})
            </summary>
            <div className="px-3.5 pb-3.5">
              <Tarjetas grupos={ajenos} />
            </div>
          </details>
        </Card>
      )}
    </>
  )
}

/** El próximo grupo a evaluar o a cerrar, destacado. */
function Sigue({ grupo }: { grupo: GrupoParaEvaluar }) {
  const { nombre, integrantes, hecho, empezado, estado, destino } = grupo
  const [Icono, accion] = hecho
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
          <p>Sigue{empezado && ` · ${estado.texto}`}</p>
          <h2 className="my-0.5 text-[22px] font-bold">{nombre}</h2>
          <p>{enLista(integrantes)}</p>
        </div>
        <Pila personas={integrantes} />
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

function Tarjetas({ grupos }: { grupos: GrupoParaEvaluar[] }) {
  return (
    <ul className="flex flex-col gap-2.5">
      {grupos.map(({ id, nombre, integrantes, estado, nota, destino }) => (
        <li key={id}>
          <Link to={destino} className="block">
            <Card className="flex min-h-16 items-center gap-3 p-3.5 hover:bg-muted">
              <Redondel tono={estado.tono}>
                <estado.icono />
              </Redondel>
              <span className="min-w-0 flex-1">
                <b className="font-semibold">{nombre}</b>{" "}
                <span className="text-[13px] text-muted-foreground">· {estado.texto}</span>
                <span className="block text-[13px] text-muted-foreground">{enLista(integrantes)}</span>
              </span>
              {nota && <b>{nota}</b>}
              <ChevronRight aria-hidden="true" className="size-4 flex-none" />
            </Card>
          </Link>
        </li>
      ))}
    </ul>
  )
}
