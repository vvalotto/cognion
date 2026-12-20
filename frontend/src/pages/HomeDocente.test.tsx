import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, describe, expect, it } from "vitest"

import { HomeDocente } from "@/pages/HomeDocente"

function renderHomeDocente() {
  return render(
    <MemoryRouter initialEntries={["/"]}>
      <Routes>
        <Route path="/" element={<HomeDocente />} />
        <Route path="/materias" element={<p>Materias</p>} />
        <Route path="/actividad-evaluativa/materias" element={<p>Mis materias</p>} />
        <Route path="/analytics" element={<p>Reportes</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

describe("HomeDocente", () => {
  afterEach(() => {
    cleanup()
  })

  it("saluda por el nombre de la cuenta cuando el token lo trae", () => {
    const payload = btoa(JSON.stringify({ sub: "u1", nombre: "Ana Perez" }))
    localStorage.setItem(
      "cognion.session",
      JSON.stringify({ token: `x.${payload}.y`, rol: "docente" }),
    )

    renderHomeDocente()

    expect(screen.getByRole("heading", { name: "Hola, Ana Perez" })).toBeInTheDocument()
    localStorage.removeItem("cognion.session")
  })

  it("muestra el saludo genérico si el token no trae nombre", () => {
    renderHomeDocente()

    expect(screen.getByRole("heading", { name: "Hola, Docente" })).toBeInTheDocument()
  })

  it("muestra las 3 cards de acceso", () => {
    renderHomeDocente()

    expect(screen.getByText("Banco de Preguntas")).toBeInTheDocument()
    expect(screen.getByText("Actividades")).toBeInTheDocument()
    expect(screen.getByText("Reportes")).toBeInTheDocument()
  })

  it("navega a /materias al hacer clic en Banco de Preguntas", async () => {
    renderHomeDocente()
    const user = userEvent.setup()

    await user.click(screen.getByText("Banco de Preguntas"))

    expect(await screen.findByText("Materias")).toBeInTheDocument()
  })

  it("navega a /actividad-evaluativa/materias al hacer clic en Actividades", async () => {
    renderHomeDocente()
    const user = userEvent.setup()

    await user.click(screen.getByText("Actividades"))

    expect(await screen.findByText("Mis materias")).toBeInTheDocument()
  })

  it("navega con Enter cuando la card tiene foco", async () => {
    renderHomeDocente()
    const user = userEvent.setup()

    ;(screen.getByText("Reportes").closest('[role="button"]') as HTMLElement).focus()
    await user.keyboard("{Enter}")

    await waitFor(() => {
      expect(screen.queryByText("Banco de Preguntas")).not.toBeInTheDocument()
    })
  })
})
