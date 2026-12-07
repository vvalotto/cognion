import { cleanup, render, screen, waitFor, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

const { guardarMock } = vi.hoisted(() => ({ guardarMock: vi.fn() }))
vi.mock("@/lib/guardar-archivo", () => ({ guardarArchivo: guardarMock }))

import { ResultadoFinalComision } from "@/pages/actividad-evaluativa/ResultadoFinalComision"

function resultado(sesiones: unknown[] = [{ id: "s1", finalizada_en: "2026-11-23T20:00:00Z" }]): Response {
  return new Response(
    JSON.stringify({
      comision_id: "c1",
      materia_nombre: "Ingeniería de Software",
      horario: "Lunes 18:00",
      cerrada_en: "2026-12-03T21:42:00Z",
      cerrada_por_nombre: "Víctor Valotto",
      politica_id: "ponderada-v1",
      peso_evaluaciones: 0.5,
      no_realizada_cuenta_cero: true,
      calculado_en: "2026-12-03T21:50:00Z",
      actividades: [{ id: "a1", titulo: "Unidad 1" }],
      sesiones,
      filas: [
        { estudiante_id: "e1", nombre: "Acosta, María", evaluaciones: 8.3, en_vivo: 10, final: 9.2 },
        { estudiante_id: "e2", nombre: "Echeverría, Ana", evaluaciones: 7, en_vivo: null, final: 7 },
      ],
    }),
    { status: 200, headers: { "Content-Type": "application/json" } },
  )
}

function pdf(): Response {
  return new Response("%PDF-x", {
    status: 200,
    headers: { "Content-Disposition": 'attachment; filename="reporte-comision-lunes-18-00.pdf"' },
  })
}

describe("ResultadoFinalComision", () => {
  beforeEach(() => {
    guardarMock.mockClear()
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("muestra la tabla con una decimal con coma y guion cuando el componente no existe", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(resultado())
    render(<ResultadoFinalComision comisionId="c1" />)

    const fila = (await screen.findByText("Acosta, María")).closest("tr") as HTMLElement
    expect(within(fila).getByText("8,3")).toBeInTheDocument()
    expect(within(fila).getByText("10,0")).toBeInTheDocument()
    expect(within(fila).getByText("9,2")).toBeInTheDocument()
    const sinVivo = (await screen.findByText("Echeverría, Ana")).closest("tr") as HTMLElement
    expect(within(sinVivo).getByLabelText("sin dato")).toBeInTheDocument()
    expect(String(vi.mocked(fetch).mock.calls[0][0])).toContain("/analytics/comisiones/c1/resultado-final")
    expect(screen.getByText(/ponderada-v1/)).toHaveTextContent("evaluaciones 50 % + sesiones en vivo 50 %")
  })

  it("mientras calcula el botón dice Calculando y está deshabilitado", () => {
    vi.mocked(fetch).mockReturnValueOnce(new Promise(() => {}))
    render(<ResultadoFinalComision comisionId="c1" />)

    expect(screen.getByRole("button", { name: "Calculando…" })).toBeDisabled()
  })

  it("descarga el reporte y lo guarda con el nombre del servidor", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(resultado()).mockResolvedValueOnce(pdf())
    render(<ResultadoFinalComision comisionId="c1" />)

    await userEvent.click(await screen.findByRole("button", { name: "Descargar reporte PDF" }))

    await waitFor(() =>
      expect(guardarMock).toHaveBeenCalledWith(expect.anything(), "reporte-comision-lunes-18-00.pdf"),
    )
    expect(String(vi.mocked(fetch).mock.calls[1][0])).toContain("/resultado-final/reporte.pdf")
  })

  it("si falla la descarga avisa", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(resultado())
      .mockResolvedValueOnce(new Response(null, { status: 500 }))
    render(<ResultadoFinalComision comisionId="c1" />)

    await userEvent.click(await screen.findByRole("button", { name: "Descargar reporte PDF" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("No pudimos preparar el PDF")
  })

  it("si el cálculo falla muestra el error y reintenta", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "x" }), { status: 500 }))
      .mockResolvedValueOnce(resultado())
    render(<ResultadoFinalComision comisionId="c1" />)

    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudo calcular el resultado")
    await userEvent.click(screen.getByRole("button", { name: "Reintentar" }))

    expect(await screen.findByText("Acosta, María")).toBeInTheDocument()
  })

  it("una comisión sin estudiantes lo dice y deja el botón deshabilitado", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "sin estudiantes" }), {
        status: 422,
        headers: { "Content-Type": "application/json" },
      }),
    )
    render(<ResultadoFinalComision comisionId="c1" />)

    expect(await screen.findByText(/no tiene estudiantes/)).toBeInTheDocument()
    expect(screen.getByRole("button", { name: /Descargar reporte PDF|Calculando/ })).toBeDisabled()
  })

  it("sin sesiones en vivo lo aclara", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(resultado([]))
    render(<ResultadoFinalComision comisionId="c1" />)

    expect(await screen.findByText(/no tuvo sesiones en vivo/)).toBeInTheDocument()
  })
})
