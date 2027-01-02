import { cleanup, screen, waitFor, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { montarEn } from "./_montar"
import { BRUNO, delResumen, error, resumen, servidorDePrueba } from "./_servidor-de-prueba"

const { guardarMock } = vi.hoisted(() => ({ guardarMock: vi.fn() }))
vi.mock("@/lib/guardar-archivo", () => ({ guardarArchivo: guardarMock }))

const RUTA = "/trabajos-practicos/t1/comisiones/c1/resumen"
const LEER = `GET ${RUTA}`
const celdas = (fila: HTMLElement) =>
  within(fila)
    .getAllByRole("cell")
    .map(({ textContent }) => textContent)

describe("ResumenTrabajoPractico", () => {
  beforeEach(() => guardarMock.mockReset())
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("muestra los totales y la nota de cada grupo, solo de lo cerrado", async () => {
    servidorDePrueba({ [LEER]: resumen() })
    montarEn(RUTA)

    const tabla = within(await screen.findByRole("table", { name: "Entregas por grupo" }))
    expect(celdas(tabla.getByRole("row", { name: /^Grupo 1/ }))).toEqual([
      "7,75, Alcanzado",
      "Sin cerrar",
      "–Anulada",
      "7,75",
    ])
    expect(celdas(tabla.getByRole("row", { name: /^Grupo 2/ }))).toEqual([
      "En revisión",
      "Sin cerrar",
      "–Anulada",
      "–",
    ])
    expect(screen.queryByText(/lo ves cuando pongas tu nota/)).not.toBeInTheDocument()
    expect(screen.getByText("1/4")).toBeInTheDocument()
    expect(screen.getByText("1/2")).toBeInTheDocument()
    expect(screen.getByText(/E3: Riesgos \(\*anulada\)/)).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Resumen" })).toHaveAttribute("aria-current", "page")
  })

  it("muestra de dónde sale cada nota final y qué no es definitivo", async () => {
    const pendiente = { nota: null, nivel: null, cerrada: false } as const
    servidorDePrueba({
      [LEER]: resumen({
        estudiantes: [
          delResumen(),
          delResumen({ ...BRUNO, cerrada: false }),
          delResumen({ id: "s3", nombre: "Carla", oral: null, oral_oculto: true, ...pendiente }),
          delResumen({ id: "s4", nombre: "Dora", oral: null, material: null, ...pendiente }),
          delResumen({
            id: "s5",
            nombre: "Elena",
            ausente: true,
            oral: null,
            nota: 4,
            nivel: "insuficiente",
          }),
        ],
      }),
    })
    montarEn(RUTA)

    const tabla = within(await screen.findByRole("table", { name: "Nota final por estudiante" }))
    expect(screen.getByText(/lo ves cuando pongas tu nota/)).toBeInTheDocument()
    const filas = tabla.getAllByRole("row").slice(1).map(celdas)
    expect(filas).toEqual([
      ["7,75", "8,00", "Superado", "8, Alcanzado"],
      ["7,75", "8,00", "Superado", "8, Alcanzadosin cerrar"],
      ["7,75", "Cargado", "Superado", "Pend."],
      ["7,75", "–", "–", "Pend."],
      ["7,75", "Aus.", "Superado", "4, Insuficiente"],
    ])
  })

  it("descarga el PDF y lleva al cierre de la comisión", async () => {
    servidorDePrueba({ [LEER]: resumen(), [`${LEER}.pdf`]: {} })
    montarEn(RUTA)

    await userEvent.click(await screen.findByRole("button", { name: "Exportar a PDF" }))

    await waitFor(() => expect(guardarMock).toHaveBeenCalledOnce())
    expect(guardarMock.mock.calls[0][1]).toBe("resumen-trabajos-practicos.pdf")
    expect(screen.getByRole("link", { name: "Ver el cierre de la comisión" })).toHaveAttribute(
      "href",
      "/actividad-evaluativa/comisiones/c1",
    )
  })

  it("dice si no se pudo descargar o cargar", async () => {
    servidorDePrueba({ [LEER]: resumen(), [`${LEER}.pdf`]: error(500, "Falló el PDF.") })
    montarEn(RUTA)
    await userEvent.click(await screen.findByRole("button", { name: "Exportar a PDF" }))
    expect(await screen.findByRole("alert")).toHaveTextContent("Falló el PDF.")
    expect(guardarMock).not.toHaveBeenCalled()
    cleanup()

    servidorDePrueba({ [LEER]: error(500, "x") })
    montarEn(RUTA)
    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudo cargar el resumen.")
  })

  it("sin grupos no muestra tablas vacías", async () => {
    servidorDePrueba({ [LEER]: resumen({ grupos: [], estudiantes: [] }) })
    montarEn(RUTA)

    expect(await screen.findByText("Todavía no hay grupos en la comisión.")).toBeInTheDocument()
    expect(screen.queryByRole("table")).not.toBeInTheDocument()
  })
})
