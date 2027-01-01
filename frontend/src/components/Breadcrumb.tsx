import { Link } from "react-router"

import { cn } from "@/lib/utils"

export interface BreadcrumbItem {
  label: string
  to?: string
}

/** Ruta de navegación en cabecera de pantalla (§ prototipo `banco-preguntas-carga-filtrado.html`). */
export function Breadcrumb({
  items,
  grande = false,
}: {
  items: BreadcrumbItem[]
  /** Enlaces de 44 px de alto, para pantallas que se usan desde el celular. */
  grande?: boolean
}) {
  return (
    <p className={cn("mb-1.5 text-muted-foreground", grande ? "text-[13px] leading-[44px]" : "text-xs")}>
      {items.map((item, index) => {
        const esUltimo = index === items.length - 1
        return (
          <span key={`${item.label}-${index}`}>
            {index > 0 && <span className="mx-1.5">›</span>}
            {item.to && !esUltimo ? (
              <Link to={item.to} className={cn("hover:text-foreground", grande && "inline-block min-h-11 text-primary")}>
                {item.label}
              </Link>
            ) : (
              <span className={esUltimo ? "font-medium text-foreground" : undefined}>
                {item.label}
              </span>
            )}
          </span>
        )
      })}
    </p>
  )
}
