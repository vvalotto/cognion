import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it } from "vitest"

import { AppLayout } from "@/layouts/AppLayout"
import { clearSession, setSession } from "@/lib/session"

function renderAppLayout(ruta = "/") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="*" element={<p>contenido</p>} />
        </Route>
      </Routes>
    </MemoryRouter>
  )
}

describe("AppLayout (integración)", () => {
  beforeEach(() => {
    clearSession()
  })

  afterEach(() => {
    cleanup()
  })

  it("muestra el rol del usuario autenticado en el header", () => {
    setSession({ token: "t", rol: "administrador" })

    renderAppLayout()

    expect(screen.getByText("Administrador")).toBeInTheDocument()
  })

  it("no muestra información de usuario sin sesión activa", () => {
    renderAppLayout()

    expect(screen.queryByText("Administrador")).not.toBeInTheDocument()
    expect(screen.queryByText("Docente")).not.toBeInTheDocument()
  })

  it("renderiza el contenido anidado vía Outlet", () => {
    renderAppLayout()

    expect(screen.getByText("contenido")).toBeInTheDocument()
  })

  it("en la pantalla de evaluar un trabajo práctico no muestra el menú ni el pie", () => {
    setSession({ token: "t", rol: "docente" })
    renderAppLayout("/trabajos-practicos")
    expect(screen.getByRole("navigation")).toBeInTheDocument()
    cleanup()

    renderAppLayout("/trabajos-practicos/t1/comisiones/c1/grupos/g1/entregas/e1/evaluacion")
    expect(screen.getByText("contenido")).toBeInTheDocument()
    expect(screen.queryByRole("navigation")).not.toBeInTheDocument()
    expect(screen.queryByRole("contentinfo")).not.toBeInTheDocument()
  })

  it("muestra la marca institucional y la barra superior", () => {
    renderAppLayout()

    expect(screen.getByText("Cognión")).toBeInTheDocument()
    expect(screen.getByText("FACULTAD DE INGENIERÍA · UNER")).toBeInTheDocument()
  })

  it("muestra las iniciales del rol en el avatar", () => {
    setSession({ token: "t", rol: "administrador" })

    renderAppLayout()

    expect(screen.getByText("AD")).toBeInTheDocument()
  })

  it("muestra el menú de navegación con sesión activa", () => {
    setSession({ token: "t", rol: "administrador" })

    renderAppLayout()

    expect(screen.getByText("Materias")).toBeInTheDocument()
    expect(screen.getByText("Cuentas")).toBeInTheDocument()
  })

  it("no muestra el menú de navegación sin sesión activa", () => {
    renderAppLayout()

    expect(screen.queryByText("Cuentas")).not.toBeInTheDocument()
  })

  it("muestra el menú correspondiente al rol Docente", () => {
    setSession({ token: "t", rol: "docente" })

    renderAppLayout()

    expect(screen.getByText("Banco de Preguntas")).toBeInTheDocument()
    expect(screen.queryByText("Cuentas")).not.toBeInTheDocument()
  })

  it("abre el menú de usuario desde el header y ofrece Cambiar contraseña y Cerrar sesión", async () => {
    const user = userEvent.setup()
    setSession({ token: "t", rol: "docente" })

    renderAppLayout()

    await user.click(screen.getByRole("button", { name: /Docente/ }))

    expect(await screen.findByText("🔑 Cambiar contraseña")).toBeInTheDocument()
    expect(screen.getByText("↩ Cerrar sesión")).toBeInTheDocument()
  })
})
