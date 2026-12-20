import { Link } from "react-router"

import { Button } from "@/components/ui/button"

/**
 * Aviso para quien abre un link de invitación viejo (`/registro`, `/registro/error`,
 * `/registro/exito`; `US-13.3.4`, §2 y §6 de `wireframes-identidad-inscripciones-docente-admin.md`).
 *
 * No consulta la API: los links se retiraron y el estudiante crea su cuenta solo y se anota desde
 * «Mis materias».
 */
export function LinkDeInvitacionViejo() {
  return (
    <div className="text-center">
      <h1 className="text-lg font-semibold">Los links de invitación ya no se usan</h1>
      <p className="mt-2 text-sm text-muted-foreground">
        Creá tu cuenta y después anotate en tus materias desde «Mis materias». Si ya tenés
        cuenta, ingresá.
      </p>
      <div className="mt-4 flex flex-col gap-2">
        <Button render={<Link to="/autoregistro" />} className="w-full">
          Crear cuenta
        </Button>
        <Button render={<Link to="/login" />} variant="outline" className="w-full">
          Ingresar
        </Button>
      </div>
    </div>
  )
}
