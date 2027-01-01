import { cleanup, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import { montarEn } from "./_montar"
import { comision, COMISIONES, error, MATERIAS, servidorDePrueba, trabajo } from "./_servidor-de-prueba"

const RESUMEN = { id: "t1", nombre: "TP integrador", cantidad_entregas: 3, comisiones_ids: ["c1"] }
const BASE = {
  "GET /materias": MATERIAS,
  "GET /materias/m1/comisiones": COMISIONES,
  "GET /trabajos-practicos?comision_id=c1": [RESUMEN],
  "GET /trabajos-practicos?comision_id=c2": [],
  "GET /trabajos-practicos?materia_id=m1": [RESUMEN],
  "GET /trabajos-practicos/t2": trabajo({ id: "t2", nombre: "Nuevo", entregas: [] }),
}

describe("InicioTrabajoPractico", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("muestra el trabajo de la comisión y lleva a sus rúbricas", async () => {
    servidorDePrueba(BASE)
    montarEn("/trabajos-practicos")

    expect(await screen.findByRole("heading", { name: "TP integrador" })).toBeInTheDocument()
    expect(screen.getByText("3 entregas")).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Rúbricas" })).toHaveAttribute(
      "href",
      "/trabajos-practicos/t1/comisiones/c1/rubricas",
    )
  })

  it("al cambiar de comisión ofrece definir o copiar si no tiene trabajo", async () => {
    servidorDePrueba(BASE)
    const router = montarEn("/trabajos-practicos")

    await userEvent
      .setup()
      .selectOptions(await screen.findByLabelText("Comisión"), "Gestión de Proyectos · Lunes 18:00")

    expect(
      await screen.findByText("Esta comisión no tiene un trabajo práctico"),
    ).toBeInTheDocument()
    expect(router.state.location.search).toBe("?comision=c2")
  })

  it("define un trabajo con su nombre y abre Rúbricas", async () => {
    const escrituras = servidorDePrueba({
      ...BASE,
      "POST /trabajos-practicos": trabajo({ id: "t2", entregas: [] }),
    })
    const router = montarEn("/trabajos-practicos?comision=c2")
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Definir trabajo práctico" }))
    expect(screen.getByRole("button", { name: "Definir" })).toBeDisabled()
    await user.type(screen.getByLabelText("Nombre del trabajo práctico"), "Nuevo")
    await user.click(screen.getByRole("button", { name: "Definir" }))

    expect(await screen.findByText("Entregas y rúbricas")).toBeInTheDocument()
    expect(router.state.location.pathname).toBe("/trabajos-practicos/t2/comisiones/c2/rubricas")
    expect(escrituras).toEqual([
      { clave: "POST /trabajos-practicos", body: { comision_id: "c2", nombre: "Nuevo" } },
    ])
  })

  it("si otro docente se adelantó, lo dice y deja el diálogo abierto", async () => {
    servidorDePrueba({
      ...BASE,
      "POST /trabajos-practicos": error(409, {
        codigo: "comision_con_trabajo",
        mensaje: "La comisión ya tiene un trabajo práctico.",
      }),
    })
    montarEn("/trabajos-practicos?comision=c2")
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Definir trabajo práctico" }))
    await user.type(screen.getByLabelText("Nombre del trabajo práctico"), "Nuevo{Enter}")

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "La comisión ya tiene un trabajo práctico.",
    )
    expect(screen.getByRole("dialog")).toBeInTheDocument()
  })

  it("copia uno anterior de la materia", async () => {
    const escrituras = servidorDePrueba({
      ...BASE,
      "POST /trabajos-practicos/t1/copias": trabajo({ id: "t2" }),
    })
    const router = montarEn("/trabajos-practicos?comision=c2")
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Copiar uno anterior" }))
    await user.click(await screen.findByLabelText(/TP integrador/))
    await user.click(screen.getByRole("button", { name: "Copiar" }))

    expect(await screen.findByText("Entregas y rúbricas")).toBeInTheDocument()
    expect(router.state.location.pathname).toBe("/trabajos-practicos/t2/comisiones/c2/rubricas")
    expect(escrituras[0].body).toEqual({ comision_id: "c2" })
  })

  it("sin trabajos en la materia, el diálogo de copiar solo lo informa", async () => {
    servidorDePrueba({ ...BASE, "GET /trabajos-practicos?materia_id=m1": [] })
    montarEn("/trabajos-practicos?comision=c2")
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Copiar uno anterior" }))

    expect(
      await screen.findByText("Todavía no hay trabajos prácticos en Gestión de Proyectos."),
    ).toBeInTheDocument()
    await user.click(screen.getByRole("button", { name: "Entendido" }))
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
  })

  it("en una comisión cerrada no se puede definir", async () => {
    servidorDePrueba({
      ...BASE,
      "GET /materias/m1/comisiones": [comision("c2", "Lunes 18:00", true)],
    })
    montarEn("/trabajos-practicos")

    expect(
      await screen.findByText("La comisión está cerrada: no se puede definir uno."),
    ).toBeInTheDocument()
    expect(screen.queryByRole("button")).not.toBeInTheDocument()
  })

  it("avisa si el docente no tiene comisiones", async () => {
    servidorDePrueba({ "GET /materias": [] })
    montarEn("/trabajos-practicos")

    expect(await screen.findByText(/Todavía no tenés comisiones asignadas/)).toBeInTheDocument()
  })

  it("avisa si no se pudieron cargar las comisiones", async () => {
    servidorDePrueba({ "GET /materias": error(500, "falla") })
    montarEn("/trabajos-practicos")

    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudieron cargar tus comisiones.")
  })
})
