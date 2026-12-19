import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { EstudiantesInscriptos } from "@/components/EstudiantesInscriptos"

const estudiantes = [
  { id: "e1", nombre: "Juan Benítez" },
  { id: "e2", nombre: "Lucía Acosta" },
]

function renderTabla(admiteBajas = true) {
  const onCambio = vi.fn()
  render(
    <EstudiantesInscriptos
      comisionId="c1"
      estudiantes={estudiantes}
      admiteBajas={admiteBajas}
      onCambio={onCambio}
    />,
  )
  return onCambio
}

async function confirmarBaja() {
  const user = userEvent.setup()
  await user.click(screen.getByRole("button", { name: "Dar de baja a Juan Benítez" }))
  await user.click(screen.getByRole("button", { name: "Dar de baja" }))
  return user
}

describe("EstudiantesInscriptos", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("muestra cuántos son y no ofrece la baja en una comisión cerrada", () => {
    renderTabla(false)

    expect(screen.getByText("Estudiantes inscriptos (2)")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: /Dar de baja/ })).not.toBeInTheDocument()
  })

  it("pide confirmación y, si se cancela, no llama a la API", async () => {
    renderTabla()
    const user = userEvent.setup()

    await user.click(screen.getByRole("button", { name: "Dar de baja a Juan Benítez" }))
    expect(screen.getByRole("dialog", { name: "¿Dar de baja a Juan Benítez?" })).toBeInTheDocument()
    await user.click(screen.getByRole("button", { name: "Cancelar" }))

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
    expect(fetch).not.toHaveBeenCalled()
  })

  it("da de baja, avisa y pide recargar", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(new Response(null, { status: 204 }))
    const onCambio = renderTabla()

    await confirmarBaja()

    expect(await screen.findByRole("status")).toHaveTextContent("Diste de baja a Juan Benítez.")
    const [url, init] = vi.mocked(fetch).mock.calls[0]
    expect(String(url)).toContain("/comisiones/c1/estudiantes/e1")
    expect(init?.method).toBe("DELETE")
    expect(onCambio).toHaveBeenCalled()
  })

  it("con una evaluación sin terminar explica por qué no se puede", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      new Response(
        JSON.stringify({ detail: { codigo: "tiene_evaluacion_sin_terminar", mensaje: "x" } }),
        { status: 409, headers: { "Content-Type": "application/json" } },
      ),
    )
    const onCambio = renderTabla()

    const user = await confirmarBaja()

    expect(
      await screen.findByRole("dialog", { name: "No se puede dar de baja a Juan Benítez todavía" }),
    ).toBeInTheDocument()
    expect(onCambio).not.toHaveBeenCalled()
    await user.click(screen.getByRole("button", { name: "Entendido" }))
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument())
  })

  it("ante otro error lo muestra y recarga la lista", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "La comisión está cerrada." }), {
        status: 422,
        headers: { "Content-Type": "application/json" },
      }),
    )
    const onCambio = renderTabla()

    await confirmarBaja()

    expect(await screen.findByRole("alert")).toHaveTextContent("La comisión está cerrada.")
    expect(onCambio).toHaveBeenCalled()
  })
})
