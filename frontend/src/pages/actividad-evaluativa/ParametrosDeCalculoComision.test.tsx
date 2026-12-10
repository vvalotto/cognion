import { cleanup, render, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { ParametrosDeCalculoComision } from "@/pages/actividad-evaluativa/ParametrosDeCalculoComision"

function respuesta(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

const parametros = (peso = 0.5, cero = true) =>
  respuesta(200, { peso_evaluaciones: peso, no_realizada_cuenta_cero: cero })

const vistaPrevia = () =>
  respuesta(200, {
    filas: [
      { estudiante_id: "e1", nombre: "Acosta, María", evaluaciones: 8, en_vivo: 5, final: 7.1 },
      { estudiante_id: "e2", nombre: "Benítez, Lucas", evaluaciones: null, en_vivo: 10, final: 10 },
    ],
  })

async function montar() {
  render(<ParametrosDeCalculoComision comisionId="c1" />)
  return await screen.findByLabelText("Peso de las evaluaciones (%)")
}

function cuerpoDelPedido(indice: number) {
  return JSON.parse(String(vi.mocked(fetch).mock.calls[indice][1]?.body))
}

describe("ParametrosDeCalculoComision", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("muestra los parámetros vigentes como porcentaje", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(parametros())
    const peso = await montar()

    expect(peso).toHaveValue("50")
    expect(screen.getByLabelText("Cuenta 0 en el promedio")).toBeChecked()
    expect(screen.getByText("50 %")).toBeInTheDocument()
  })

  it("guarda lo escrito como peso entre 0 y 1 y lo confirma", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(parametros())
      .mockResolvedValueOnce(parametros(0.7, false))
    const peso = await montar()
    const user = userEvent.setup()

    await user.clear(peso)
    await user.type(peso, "70")
    await user.click(screen.getByLabelText("No se promedia (solo las que hizo)"))
    await user.click(screen.getByRole("button", { name: "Guardar" }))

    expect(await screen.findByText(/Parámetros guardados/)).toBeInTheDocument()
    expect(vi.mocked(fetch).mock.calls[1][1]?.method).toBe("PUT")
    expect(cuerpoDelPedido(1)).toEqual({ peso_evaluaciones: 0.7, no_realizada_cuenta_cero: false })
  })

  it("la vista previa avisa que es provisoria y se oculta al cambiar un valor", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(parametros()).mockResolvedValueOnce(vistaPrevia())
    const peso = await montar()
    const user = userEvent.setup()

    await user.click(screen.getByRole("button", { name: "Ver vista previa" }))

    expect(await screen.findByText(/no es el resultado final/)).toBeInTheDocument()
    expect(screen.getByText(/Solo cuentan las actividades terminadas/)).toBeInTheDocument()
    const sinDato = screen.getByText("Benítez, Lucas").closest("tr") as HTMLElement
    expect(within(sinDato).getByLabelText("sin dato")).toBeInTheDocument()
    expect(String(vi.mocked(fetch).mock.calls[1][0])).toContain("/resultado-final/vista-previa")

    await user.type(peso, "{backspace}")

    expect(screen.queryByText("Benítez, Lucas")).not.toBeInTheDocument()
  })

  it.each(["120", "", "7.5", "-1"])("con «%s» marca el campo y no deja operar", async (texto) => {
    vi.mocked(fetch).mockResolvedValueOnce(parametros())
    const peso = await montar()
    const user = userEvent.setup()

    await user.clear(peso)
    if (texto) await user.type(peso, texto)

    expect(screen.getByText("Ingresá un número entero entre 0 y 100.")).toBeInTheDocument()
    expect(peso).toHaveAttribute("aria-invalid", "true")
    expect(screen.getByRole("button", { name: "Guardar" })).toBeDisabled()
    expect(screen.getByRole("button", { name: "Ver vista previa" })).toBeDisabled()
  })

  it("si falla al guardar lo avisa y conserva lo escrito", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(parametros())
      .mockResolvedValueOnce(respuesta(500, { detail: "x" }))
    const peso = await montar()
    const user = userEvent.setup()

    await user.clear(peso)
    await user.type(peso, "80")
    await user.click(screen.getByRole("button", { name: "Guardar" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudieron guardar")
    expect(peso).toHaveValue("80")
  })

  it("muestra el motivo del servidor cuando rechaza la vista previa", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(parametros())
      .mockResolvedValueOnce(respuesta(422, { detail: "La comisión no tiene estudiantes." }))
    await montar()

    await userEvent.setup().click(screen.getByRole("button", { name: "Ver vista previa" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("no tiene estudiantes")
  })

  it("si no puede cargar los parámetros ofrece reintentar", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(respuesta(500, { detail: "x" }))
      .mockResolvedValueOnce(parametros())
    render(<ParametrosDeCalculoComision comisionId="c1" />)

    await userEvent.setup().click(await screen.findByRole("button", { name: "Reintentar" }))

    expect(await screen.findByLabelText("Peso de las evaluaciones (%)")).toHaveValue("50")
  })
})
