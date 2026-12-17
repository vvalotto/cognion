import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

const { navigateMock } = vi.hoisted(() => ({ navigateMock: vi.fn() }))
vi.mock("@/router", () => ({
  router: { navigate: navigateMock },
}))

import { AutoregistroEstudiante } from "@/pages/identidad/AutoregistroEstudiante"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function renderPantalla() {
  return render(
    <MemoryRouter initialEntries={["/autoregistro/estudiante"]}>
      <Routes>
        <Route path="/autoregistro/estudiante" element={<AutoregistroEstudiante />} />
        <Route path="/autoregistro" element={<p>Autoregistro perfil</p>} />
        <Route path="/autoregistro/estudiante/exito" element={<p>Autoregistro exito</p>} />
      </Routes>
    </MemoryRouter>
  )
}

describe("AutoregistroEstudiante", () => {
  beforeEach(() => {
    navigateMock.mockClear()
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("no pide materia ni comisión, ni consulta nada al montar (US-13.2.1)", () => {
    renderPantalla()

    expect(screen.queryByLabelText("Materia")).not.toBeInTheDocument()
    expect(screen.queryByLabelText("Comisión")).not.toBeInTheDocument()
    expect(
      screen.getByText("Después de ingresar vas a elegir las materias que cursás."),
    ).toBeInTheDocument()
    expect(fetch).not.toHaveBeenCalled()
  })

  it("autoregistro exitoso crea la cuenta y muestra la pantalla de éxito", async () => {
    renderPantalla()
    const user = userEvent.setup()

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "u1",
        nombre: "Vale",
        email: "vale@fiuner.edu.ar",
        tipo_perfil: "estudiante",
      }),
    )

    await user.type(screen.getByLabelText("Nombre completo"), "Vale")
    await user.type(screen.getByLabelText("Email"), "vale@fiuner.edu.ar")
    await user.type(screen.getByLabelText("Repetir email"), "vale@fiuner.edu.ar")
    await user.type(screen.getByLabelText("Contraseña"), "Password#123x")
    await user.type(screen.getByLabelText("Confirmar contraseña"), "Password#123x")
    await user.click(screen.getByRole("button", { name: "Crear cuenta" }))

    expect(await screen.findByText("Autoregistro exito")).toBeInTheDocument()
  })

  it("con la contraseña incompleta no se puede enviar y se explica por qué (spike #595)", async () => {
    renderPantalla()
    const user = userEvent.setup()
    await user.type(screen.getByLabelText("Contraseña"), "cortita1234")

    expect(screen.getByRole("button", { name: "Crear cuenta" })).toBeDisabled()
    expect(
      screen.getByText("Completá los requisitos de la contraseña para continuar."),
    ).toBeInTheDocument()
  })

  it("email ya registrado (409) muestra el error en el propio formulario, sin navegar", async () => {
    renderPantalla()
    const user = userEvent.setup()

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(409, { detail: "El email ya está registrado." }),
    )

    await user.type(screen.getByLabelText("Nombre completo"), "Vale")
    await user.type(screen.getByLabelText("Email"), "ya-existe@fiuner.edu.ar")
    await user.type(screen.getByLabelText("Repetir email"), "ya-existe@fiuner.edu.ar")
    await user.type(screen.getByLabelText("Contraseña"), "Password#123x")
    await user.type(screen.getByLabelText("Confirmar contraseña"), "Password#123x")
    await user.click(screen.getByRole("button", { name: "Crear cuenta" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("El email ya está registrado.")
  })

  it("emails que no coinciden muestran error de cliente sin llamar al backend de autoregistro (hallazgo #5 de la UAT)", async () => {
    renderPantalla()
    const user = userEvent.setup()
    const llamadasPrevias = vi.mocked(fetch).mock.calls.length

    await user.type(screen.getByLabelText("Nombre completo"), "Vale")
    await user.type(screen.getByLabelText("Email"), "est2.uat@test.com")
    await user.type(screen.getByLabelText("Repetir email"), "est2.uar@test.com")
    await user.type(screen.getByLabelText("Contraseña"), "Password#123x")
    await user.type(screen.getByLabelText("Confirmar contraseña"), "Password#123x")
    await user.click(screen.getByRole("button", { name: "Crear cuenta" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("Los emails no coinciden.")
    await waitFor(() => expect(vi.mocked(fetch).mock.calls.length).toBe(llamadasPrevias))
  })

  it("contraseñas que no coinciden muestran error de cliente sin llamar al backend de autoregistro", async () => {
    renderPantalla()
    const user = userEvent.setup()
    const llamadasPrevias = vi.mocked(fetch).mock.calls.length

    await user.type(screen.getByLabelText("Nombre completo"), "Vale")
    await user.type(screen.getByLabelText("Email"), "vale@fiuner.edu.ar")
    await user.type(screen.getByLabelText("Repetir email"), "vale@fiuner.edu.ar")
    await user.type(screen.getByLabelText("Contraseña"), "Password#123x")
    await user.type(screen.getByLabelText("Confirmar contraseña"), "otra-password")
    await user.click(screen.getByRole("button", { name: "Crear cuenta" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("Las contraseñas no coinciden.")
    await waitFor(() => expect(vi.mocked(fetch).mock.calls.length).toBe(llamadasPrevias))
  })

  it("el link '‹ Elegir otro perfil' navega a /autoregistro", async () => {
    const user = userEvent.setup()
    renderPantalla()

    await user.click(screen.getByRole("link", { name: "‹ Elegir otro perfil" }))

    expect(await screen.findByText("Autoregistro perfil")).toBeInTheDocument()
  })
})
