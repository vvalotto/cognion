import { ListChecks, type LucideIcon } from "lucide-react"
import type { ComponentProps, ReactNode } from "react"
import { Link } from "react-router"

import { cn } from "@/lib/utils"

import { rutaDeRubricas } from "./rutas"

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

/**
 * Menú del trabajo práctico. Muestra solo lo que ya funciona: «Evaluar», «Grupos» y «Resumen» se suman con
 * sus historias.
 */
export function MenuDelTrabajo({
  trabajoId,
  comisionId,
  actual,
}: {
  trabajoId: string
  comisionId: string
  actual?: "rubricas"
}) {
  const activo = actual === "rubricas"
  return (
    <nav
      aria-label="Trabajo práctico"
      className="my-3 grid auto-cols-fr grid-flow-col overflow-hidden rounded-xl border border-border bg-card"
    >
      <Link
        to={rutaDeRubricas(trabajoId, comisionId)}
        aria-current={activo ? "page" : undefined}
        className={cn(
          "flex min-h-[58px] flex-col items-center justify-center gap-1 text-[12.5px]",
          activo ? "bg-primary/10 font-bold text-primary" : "text-muted-foreground hover:text-foreground",
        )}
      >
        <ListChecks aria-hidden="true" className="size-5" />
        Rúbricas
      </Link>
    </nav>
  )
}
