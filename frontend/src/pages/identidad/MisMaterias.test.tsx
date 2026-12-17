import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

const { listarMock, anotarseMock } = vi.hoisted(() => ({
  listarMock: vi.fn(),
  anotarseMock: vi.fn(),
}))
vi.mock("@/lib/identidad-estudiante-api", () => ({
  listarComisionesDelEstudiante: listarMock,
  anotarse: anotarseMock,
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
    listarMock.mockResolvedValue({ cursando: [], abiertas: [comision({})] })
  })
  afterEach(cleanup)

  it("muestra las comisiones abiertas con materia, horario y docente", async () => {
    render(<MisMaterias />)

    expect(await screen.findByText("Ingeniería de Software")).toBeInTheDocument()
    expect(screen.getByText("Lunes 18 a 21")).toBeInTheDocument()
    expect(screen.getByText("Docente: Ana Ruiz")).toBeInTheDocument()
    expect(screen.getByText("Todavía no te anotaste en ninguna comisión.")).toBeInTheDocument()
  })

  it("sin nada para ofrecer lo dice", async () => {
    listarMock.mockResolvedValue({ cursando: [], abiertas: [] })
    render(<MisMaterias />)

    expect(await screen.findByText("No hay otras comisiones abiertas por ahora.")).toBeInTheDocument()
  })

  it("lo que cursa aparece con la etiqueta Cursando y sin botón", async () => {
    listarMock.mockResolvedValue({ cursando: [comision({})], abiertas: [] })
    render(<MisMaterias />)

    expect(await screen.findByText("Cursando", { selector: "span" })).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Anotarme" })).not.toBeInTheDocument()
  })

  it("otra comisión de una materia que ya cursa se muestra sin botón", async () => {
    listarMock.mockResolvedValue({
      cursando: [],
      abiertas: [comision({ ya_cursa_la_materia: true })],
    })
    render(<MisMaterias />)

    expect(await screen.findByText("Ya cursás esta materia.")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Anotarme" })).not.toBeInTheDocument()
  })

  it("con dos docentes los nombra a los dos", async () => {
    listarMock.mockResolvedValue({
      cursando: [],
      abiertas: [comision({ docentes: ["Ana Ruiz", "Luis Paz"] })],
    })
    render(<MisMaterias />)

    expect(await screen.findByText("Docentes: Ana Ruiz, Luis Paz")).toBeInTheDocument()
  })

  it("pide confirmación y cancelar no anota", async () => {
    const user = userEvent.setup()
    render(<MisMaterias />)

    await user.click(await screen.findByRole("button", { name: "Anotarme" }))
    expect(screen.getByRole("dialog", { name: "Anotarme en Ingeniería de Software" })).toBeInTheDocument()

    await user.click(screen.getByRole("button", { name: "Cancelar" }))
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
    expect(anotarseMock).not.toHaveBeenCalled()
  })

  it("Escape cierra el diálogo", async () => {
    const user = userEvent.setup()
    render(<MisMaterias />)

    await user.click(await screen.findByRole("button", { name: "Anotarme" }))
    await user.keyboard("{Escape}")

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
  })

  it("al confirmar anota, avisa y recarga la lista", async () => {
    anotarseMock.mockResolvedValue(undefined)
    const user = userEvent.setup()
    render(<MisMaterias />)

    await user.click(await screen.findByRole("button", { name: "Anotarme" }))
    listarMock.mockResolvedValue({ cursando: [comision({})], abiertas: [] })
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
    render(<MisMaterias />)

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
    render(<MisMaterias />)

    await user.click(await screen.findByRole("button", { name: "Reintentar" }))

    expect(await screen.findByText("Ingeniería de Software")).toBeInTheDocument()
  })
})
