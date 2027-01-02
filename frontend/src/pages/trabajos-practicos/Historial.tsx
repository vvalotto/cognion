import { History } from "lucide-react"

import { Card } from "@/components/ui/card"

const cuando = (en: string) =>
  new Date(en).toLocaleString("es-AR", {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  })

/** Quién cambió qué y cuándo, plegado. */
export function Historial({ cambios }: { cambios: { en: string; docente: string; texto: string }[] }) {
  return (
    <Card className="mt-3 p-0">
      <details>
        <summary className="flex min-h-[52px] cursor-pointer items-center gap-1.5 px-3.5 text-sm font-semibold">
          <History aria-hidden="true" className="size-4" />
          Historial ({cambios.length})
        </summary>
        <ul className="flex flex-col gap-1.5 px-3.5 pb-3.5 text-[13px]">
          {cambios.map(({ en, docente, texto }, indice) => (
            <li key={`${en}-${indice}`}>
              {cuando(en)} · {docente} {texto}
            </li>
          ))}
        </ul>
      </details>
    </Card>
  )
}
