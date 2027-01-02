import { ChevronRight, ClipboardCheck, ListChecks, Table2, Users, type LucideIcon } from "lucide-react"
import type { ComponentProps, ReactNode } from "react"
import { Link } from "react-router"

import { cn } from "@/lib/utils"

import { rutaDeGrupos, rutaDeInicio, rutaDeResumen, rutaDeRubricas } from "./rutas"

/** Botón de bloque de 46 px: se toca con el pulgar (`wireframes-trabajos-practicos.md` §1). */
export const BOTON_DE_BLOQUE = "mt-2.5 h-auto min-h-[46px] w-full gap-2 px-4 text-[15px] font-semibold"
/** Campo de 44 px con letra de 16 px, para que el iPhone no haga zoom. */
export const CAMPO = "h-11 text-base md:text-base"
export const PELIGRO = "border-destructive/40 text-destructive hover:bg-destructive/10 hover:text-destructive"

const TONOS = {
  gris: "bg-[#e9eef2] text-[#4a535b]",
  azul: "bg-[#dcebf7] text-[#145683]",
  verde: "bg-[#dcefe3] text-[#14532d]",
  rojo: "bg-[#fde3e3] text-[#991b1b]",
  ambar: "bg-[#fbe9c9] text-[#7a5210]",
}
export type Tono = keyof typeof TONOS

/** Círculo con un ícono o un número; siempre acompaña a un texto, que es el que dice el estado. */
export function Redondel({
  tono = "gris",
  className,
  children,
}: {
  tono?: Tono
  className?: string
  children: ReactNode
}) {
  return (
    <span
      aria-hidden="true"
      className={cn(
        "inline-flex size-10 flex-none items-center justify-center rounded-full font-bold [&_svg]:size-5",
        TONOS[tono],
        className,
      )}
    >
      {children}
    </span>
  )
}

/** Recuadro con ícono: una advertencia, un dato o un rechazo del servidor. */
export function Aviso({
  icono: Icono,
  tono = "advertencia",
  ...props
}: { icono?: LucideIcon; tono?: "advertencia" | "gris" | "verde" | "rojo" } & ComponentProps<"div">) {
  const clases = {
    advertencia: "border-[#f0ddb3] bg-[#fdf5e8] text-foreground dark:text-[#2b2b2b]",
    gris: "border-border bg-card",
    verde: "border-[#bfe2cc] bg-[#eef7f1] text-[#14532d]",
    rojo: "border-destructive/40 bg-destructive/10 text-destructive",
  }
  const { children, className, ...resto } = props
  return (
    <div
      className={cn("my-3 flex gap-2.5 rounded-lg border px-3.5 py-3 text-sm", clases[tono], className)}
      {...resto}
    >
      {Icono && <Icono aria-hidden="true" className="mt-px size-5 flex-none" />}
      <div className="min-w-0 flex-1">{children}</div>
    </div>
  )
}

/** Título de una sección de la pantalla. */
export function Titulo({ children }: { children: ReactNode }) {
  return <h2 className="mt-6 mb-2.5 flex items-center gap-1.5 text-[15px] font-semibold">{children}</h2>
}

/** Un rechazo del servidor; no muestra nada si no hay. */
export function AvisoDeError({ mensaje }: { mensaje: string | null }) {
  return mensaje ? (
    <Aviso tono="rojo" role="alert">
      {mensaje}
    </Aviso>
  ) : null
}

export function AreaDeTexto({ className, ...props }: ComponentProps<"textarea">) {
  return (
    <textarea
      rows={2}
      className={cn(
        "w-full min-w-0 rounded-lg border border-input bg-primary/5 px-3 py-2 text-base shadow-sm outline-none focus-visible:border-ring focus-visible:bg-background focus-visible:ring-3 focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-60",
        className,
      )}
      {...props}
    />
  )
}

