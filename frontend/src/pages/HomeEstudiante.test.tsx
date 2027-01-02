import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

const { listarMisMateriasMock, listarComisionesMock } = vi.hoisted(() => ({
  listarMisMateriasMock: vi.fn(),
  listarComisionesMock: vi.fn(),
}))
vi.mock("@/lib/identidad-estudiante-api", () => ({
  listarMisMaterias: listarMisMateriasMock,
  listarComisionesDelEstudiante: listarComisionesMock,
}))

import { HomeEstudiante } from "@/pages/HomeEstudiante"

function renderHomeEstudiante() {
  return render(
    <MemoryRouter initialEntries={["/"]}>
      <Routes>
        <Route path="/" element={<HomeEstudiante />} />
        <Route path="/mis-materias" element={<p>Pantalla de Mis materias</p>} />
        <Route path="/mis-trabajos-practicos" element={<p>Entrada a TP</p>} />
        <Route path="/mis-actividades" element={<p>Pantalla de Mis actividades</p>} />
        <Route path="/analytics/mi-desempeno" element={<p>Mi desempeño</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

describe("HomeEstudiante", () => {
  beforeEach(() => {
    listarMisMateriasMock.mockReset()
    listarComisionesMock.mockReset()
    listarComisionesMock.mockResolvedValue({ cursando: [], abiertas: [] })
    listarMisMateriasMock.mockResolvedValue([{ id: "mat-1", nombre: "Ingeniería de Software" }])
  })

  afterEach(() => {
    cleanup()
  })

  it("sin inscripciones muestra el estado vacío y no los accesos (US-13.2.1)", async () => {
    listarMisMateriasMock.mockResolvedValue([])
    renderHomeEstudiante()

    expect(await screen.findByText("Todavía no cursás ninguna materia")).toBeInTheDocument()
    expect(screen.getByText("Tu cuenta está lista.")).toBeInTheDocument()
    expect(screen.queryByText("Mis Actividades")).not.toBeInTheDocument()
  })

  it("mientras carga no muestra ni los accesos ni el estado vacío", () => {
    listarMisMateriasMock.mockReturnValue(new Promise(() => {}))
    renderHomeEstudiante()

    expect(screen.queryByText("Mis Actividades")).not.toBeInTheDocument()
    expect(screen.queryByText("Todavía no cursás ninguna materia")).not.toBeInTheDocument()
  })

  it("si la consulta de materias falla muestra los accesos", async () => {
    listarMisMateriasMock.mockRejectedValue(new Error("red"))
    renderHomeEstudiante()

    expect(await screen.findByText("Mis Actividades")).toBeInTheDocument()
  })

  it("el estado vacío lleva a Mis materias (US-13.2.2)", async () => {
    listarMisMateriasMock.mockResolvedValue([])
    renderHomeEstudiante()

    await userEvent.setup().click(await screen.findByRole("button", { name: "Ir a Mis materias" }))

    expect(await screen.findByText("Pantalla de Mis materias")).toBeInTheDocument()
  })

  it.each([
    [["m1"], "Estás cursando 1 materia."],
    [["m1", "m2"], "Estás cursando 2 materias."],
    [[], "Accesos directos a tus áreas."],
  ])("con comisiones abiertas de %j dice «%s» (US-13.2.2)", async (materias, texto) => {
    listarComisionesMock.mockResolvedValue({
      cursando: materias.map((materia_id) => ({ materia_id })),
      abiertas: [],
    })
    renderHomeEstudiante()

    expect(await screen.findByText(texto)).toBeInTheDocument()
  })

  it("el acceso a Mis materias lleva a esa pantalla (US-13.2.2)", async () => {
    renderHomeEstudiante()

    await userEvent.setup().click(await screen.findByText("Mis materias"))

    expect(await screen.findByText("Pantalla de Mis materias")).toBeInTheDocument()
  })

  it("saluda por el nombre de la cuenta cuando el token lo trae", () => {
    const payload = btoa(JSON.stringify({ sub: "u1", nombre: "Ana Perez" }))
    localStorage.setItem(
      "cognion.session",
      JSON.stringify({ token: `x.${payload}.y`, rol: "estudiante" }),
    )

    renderHomeEstudiante()

    expect(screen.getByRole("heading", { name: "Hola, Ana Perez" })).toBeInTheDocument()
    localStorage.removeItem("cognion.session")
  })

  it("muestra el saludo genérico si el token no trae nombre", () => {
    renderHomeEstudiante()

    expect(screen.getByRole("heading", { name: "Hola, Estudiante" })).toBeInTheDocument()
  })

  it("muestra las 4 cards de acceso", async () => {
    renderHomeEstudiante()

    expect(await screen.findByText("Mis Actividades")).toBeInTheDocument()
    expect(screen.getByText("Mi Desempeño")).toBeInTheDocument()
  })

  it("navega a /mis-trabajos-practicos al hacer clic en Trabajos prácticos", async () => {
    renderHomeEstudiante()

    await userEvent.setup().click(await screen.findByText("Trabajos prácticos"))

    expect(await screen.findByText("Entrada a TP")).toBeInTheDocument()
  })

  it("navega a /mis-actividades al hacer clic en Mis Actividades", async () => {
    renderHomeEstudiante()
    const user = userEvent.setup()

    await user.click(await screen.findByText("Mis Actividades"))

    expect(await screen.findByText("Pantalla de Mis actividades")).toBeInTheDocument()
  })

  it("navega a /analytics/mi-desempeno al hacer clic en Mi Desempeño", async () => {
    renderHomeEstudiante()
    const user = userEvent.setup()

    await user.click(await screen.findByText("Mi Desempeño"))

    expect(await screen.findByText("Mi desempeño")).toBeInTheDocument()
  })

  it("navega con Enter cuando la card tiene foco", async () => {
    renderHomeEstudiante()
    const user = userEvent.setup()

    ;((await screen.findByText("Mis Actividades")).closest('[role="button"]') as HTMLElement).focus()
    await user.keyboard("{Enter}")

    await waitFor(() => {
      expect(screen.queryByText("Mi Desempeño")).not.toBeInTheDocument()
    })
  })
})
