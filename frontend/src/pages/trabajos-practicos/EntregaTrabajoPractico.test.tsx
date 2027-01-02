import { cleanup, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import { montarEn } from "./_montar"
import { error, servidorDePrueba, trabajo } from "./_servidor-de-prueba"

const RUTA = "/trabajos-practicos/t1/comisiones/c1/entregas"
const BASE = { "GET /trabajos-practicos/t1": trabajo() }

describe("EntregaTrabajoPractico", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("agrega una entrega con sus criterios en orden y sin los vacíos", async () => {
    const escrituras = servidorDePrueba({
      ...BASE,
      "POST /trabajos-practicos/t1/entregas": trabajo(),
    })
    const router = montarEn(`${RUTA}/nueva`)
    const user = userEvent.setup()

    await user.type(await screen.findByLabelText("Nombre"), "Cierre")
    await user.type(screen.getByLabelText("Consigna"), "Informe final")
    expect(screen.queryByRole("button", { name: /Quitar/ })).not.toBeInTheDocument()
    await user.type(screen.getByLabelText("Criterio 1"), "Uno")
    await user.click(screen.getByRole("button", { name: "Agregar un criterio" }))
    await user.type(screen.getByLabelText("Criterio 2"), "Dos")
    await user.click(screen.getByRole("button", { name: "Agregar un criterio" }))
    await user.click(screen.getByRole("button", { name: "Guardar" }))

    expect(await screen.findByText("Entrega guardada.")).toBeInTheDocument()
    expect(router.state.location.pathname).toBe("/trabajos-practicos/t1/comisiones/c1/rubricas")
    expect(escrituras[0].body).toEqual({
      nombre: "Cierre",
      consigna: "Informe final",
      criterios: ["Uno", "Dos"],
    })
  })

  it("no guarda sin nombre o sin criterios", async () => {
    const escrituras = servidorDePrueba(BASE)
    montarEn(`${RUTA}/nueva`)

    await userEvent.setup().click(await screen.findByRole("button", { name: "Guardar" }))

    expect(screen.getByRole("alert")).toHaveTextContent(
      "La entrega necesita un nombre y al menos un criterio.",
    )
    expect(escrituras).toEqual([])
  })

  it("edita una entrega: quita un criterio y conserva los demás", async () => {
    const abierta = trabajo()
    abierta.entregas[0].rubrica_fija = false
    const escrituras = servidorDePrueba({
      "GET /trabajos-practicos/t1": abierta,
      "PUT /trabajos-practicos/t1/entregas/e1": abierta,
    })
    montarEn(`${RUTA}/e1`)
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Quitar el criterio 1" }))
    expect(screen.getByLabelText("Criterio 1")).toHaveValue("Interesados")
    await user.click(screen.getByRole("button", { name: "Guardar" }))

    await screen.findByText("Entrega guardada.")
    expect(escrituras[0].body).toEqual({
      nombre: "Acta de constitución",
      consigna: "Redactar el acta",
      criterios: ["Interesados"],
    })
  })

  it("con la rúbrica fija es solo lectura, pero se puede anular", async () => {
    servidorDePrueba(BASE)
    montarEn(`${RUTA}/e1`)

    expect(await screen.findByText(/La rúbrica quedó fija/)).toBeInTheDocument()
    expect(screen.getByLabelText("Nombre")).toBeDisabled()
    expect(screen.getByText("Objetivos claros")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Guardar" })).not.toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Anular en esta comisión" })).toBeInTheDocument()
  })

  it("si la rúbrica quedó fija mientras se editaba, lo dice", async () => {
    servidorDePrueba({
      ...BASE,
      "PUT /trabajos-practicos/t1/entregas/e2": error(409, {
        codigo: "rubrica_fija",
        mensaje: "La rúbrica quedó fija.",
      }),
    })
    montarEn(`${RUTA}/e2`)

    await userEvent.setup().click(await screen.findByRole("button", { name: "Guardar" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("La rúbrica quedó fija.")
  })

  it("anula la entrega en la comisión después de confirmar", async () => {
    const escrituras = servidorDePrueba({
      ...BASE,
      "POST /trabajos-practicos/t1/aplicaciones/c1/anulaciones": trabajo(),
    })
    montarEn(`${RUTA}/e2`)
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Anular en esta comisión" }))
    expect(
      screen.getByRole("dialog", { name: "¿Anular «Cronograma» en Jueves 16:00?" }),
    ).toHaveTextContent("No se puede deshacer.")
    expect(escrituras).toEqual([])
    await user.click(screen.getByRole("button", { name: "Anular entrega" }))

    expect(await screen.findByText("«Cronograma» quedó anulada en Jueves 16:00.")).toBeInTheDocument()
    expect(escrituras[0].body).toEqual({ entrega_id: "e2" })
  })

  it("una entrega anulada lo informa y no se puede volver a anular", async () => {
    servidorDePrueba(BASE)
    montarEn(`${RUTA}/e3`)

    expect(await screen.findByText("Anulada en Jueves 16:00.")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: /Anular/ })).not.toBeInTheDocument()
  })

  it("avisa si la entrega no existe", async () => {
    servidorDePrueba(BASE)
    montarEn(`${RUTA}/e9`)

    expect(await screen.findByRole("alert")).toHaveTextContent("Esta entrega no existe.")
  })

  it("sin conexión conserva lo escrito y lo dice", async () => {
    servidorDePrueba({
      ...BASE,
      "PUT /trabajos-practicos/t1/entregas/e2": () => {
        throw new TypeError("Failed to fetch")
      },
    })
    montarEn(`${RUTA}/e2`)

    await userEvent.setup().click(await screen.findByRole("button", { name: "Guardar" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudo conectar con el servidor.")
    expect(screen.getByLabelText("Nombre")).toHaveValue("Cronograma")
  })
})
