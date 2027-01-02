import { Ban, Check, Circle, ClipboardCheck, Clock, GraduationCap, Mic, Package, RotateCcw } from "lucide-react"
import { useCallback, type ReactNode } from "react"
import { useSearchParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Card } from "@/components/ui/card"
import {
  listarMisTrabajos,
  obtenerMiTrabajo,
  type MiEntrega,
  type MiTrabajo,
} from "@/lib/mis-trabajos-practicos-api"
import { useConsulta } from "@/lib/use-consulta"
import { cn } from "@/lib/utils"

import { CalculoDeLaNota } from "./CalculoDeLaNota"
import { enLista } from "./nombres"
import { Escala, Nivel } from "./notas"
import { Aviso, AvisoDeError, FilaDeAcceso, Pila, Redondel, Titulo } from "./piezas"
import { escribirNota, VALORES } from "./valores"

const GRIS = "text-[13px] text-muted-foreground"

const LISTA = "/mis-trabajos-practicos"

/** «Trabajos prácticos» del estudiante: parte de sus materias y abre el que elija (`RF-34`). */
export function MisTrabajosPracticos() {
  const [parametros] = useSearchParams()
  const trabajoId = parametros.get("trabajo")
  return trabajoId ? <UnTrabajo key={trabajoId} trabajoId={trabajoId} /> : <PorMateria />
}

function PorMateria() {
  const { datos: trabajos, error } = useConsulta(listarMisTrabajos)
  const materias = [...new Set(trabajos?.map(({ materia_nombre }) => materia_nombre))]
  return (
    <div>
      <Breadcrumb grande items={[{ label: "Inicio", to: "/" }, { label: "Trabajos prácticos" }]} />
      <h1 className="text-[21px] font-semibold">Trabajos prácticos</h1>
      {error !== null && <AvisoDeError mensaje="No se pudieron cargar tus trabajos prácticos." />}
      {trabajos === null && error === null && <p className={GRIS}>Cargando…</p>}
      {trabajos?.length === 0 && <Aviso tono="gris">No tenés trabajos prácticos.</Aviso>}
      {materias.map((materia) => (
        <section key={materia} aria-label={materia}>
          <Titulo>{materia}</Titulo>
          <ul className="flex flex-col gap-2.5">
            {trabajos
              ?.filter(({ materia_nombre }) => materia_nombre === materia)
              .map(({ id, nombre, horario }) => (
                <FilaDeAcceso
                  key={id}
                  icono={ClipboardCheck}
                  titulo={nombre}
                  detalle={horario}
                  to={`${LISTA}?trabajo=${id}`}
                />
              ))}
          </ul>
        </section>
      ))}
    </div>
  )
}

function UnTrabajo({ trabajoId }: { trabajoId: string }) {
  const { datos: trabajo, error } = useConsulta(
    useCallback((signal: AbortSignal) => obtenerMiTrabajo(trabajoId, signal), [trabajoId]),
  )
  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Inicio", to: "/" },
          { label: "Trabajos prácticos", to: LISTA },
          { label: trabajo?.nombre ?? "Trabajo práctico" },
        ]}
      />
      {error !== null && <AvisoDeError mensaje="No se pudieron cargar tus notas." />}
      {trabajo === null && error === null && <p className={GRIS}>Cargando…</p>}
      {trabajo && <MisNotas trabajo={trabajo} />}
    </div>
  )
}

function MisNotas({ trabajo }: { trabajo: MiTrabajo }) {
  return (
    <>
      <h1 className="text-[21px] font-semibold">{trabajo.nombre}</h1>
      <p className={GRIS}>
        {trabajo.materia_nombre} · {trabajo.horario}
      </p>
      <MiGrupo grupo={trabajo.grupo} />
      <Promedio trabajo={trabajo} />
      <Titulo>Tu recorrido</Titulo>
      <ol>
        {trabajo.entregas.map((entrega) => (
          <Entrega key={entrega.id} entrega={entrega} />
        ))}
        <NotaFinal trabajo={trabajo} />
      </ol>
    </>
  )
}

function MiGrupo({ grupo }: { grupo: MiTrabajo["grupo"] }) {
  if (!grupo) return <Aviso tono="gris">Todavía no tenés grupo. Lo arma tu docente.</Aviso>
  const companeros = grupo.integrantes.filter(({ soy_yo }) => !soy_yo)
  return (
    <Card className="my-3 flex items-center gap-3 p-3.5">
      <Pila personas={grupo.integrantes.map(({ nombre }, i) => ({ id: String(i), nombre }))} />
      <div className="min-w-0">
        <b>{grupo.nombre}</b>
        {companeros.length > 0 && <p className={GRIS}>Con {enLista(companeros)}</p>}
      </div>
    </Card>
  )
}

