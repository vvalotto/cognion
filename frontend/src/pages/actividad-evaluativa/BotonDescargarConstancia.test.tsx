import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

const { guardarMock } = vi.hoisted(() => ({ guardarMock: vi.fn() }))
vi.mock("@/lib/guardar-archivo", () => ({ guardarArchivo: guardarMock }))

import { BotonDescargarConstancia } from "@/pages/actividad-evaluativa/BotonDescargarConstancia"

function pdf(nombre: string | null = 'attachment; filename="evaluacion-parcial.pdf"'): Response {
  return new Response("%PDF-x", {
    status: 200,
    headers: nombre ? { "Content-Disposition": nombre } : {},
  })
}

describe("BotonDescargarConstancia", () => {
  beforeEach(() => {
    guardarMock.mockClear()
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("descarga el PDF, lo guarda con el nombre del servidor y avisa", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(pdf())
    render(<BotonDescargarConstancia evaluacionId="ev-1" />)

    await userEvent.click(screen.getByRole("button", { name: "Descargar PDF" }))

    expect(await screen.findByRole("status")).toHaveTextContent("Se descargó evaluacion-parcial.pdf")
    expect(String(vi.mocked(fetch).mock.calls[0][0])).toContain("/evaluaciones/ev-1/constancia")
    expect(guardarMock).toHaveBeenCalledWith(expect.anything(), "evaluacion-parcial.pdf")
  })

  it("sin nombre del servidor usa evaluacion.pdf", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(pdf(null))
    render(<BotonDescargarConstancia evaluacionId="ev-1" />)

    await userEvent.click(screen.getByRole("button", { name: "Descargar PDF" }))

    await waitFor(() => expect(guardarMock).toHaveBeenCalledWith(expect.anything(), "evaluacion.pdf"))
  })

  it("mientras prepara el PDF el botón queda deshabilitado", async () => {
    vi.mocked(fetch).mockReturnValueOnce(new Promise(() => {}))
    render(<BotonDescargarConstancia evaluacionId="ev-1" />)

    await userEvent.click(screen.getByRole("button", { name: "Descargar PDF" }))

    expect(await screen.findByRole("button", { name: "Preparando PDF…" })).toBeDisabled()
  })

  it("si falla avisa y deja reintentar", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(new Response(null, { status: 500 })).mockResolvedValueOnce(pdf())
    render(<BotonDescargarConstancia evaluacionId="ev-1" />)

    await userEvent.click(screen.getByRole("button", { name: "Descargar PDF" }))
    expect(await screen.findByRole("alert")).toHaveTextContent("No pudimos preparar el PDF")
    expect(guardarMock).not.toHaveBeenCalled()

    await userEvent.click(screen.getByRole("button", { name: "Descargar PDF" }))
    expect(await screen.findByRole("status")).toBeInTheDocument()
    expect(screen.queryByRole("alert")).not.toBeInTheDocument()
  })
})
