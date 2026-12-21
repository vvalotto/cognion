import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes, useLocation } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

const { listarMock, anotarseMock, dejarMock, cambiarMock } = vi.hoisted(() => ({
  listarMock: vi.fn(),
  anotarseMock: vi.fn(),
  dejarMock: vi.fn(),
  cambiarMock: vi.fn(),
}))
vi.mock("@/lib/identidad-estudiante-api", () => ({
  listarComisionesDelEstudiante: listarMock,
  anotarse: anotarseMock,
  dejarLaMateria: dejarMock,
  cambiarDeComision: cambiarMock,
}))

import { ApiError } from "@/lib/api-client"
import { MisMaterias } from "@/pages/identidad/MisMaterias"

function comision(cambios: object) {
  return {
    id: "c1",
    materia_id: "m1",
    materia: "Ingeniería de Software",
    horario: "Lunes 18 a 21",
    docentes: ["Ana Ruiz"],
    ya_cursa_la_materia: false,
    ...cambios,
  }
}

describe("MisMaterias (US-13.2.2)", () => {
  beforeEach(() => {
    listarMock.mockReset()
    anotarseMock.mockReset()
    listarMock.mockResolvedValue({ anteriores: [], cursando: [], abiertas: [comision({})] })
  })
  afterEach(cleanup)

  it("muestra las comisiones abiertas con materia, horario y docente", async () => {
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    expect(await screen.findByText("Ingeniería de Software")).toBeInTheDocument()
    expect(screen.getByText("Lunes 18 a 21")).toBeInTheDocument()
    expect(screen.getByText("Docente: Ana Ruiz")).toBeInTheDocument()
    expect(screen.getByText("Todavía no te anotaste en ninguna comisión.")).toBeInTheDocument()
  })

  it("sin nada para ofrecer lo dice", async () => {
    listarMock.mockResolvedValue({ anteriores: [], cursando: [], abiertas: [] })
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    expect(await screen.findByText("No hay otras comisiones abiertas por ahora.")).toBeInTheDocument()
  })

  it("lo que cursa aparece con la etiqueta Cursando y sin botón", async () => {
    listarMock.mockResolvedValue({ anteriores: [], cursando: [comision({})], abiertas: [] })
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    expect(await screen.findByText("Cursando", { selector: "span" })).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Anotarme" })).not.toBeInTheDocument()
  })

  it("otra comisión de una materia cursada, sin la de origen a la vista, va sin botón", async () => {
    listarMock.mockResolvedValue({
      anteriores: [],
      cursando: [],
      abiertas: [comision({ ya_cursa_la_materia: true })],
    })
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    expect(
      await screen.findByText("Ya cursás esta materia. Podés pasarte a otra comisión."),
    ).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Anotarme" })).not.toBeInTheDocument()
  })

  it("con dos docentes los nombra a los dos", async () => {
    listarMock.mockResolvedValue({
      anteriores: [],
      cursando: [],
      abiertas: [comision({ docentes: ["Ana Ruiz", "Luis Paz"] })],
    })
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    expect(await screen.findByText("Docentes: Ana Ruiz, Luis Paz")).toBeInTheDocument()
  })

  it("pide confirmación y cancelar no anota", async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await user.click(await screen.findByRole("button", { name: "Anotarme" }))
    expect(screen.getByRole("dialog", { name: "Anotarme en Ingeniería de Software" })).toBeInTheDocument()

    await user.click(screen.getByRole("button", { name: "Cancelar" }))
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
    expect(anotarseMock).not.toHaveBeenCalled()
  })

  it("Escape cierra el diálogo", async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await user.click(await screen.findByRole("button", { name: "Anotarme" }))
    await user.keyboard("{Escape}")

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
  })

  it("al confirmar anota, avisa y recarga la lista", async () => {
    anotarseMock.mockResolvedValue(undefined)
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await user.click(await screen.findByRole("button", { name: "Anotarme" }))
    listarMock.mockResolvedValue({ anteriores: [], cursando: [comision({})], abiertas: [] })
    const dialogo = screen.getByRole("dialog")
    await user.click(
      [...dialogo.querySelectorAll("button")].find((b) => b.textContent === "Anotarme")!,
    )

    expect(anotarseMock).toHaveBeenCalledWith("c1")
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Listo, ya estás cursando Ingeniería de Software.",
    )
    expect(await screen.findByText("No hay otras comisiones abiertas por ahora.")).toBeInTheDocument()
  })

  it.each([
    [new ApiError(422, "La comisión está cerrada."), "La comisión está cerrada."],
    [new TypeError("Failed to fetch"), "No pudimos anotarte. Revisá tu conexión e intentá de nuevo."],
  ])("si falla muestra el mensaje y recarga", async (falla, mensaje) => {
    anotarseMock.mockRejectedValue(falla)
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await user.click(await screen.findByRole("button", { name: "Anotarme" }))
    const dialogo = screen.getByRole("dialog")
    await user.click(
      [...dialogo.querySelectorAll("button")].find((b) => b.textContent === "Anotarme")!,
    )

    expect(await screen.findByRole("alert")).toHaveTextContent(mensaje)
    expect(listarMock).toHaveBeenCalledTimes(2)
  })

  it("si no carga ofrece reintentar", async () => {
    listarMock.mockRejectedValueOnce(new Error("red"))
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await user.click(await screen.findByRole("button", { name: "Reintentar" }))

    expect(await screen.findByText("Ingeniería de Software")).toBeInTheDocument()
  })
})

