import type { ReactNode } from "react"
import { Link } from "react-router"

import { Button } from "@/components/ui/button"

function CuentaCreada({ children }: { children: ReactNode }) {
  return (
    <div className="text-center">
      <p className="mb-2 text-4xl text-accent" aria-hidden="true">
        ✓
      </p>
      <h1 className="text-lg font-semibold">Cuenta creada</h1>
      {children}

      <Button render={<Link to="/login" />} className="mt-4 w-full">
        Iniciar sesión
      </Button>
    </div>
  )
}

/**
 * Confirmación de autoregistro de un Docente (`wireframes-identidad-autoservicio.md` §5.4).
 *
 * Sin login automático post-registro, mismo criterio que `RegistroExito.tsx`.
 */
export function AutoregistroExito() {
  return (
    <CuentaCreada>
      <p className="mt-2 text-sm text-muted-foreground">
        Tu cuenta ya está activa. Iniciá sesión para continuar.
      </p>
    </CuentaCreada>
  )
}

/**
 * Confirmación de autoregistro de un Estudiante, con el paso que le falta
 * (`US-13.2.1`, `wireframes-identidad-mis-materias.md` §3.2).
 */
export function AutoregistroEstudianteExito() {
  return (
    <CuentaCreada>
      <p className="mt-2 text-sm text-muted-foreground">Tu cuenta fue creada.</p>
      <div className="mt-4 rounded-lg border bg-muted/50 px-3 py-3 text-left text-sm">
        <p className="font-medium">Falta un paso</p>
        <p className="mt-1 text-muted-foreground">
          Ingresá y andá a <strong>Mis materias</strong> para anotarte en las comisiones que
          cursás. Hasta entonces no vas a ver actividades.
        </p>
      </div>
    </CuentaCreada>
  )
}
