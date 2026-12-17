import { useEffect, useRef, useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router"

import { PasswordInput } from "@/components/PasswordInput"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { ApiError } from "@/lib/api-client"
import { emailsCoinciden } from "@/lib/emails"
import { cumpleReglasPassword } from "@/lib/password-reglas"
import { useErrorEnfocado } from "@/lib/use-error-enfocado"
import { autoregistrarEstudiante } from "@/lib/identidad-autoregistro-api"

/**
 * Pantalla de autoregistro de Estudiante (`#autoregistro-estudiante`,
 * `wireframes-identidad-autoservicio.md` §5.3) — consume
 * `POST /identidad/autoregistro/estudiante`. Pide solo los datos personales: las materias se
 * eligen después de ingresar (`US-13.2.1`, `wireframes-identidad-mis-materias.md` §3.1).
 */
export function AutoregistroEstudiante() {
  const navigate = useNavigate()

  const [nombre, setNombre] = useState("")
  const [email, setEmail] = useState("")
  const [repetirEmail, setRepetirEmail] = useState("")
  const [password, setPassword] = useState("")
  const [confirmarPassword, setConfirmarPassword] = useState("")
  const { error, setError, alertaRef } = useErrorEnfocado()
  const passwordValida = cumpleReglasPassword(password)

  const controladorSubmitRef = useRef<AbortController | null>(null)
  if (!controladorSubmitRef.current) controladorSubmitRef.current = new AbortController()

  useEffect(() => {
    // Crea un controller nuevo en cada montaje real — mismo motivo que AutoregistroDocente.tsx.
    const controller = new AbortController()
    controladorSubmitRef.current = controller
    return () => controller.abort()
  }, [])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)

    if (!emailsCoinciden(email, repetirEmail)) {
      setError("Los emails no coinciden.")
      return
    }

    if (password !== confirmarPassword) {
      setError("Las contraseñas no coinciden.")
      return
    }

    try {
      await autoregistrarEstudiante(
        nombre,
        email,
        password,
        controladorSubmitRef.current?.signal,
      )
      void navigate("/autoregistro/estudiante/exito")
    } catch (err) {
      if (controladorSubmitRef.current?.signal.aborted) return
      if (err instanceof ApiError && (err.status === 409 || err.status === 422)) {
        setError(err.message)
        return
      }
      throw err
    }
  }

  return (
    <div>
      <p className="mb-2 inline-block rounded-full bg-muted px-2.5 py-1 text-xs font-medium">
        🎓 Perfil: Estudiante
      </p>
      <h1 className="text-lg font-semibold">Creá tu cuenta de Estudiante</h1>
      <p className="mb-4 text-sm text-muted-foreground">
        Después de ingresar vas a elegir las materias que cursás.
      </p>

      {error && (
        <div
          role="alert"
          ref={alertaRef}
          tabIndex={-1}
          className="mb-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          <p className="font-medium">{error}</p>
        </div>
      )}

      <form className="flex flex-col gap-5" onSubmit={handleSubmit}>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="autoregistro-estudiante-nombre">Nombre completo</Label>
          <Input
            id="autoregistro-estudiante-nombre"
            type="text"
            required
            value={nombre}
            onChange={(event) => setNombre(event.target.value)}
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="autoregistro-estudiante-email">Email</Label>
          <Input
            id="autoregistro-estudiante-email"
            type="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="autoregistro-estudiante-repetir-email">Repetir email</Label>
          <Input
            id="autoregistro-estudiante-repetir-email"
            type="email"
            required
            value={repetirEmail}
            onChange={(event) => setRepetirEmail(event.target.value)}
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="autoregistro-estudiante-password">Contraseña</Label>
          <PasswordInput
            id="autoregistro-estudiante-password"
            required
            minLength={12}
            mostrarFortaleza
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="autoregistro-estudiante-confirmar-password">Confirmar contraseña</Label>
          <PasswordInput
            id="autoregistro-estudiante-confirmar-password"
            required
            minLength={12}
            value={confirmarPassword}
            onChange={(event) => setConfirmarPassword(event.target.value)}
          />
        </div>
        <Button type="submit" disabled={!passwordValida}>
          Crear cuenta
        </Button>
        {password.length > 0 && !passwordValida && (
          <p className="-mt-3 text-xs text-muted-foreground">
            Completá los requisitos de la contraseña para continuar.
          </p>
        )}
      </form>

      <p className="mt-4 text-center text-sm text-muted-foreground">
        <Link
          to="/autoregistro"
          className="font-medium text-foreground underline-offset-2 hover:underline"
        >
          ‹ Elegir otro perfil
        </Link>
      </p>
    </div>
  )
}