describe("MisMaterias: dejar y cambiar (US-13.2.3)", () => {
  const lunes = comision({ ya_cursa_la_materia: true })
  const martes = comision({
    id: "c2",
    horario: "Martes 8 a 12",
    docentes: ["Luis Paz"],
    ya_cursa_la_materia: true,
  })

  beforeEach(() => {
    listarMock.mockReset()
    dejarMock.mockReset()
    cambiarMock.mockReset()
    listarMock.mockResolvedValue({ cursando: [lunes], abiertas: [martes], anteriores: [] })
  })
  afterEach(cleanup)

  async function abrirYConfirmar(boton: string, confirmacion: string) {
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )
    await user.click(await screen.findByRole("button", { name: boton }))
    const dialogo = screen.getByRole("dialog")
    await user.click(
      [...dialogo.querySelectorAll("button")].find((b) => b.textContent === confirmacion)!,
    )
  }

  it("dejar la materia pide confirmación con lo que implica", async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await user.click(await screen.findByRole("button", { name: "Dejar la materia" }))

    const dialogo = screen.getByRole("dialog", { name: "Dejar Ingeniería de Software" })
    expect(dialogo).toHaveTextContent("Lo que ya rendiste no se borra")
    expect(dejarMock).not.toHaveBeenCalled()
  })

  it("al confirmar da la baja y avisa", async () => {
    dejarMock.mockResolvedValue(undefined)

    await abrirYConfirmar("Dejar la materia", "Dejar la materia")

    expect(dejarMock).toHaveBeenCalledWith("c1")
    expect(await screen.findByRole("status")).toHaveTextContent("Dejaste Ingeniería de Software.")
  })

  it("cambiarme muestra de dónde sale y a dónde va", async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await user.click(await screen.findByRole("button", { name: "Cambiarme a esta" }))

    const dialogo = screen.getByRole("dialog", {
      name: "Cambiar de comisión en Ingeniería de Software",
    })
    expect(dialogo).toHaveTextContent("Dejás:Lunes 18 a 21 · Ana Ruiz")
    expect(dialogo).toHaveTextContent("Pasás a:Martes 8 a 12 · Luis Paz")
  })

  it("al confirmar cambia a la comisión de destino y avisa", async () => {
    cambiarMock.mockResolvedValue(undefined)

    await abrirYConfirmar("Cambiarme a esta", "Cambiarme")

    expect(cambiarMock).toHaveBeenCalledWith("c2")
    expect(await screen.findByRole("status")).toHaveTextContent("Listo, cambiaste de comisión.")
  })

  const sinTerminar = (actividades: string[]) =>
    new ApiError(409, "x", { codigo: "tiene_evaluacion_sin_terminar", mensaje: "x", actividades })

  it.each([
    ["Dejar la materia", "Dejar la materia", ["Parcial 1"],
      "Tenés sin terminar Parcial 1. Terminala antes de dejar la materia."],
    ["Cambiarme a esta", "Cambiarme", ["Parcial 1", "TP 2"],
      "Tenés sin terminar Parcial 1, TP 2. Terminalas antes de cambiar de comisión."],
  ])("con una evaluación a medias lo dice (%s)", async (boton, confirmar, titulos, mensaje) => {
    dejarMock.mockRejectedValue(sinTerminar(titulos))
    cambiarMock.mockRejectedValue(sinTerminar(titulos))

    await abrirYConfirmar(boton, confirmar)

    expect(await screen.findByRole("alert")).toHaveTextContent(mensaje)
    expect(listarMock).toHaveBeenCalledTimes(2)
  })

  it.each([
    ["Dejar la materia", "Dejar la materia",
      "No pudimos dar de baja la materia. Revisá tu conexión e intentá de nuevo."],
    ["Cambiarme a esta", "Cambiarme",
      "No pudimos cambiarte de comisión. Revisá tu conexión e intentá de nuevo."],
  ])("sin conexión lo dice (%s)", async (boton, confirmar, mensaje) => {
    dejarMock.mockRejectedValue(new TypeError("Failed to fetch"))
    cambiarMock.mockRejectedValue(new TypeError("Failed to fetch"))

    await abrirYConfirmar(boton, confirmar)

    expect(await screen.findByRole("alert")).toHaveTextContent(mensaje)
  })

  it("sin cursadas anteriores no muestra la sección", async () => {
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    await screen.findByRole("button", { name: "Dejar la materia" })
    expect(screen.queryByText("Cursadas anteriores")).not.toBeInTheDocument()
  })

  it.each([
    ["la_dejaste", "2026-05-15T12:00:00Z", "La dejaste", "La dejaste en mayo de 2026"],
    ["cerrada", "2026-07-15T12:00:00Z", "Cerrada", "Cerrada en julio de 2026"],
  ])("muestra una cursada anterior (%s)", async (motivo, fecha, etiqueta, linea) => {
    listarMock.mockResolvedValue({
      cursando: [],
      abiertas: [],
      anteriores: [
        { id: "v1", materia_id: "m9", materia: "Gestión de Proyectos", horario: "Jueves 14 a 18", docentes: ["Ana Ruiz"], motivo, fecha },
      ],
    })
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    expect(await screen.findByText(etiqueta)).toBeInTheDocument()
    expect(screen.getByText(linea)).toBeInTheDocument()
    expect(screen.getByText("Jueves 14 a 18 · Ana Ruiz")).toBeInTheDocument()
    expect(screen.getByText("Solo consulta: no se puede rendir.")).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Ver mi desempeño" })).toBeInTheDocument()
  })

  it("«Ver mi desempeño» abre Mi desempeño con esa comisión elegida (US-13.2.4)", async () => {
    listarMock.mockResolvedValue({
      cursando: [],
      abiertas: [],
      anteriores: [
        { id: "v1", materia_id: "m9", materia: "Gestión", horario: "Jueves", docentes: [], motivo: "cerrada", fecha: null },
      ],
    })
    function Destino() {
      const ubicacion = useLocation()
      return <p>{`${ubicacion.pathname}${ubicacion.search}`}</p>
    }
    render(
      <MemoryRouter initialEntries={["/mis-materias"]}>
        <Routes>
          <Route path="/mis-materias" element={<MisMaterias />} />
          <Route path="/analytics/mi-desempeno" element={<Destino />} />
        </Routes>
      </MemoryRouter>,
    )

    await userEvent.setup().click(await screen.findByRole("button", { name: "Ver mi desempeño" }))

    expect(await screen.findByText("/analytics/mi-desempeno?comision=v1")).toBeInTheDocument()
  })

  it("una cursada anterior sin fecha no inventa una", async () => {
    listarMock.mockResolvedValue({
      cursando: [],
      abiertas: [],
      anteriores: [
        { id: "v1", materia_id: "m9", materia: "Gestión", horario: "Jueves", docentes: [], motivo: "cerrada", fecha: null },
      ],
    })
    render(
      <MemoryRouter>
        <MisMaterias />
      </MemoryRouter>,
    )

    expect(await screen.findByText("Cerrada")).toBeInTheDocument()
    expect(screen.queryByText(/Cerrada en/)).not.toBeInTheDocument()
  })
})
