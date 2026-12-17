import { Link } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Card } from "@/components/ui/card"

/** Pantalla «No es de tu comisión» del Estudiante (`#est-no-es-tu-comision`, `US-RT-02`).
 *
 * Se llega por el `403` de `IniciarEvaluacion` o abriendo un enlace directo. No dice de qué
 * comisiones es la actividad: quien no corresponde tampoco se entera del período.
 */
export function NoEsDeTuComision() {
  return (
    <div className="mx-auto max-w-md">
      <Breadcrumb
        items={[
          { label: "Mis actividades", to: "/mis-actividades/materias" },
          { label: "Actividades" },
        ]}
      />
      <Card className="mt-4 p-6 text-center">
        <p className="mb-2 text-3xl text-muted-foreground">🚫</p>
        <h1 className="mb-2 font-semibold">Esta actividad no es de tu comisión</h1>
        <p className="text-sm text-muted-foreground">
          Si creés que es un error, consultá a tu docente.
        </p>
        <Link
          to="/mis-actividades/materias"
          className="mt-4 inline-block text-sm text-primary underline"
        >
          Volver a mis actividades
        </Link>
      </Card>
    </div>
  )
}