/** Las iniciales de alguien en un círculo; su nombre va siempre escrito al lado. */
export function Iniciales({ nombre, docente = false }: { nombre: string; docente?: boolean }) {
  const letras = nombre
    .split(/\s+/)
    .map((palabra) => palabra.charAt(0))
    .join("")
    .slice(0, 2)
    .toUpperCase()
  return (
    <span
      aria-hidden="true"
      className={cn(
        "inline-flex size-[38px] flex-none items-center justify-center rounded-full border-2 border-card text-[13px] font-bold",
        docente ? TONOS.gris : TONOS.azul,
      )}
    >
      {letras}
    </span>
  )
}

/** Las iniciales de un grupo, una encima de otra. */
export function Pila({ personas }: { personas: { id: string; nombre: string }[] }) {
  return (
    <span className="flex flex-none -space-x-2.5">
      {personas.slice(0, 5).map(({ id, nombre }) => (
        <Iniciales key={id} nombre={nombre} />
      ))}
    </span>
  )
}

/** Una fila que se toca entera: ícono, título y detalle. Va dentro de una lista. */
export function FilaDeAcceso({
  icono: Icono,
  tono = "azul",
  titulo,
  detalle,
  to,
}: {
  icono: LucideIcon
  tono?: Tono
  titulo: string
  detalle: string
  to: string
}) {
  return (
    <li>
      <Link
        to={to}
        className="flex min-h-[68px] items-center gap-3 rounded-xl border border-border bg-card p-3.5 shadow-sm hover:border-primary"
      >
        <Redondel tono={tono}>
          <Icono />
        </Redondel>
        <span className="min-w-0 flex-1">
          <b className="block text-[15px]">{titulo}</b>
          <span className="block text-[13px] text-muted-foreground">{detalle}</span>
        </span>
        <ChevronRight aria-hidden="true" className="size-5 flex-none text-muted-foreground" />
      </Link>
    </li>
  )
}

/** Cuánto se lleva hecho. Es un dibujo: el texto con los números va siempre al lado. */
export function BarraDeAvance({ hechos, total }: { hechos: number; total: number }) {
  return (
    <div aria-hidden="true" className="h-2 overflow-hidden rounded bg-[#dfe6eb]">
      <span
        className="block h-full rounded bg-primary transition-[width]"
        style={{ width: `${total === 0 ? 0 : (hechos / total) * 100}%` }}
      />
    </div>
  )
}

const SECCIONES = [
  {
    clave: "evaluar",
    nombre: "Evaluar",
    icono: ClipboardCheck,
    ruta: (_trabajoId: string, comisionId: string) => rutaDeInicio(comisionId),
  },
  { clave: "grupos", nombre: "Grupos", icono: Users, ruta: rutaDeGrupos },
  { clave: "resumen", nombre: "Resumen", icono: Table2, ruta: rutaDeResumen },
  { clave: "rubricas", nombre: "Rúbricas", icono: ListChecks, ruta: rutaDeRubricas },
] as const

/** Menú del trabajo práctico, igual en todas sus pantallas. */
export function MenuDelTrabajo({
  trabajoId,
  comisionId,
  actual,
}: {
  trabajoId: string
  comisionId: string
  actual?: (typeof SECCIONES)[number]["clave"]
}) {
  return (
    <nav
      aria-label="Trabajo práctico"
      className="my-3 grid auto-cols-fr grid-flow-col overflow-hidden rounded-xl border border-border bg-card"
    >
      {SECCIONES.map(({ clave, nombre, icono: Icono, ruta }) => (
        <Link
          key={clave}
          to={ruta(trabajoId, comisionId)}
          aria-current={actual === clave ? "page" : undefined}
          className={cn(
            "flex min-h-[58px] flex-col items-center justify-center gap-1 text-[12.5px]",
            actual === clave
              ? "bg-primary/10 font-bold text-primary"
              : "text-muted-foreground hover:text-foreground",
          )}
        >
          <Icono aria-hidden="true" className="size-5" />
          {nombre}
        </Link>
      ))}
    </nav>
  )
}
