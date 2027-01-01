import {
  BookOpen,
  ChartColumn,
  ClipboardCheck,
  House,
  NotebookPen,
  Users,
  type LucideIcon,
} from "lucide-react"
import { Link, useLocation } from "react-router"

import type { Rol } from "@/lib/session"

interface ItemNav {
  label: string
  /** Acompaña al texto, nunca lo reemplaza (`wireframes-trabajos-practicos.md` §6). */
  icono: LucideIcon
  to: string
  /** Otras rutas en las que este ítem se resalta (ej. las Comisiones cuelgan de Materias). */
  tambienActivoEn?: string[]
}

const ITEMS_POR_ROL: Record<Rol, ItemNav[]> = {
  docente: [
    { label: "Inicio", icono: House, to: "/" },
    { label: "Banco de Preguntas", icono: BookOpen, to: "/materias" },
    { label: "Actividades", icono: NotebookPen, to: "/actividad-evaluativa/materias" },
    { label: "Trabajos prácticos", icono: ClipboardCheck, to: "/trabajos-practicos" },
    { label: "Reportes", icono: ChartColumn, to: "/analytics" },
  ],
  estudiante: [
    { label: "Inicio", icono: House, to: "/" },
    { label: "Mis materias", icono: BookOpen, to: "/mis-materias" },
    { label: "Mis Actividades", icono: NotebookPen, to: "/mis-actividades" },
    { label: "Trabajos prácticos", icono: ClipboardCheck, to: "/mis-trabajos-practicos" },
    { label: "Mi Desempeño", icono: ChartColumn, to: "/analytics/mi-desempeno" },
  ],
  administrador: [
    { label: "Inicio", icono: House, to: "/" },
    // Las Comisiones se gestionan desde el detalle de cada Materia (revisión manual 2026-09-26).
    { label: "Materias", icono: BookOpen, to: "/materias", tambienActivoEn: ["/comisiones"] },
    { label: "Cuentas", icono: Users, to: "/cuentas" },
  ],
}

function esItemActivo(pathname: string, to: string): boolean {
  if (to === "/") return pathname === "/"
  return pathname === to || pathname.startsWith(`${to}/`)
}

/**
 * Menú de navegación persistente (`.app-nav`, `wireframes-portal-entrada.md` §2.4) — ítems
 * condicionados por rol, visible en toda pantalla post-login (`AppLayout.tsx`).
 */
export function AppNav({ rol }: { rol: Rol }) {
  const { pathname } = useLocation()
  const items = ITEMS_POR_ROL[rol]

  return (
    <nav className="flex flex-wrap gap-1 border-b border-border bg-card px-6">
      {items.map((item) => {
        const activo = [item.to, ...(item.tambienActivoEn ?? [])].some((ruta) =>
          esItemActivo(pathname, ruta),
        )
        return (
          <Link
            key={item.to}
            to={item.to}
            aria-current={activo ? "page" : undefined}
            className={
              activo
                ? "inline-flex items-center gap-1.5 border-b-2 border-primary px-3.5 py-3 text-[13px] font-bold text-primary"
                : "inline-flex items-center gap-1.5 border-b-2 border-transparent px-3.5 py-3 text-[13px] font-medium text-muted-foreground hover:text-foreground"
            }
          >
            <item.icono aria-hidden="true" className="size-4 flex-none" />
            {item.label}
          </Link>
        )
      })}
    </nav>
  )
}