function Promedio({
  trabajo: { promedio, entregas_con_nota, entregas_que_cuentan },
}: {
  trabajo: MiTrabajo
}) {
  if (!promedio)
    return (
      <Aviso tono="gris" icono={Clock}>
        Todavía no hay notas. Cada entrega aparece cuando un docente la cierra.
      </Aviso>
    )
  return (
    <Card className="gap-0 p-3.5">
      <p className="flex items-center justify-between gap-2.5">
        <b>Promedio de las entregas</b>
        <Nivel nivel={promedio.nivel} />
      </p>
      <Escala nota={promedio} />
      <p className={cn(GRIS, "mt-2")}>
        {entregas_con_nota} de {entregas_que_cuentan} entregas con nota
      </p>
    </Card>
  )
}

const ESTADOS = {
  sin_nota: { texto: "Sin nota", tono: "gris", icono: Circle },
  en_revision: { texto: "En revisión", tono: "ambar", icono: RotateCcw },
  anulada: { texto: "Anulada: no cuenta", tono: "rojo", icono: Ban },
  cerrada: { texto: "", tono: "verde", icono: Check },
} as const

/** Un punto de la línea de tiempo, unido al siguiente. */
function Punto({ dibujo, children }: { dibujo: ReactNode; children: ReactNode }) {
  return (
    <li className="relative flex gap-3.5 pb-3.5 before:absolute before:top-5 before:-bottom-5 before:left-[19px] before:w-0.5 before:bg-[#cfd8df] before:content-[''] last:before:hidden">
      <span className="relative mt-2.5">{dibujo}</span>
      <Card className="min-w-0 flex-1 gap-0 p-3.5">{children}</Card>
    </li>
  )
}

function Entrega({ entrega: { nombre, consigna, estado, nota, criterios } }: { entrega: MiEntrega }) {
  const { texto, tono, icono: Icono } = ESTADOS[estado]
  return (
    <Punto
      dibujo={
        <Redondel tono={tono}>
          <Icono />
        </Redondel>
      }
    >
      <details>
        <summary className="min-h-11 cursor-pointer content-center">
          <b>{nombre}</b>
          {nota ? (
            <>
              {" · "}
              <span className={cn("rounded-md px-1.5 py-0.5 font-semibold", VALORES[nota.nivel].suave)}>
                {escribirNota(nota.valor)}
                <span className="sr-only">, {VALORES[nota.nivel].nombre}</span>
              </span>
            </>
          ) : (
            <span className={cn(GRIS, "block")}>{texto}</span>
          )}
        </summary>
        {consigna && <p className={cn(GRIS, "mt-1.5 whitespace-pre-line")}>{consigna}</p>}
        <ul className="mt-2">
          {criterios.map((criterio, i) => (
            <li key={i} className="flex items-center justify-between gap-2.5 py-1 text-sm">
              {criterio.texto}
              {criterio.nota && (
                <span
                  className={cn(
                    "w-[66px] flex-none rounded-[7px] py-2 text-center font-semibold",
                    VALORES[criterio.nota.nivel].suave,
                  )}
                >
                  {escribirNota(criterio.nota.valor)}
                  <span className="sr-only">, {VALORES[criterio.nota.nivel].nombre}</span>
                </span>
              )}
            </li>
          ))}
        </ul>
      </details>
    </Punto>
  )
}

function NotaFinal({ trabajo: { final, pesos } }: { trabajo: MiTrabajo }) {
  const { nota, estado, ausente, oral, material } = final
  const tono = { cerrada: "verde", en_revision: "ambar", sin_nota: "azul" } as const
  return (
    <Punto
      dibujo={
        <Redondel tono={tono[estado]}>
          <GraduationCap />
        </Redondel>
      }
    >
      <p className="flex items-center justify-between gap-2.5">
        <b>Nota final</b>
        {nota && (
          <span
            className={cn(
              "flex-none rounded-[7px] px-3 py-2 text-base font-semibold",
              VALORES[nota.nivel].suave,
            )}
          >
            {nota.valor} · {VALORES[nota.nivel].nombre}
          </span>
        )}
      </p>
      {!nota && (
        <p className={GRIS}>
          {estado === "en_revision"
            ? "En revisión"
            : `La vas a ver cuando un docente la cierre. Se calcula con ${pesos.entregas} % entregas, ${pesos.oral} % oral y ${pesos.material} % material.`}
        </p>
      )}
      {ausente && <p className={GRIS}>No te presentaste al oral.</p>}
      {nota?.calculo && <CalculoDeLaNota calculo={nota.calculo} />}
      {oral !== null && (
        <Parte icono={<Mic />} nombre="Tu oral" valor={escribirNota(String(Number(oral)))} />
      )}
      {material && (
        <Parte icono={<Package />} nombre="Material del grupo" valor={VALORES[material].nombre} />
      )}
    </Punto>
  )
}

function Parte({ icono, nombre, valor }: { icono: ReactNode; nombre: string; valor: string }) {
  return (
    <p className="mt-2 flex items-center justify-between text-sm">
      <span className="flex items-center gap-1.5 [&_svg]:size-4" >
        {icono}
        {nombre}
      </span>
      <b>{valor}</b>
    </p>
  )
}
