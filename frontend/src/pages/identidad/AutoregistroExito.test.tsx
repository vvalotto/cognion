import { cleanup, render, screen } from "@testing-library/react"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, describe, expect, it } from "vitest"

import { AutoregistroEstudianteExito, AutoregistroExito } from "@/pages/identidad/AutoregistroExito"

describe("AutoregistroExito", () => {
  afterEach(() => {
    cleanup()
  })

  it("muestra el mensaje de confirmación y el link a login", () => {
    render(
      <MemoryRouter initialEntries={["/autoregistro/exito"]}>
        <Routes>
          <Route path="/autoregistro/exito" element={<AutoregistroExito />} />
          <Route path="/login" element={<p>Login</p>} />
        </Routes>
      </MemoryRouter>
    )

    expect(
      screen.getByText("Tu cuenta ya está activa. Iniciá sesión para continuar.")
    ).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Iniciar sesión" })).toHaveAttribute("href", "/login")
  })

  it("al estudiante le dice que le falta anotarse en sus materias (US-13.2.1)", () => {
    render(
      <MemoryRouter>
        <AutoregistroEstudianteExito />
      </MemoryRouter>
    )

    expect(screen.getByText("Tu cuenta fue creada.")).toBeInTheDocument()
    expect(screen.getByText("Falta un paso")).toBeInTheDocument()
    expect(screen.getByText("Mis materias")).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Iniciar sesión" })).toHaveAttribute("href", "/login")
  })
})
