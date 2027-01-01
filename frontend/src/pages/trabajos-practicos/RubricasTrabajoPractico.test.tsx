import { cleanup, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import { montarEn } from "./_montar"
import { comision, COMISIONES, error, servidorDePrueba, trabajo } from "./_servidor-de-prueba"

const RUTA = "/trabajos-practicos/t1/comisiones/c1/rubricas"
const CERRADO = trabajo({
  aplicaciones: [
    { comision_id: "c1", horario: "Jueves 16:00", abierta: false, entregas_anuladas: [] },
  ],
})

describe("RubricasTrabajoPractico", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("muestra el recorrido con el estado de cada entrega", async () => {
    servidorDePrueba({ "GET /trabajos-practicos/t1": trabajo() })
    montarEn(RUTA)

    expect(
      await screen.findByRole("link", { name: /Acta de constitución.*2 criterios · rúbrica fija/ }),
    ).toBeInTheDocument()
    expect(
      screen.getByRole("link", { name: /Cronograma.*1 criterio · se puede editar/ }),
    ).toHaveAttribute("href", "/trabajos-practicos/t1/comisiones/c1/entregas/e2")
    expect(
      screen.getByRole("link", { name: /Riesgos.*anulada en esta comisión/ }),
    ).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Agregar una entrega" })).toBeInTheDocument()
    expect(screen.getByText("Entrega final")).toBeInTheDocument()
    expect(screen.getByText("Jueves 16:00")).toBeInTheDocument()
  })

  it("cambia el nombre", async () => {
    const escrituras = servidorDePrueba({
      "GET /trabajos-practicos/t1": trabajo(),
      "PATCH /trabajos-practicos/t1": trabajo({ nombre: "TP 2027" }),
    })
    montarEn(RUTA)
    const user = userEvent.setup()

    const campo = await screen.findByLabelText("Nombre del trabajo práctico")
    expect(screen.queryByRole("button", { name: "Guardar nombre" })).not.toBeInTheDocument()
    await user.clear(campo)
    await user.type(campo, "TP 2027")
    await user.click(screen.getByRole("button", { name: "Guardar nombre" }))

    expect(await screen.findByDisplayValue("TP 2027")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Guardar nombre" })).not.toBeInTheDocument()
    expect(escrituras[0].body).toEqual({ nombre: "TP 2027" })
  })

  it("no deja guardar pesos que no suman 100", async () => {
    const escrituras = servidorDePrueba({
      "GET /trabajos-practicos/t1": trabajo(),
      "PATCH /trabajos-practicos/t1": trabajo({ pesos: { entregas: 60, oral: 30, material: 10 } }),
    })
    montarEn(RUTA)
    const user = userEvent.setup()

    const entregas = await screen.findByLabelText("Entregas, en porcentaje")
    expect(screen.getByText("Suman 100 %.")).toBeInTheDocument()
    await user.clear(entregas)
    await user.type(entregas, "60")
    expect(screen.getByText("Suman 90 %: tienen que sumar 100 %.")).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Guardar pesos" })).toBeDisabled()

    const oral = screen.getByLabelText("Oral, en porcentaje")
    await user.clear(oral)
    await user.type(oral, "30")
    await user.click(screen.getByRole("button", { name: "Guardar pesos" }))

    await vi.waitFor(() =>
      expect(screen.queryByRole("button", { name: "Guardar pesos" })).not.toBeInTheDocument(),
    )
    expect(escrituras).toEqual([
      {
        clave: "PATCH /trabajos-practicos/t1",
        body: { pesos: { entregas: 60, oral: 30, material: 10 } },
      },
    ])
  })

  it("aplica el trabajo a otra comisión abierta sin trabajo", async () => {
    const escrituras = servidorDePrueba({
      "GET /trabajos-practicos/t1": trabajo(),
      "GET /materias/m1/comisiones": [
        ...COMISIONES,
        comision("c3", "Martes 8:00"),
        comision("c4", "Viernes 9:00", true),
      ],
      "GET /trabajos-practicos?materia_id=m1": [
        { id: "t1", nombre: "TP", cantidad_entregas: 3, comisiones_ids: ["c1"] },
        { id: "t9", nombre: "Otro", cantidad_entregas: 1, comisiones_ids: ["c3"] },
      ],
      "POST /trabajos-practicos/t1/aplicaciones": trabajo({
        aplicaciones: [
          ...trabajo().aplicaciones,
          { comision_id: "c2", horario: "Lunes 18:00", abierta: true, entregas_anuladas: [] },
        ],
      }),
    })
    montarEn(RUTA)
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Aplicar a otra comisión" }))
    const opcion = await screen.findByLabelText("Lunes 18:00")
    expect(screen.getAllByRole("radio")).toHaveLength(1)
    await user.click(opcion)
    await user.click(screen.getByRole("button", { name: "Aplicar" }))

    expect(await screen.findByText("Lunes 18:00")).toBeInTheDocument()
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
    expect(escrituras[0].body).toEqual({ comision_id: "c2" })
  })

  it("copia para otra cursada y abre la copia", async () => {
    servidorDePrueba({
      "GET /trabajos-practicos/t1": trabajo(),
      "GET /trabajos-practicos/t2": trabajo({ id: "t2" }),
      "GET /materias/m1/comisiones": COMISIONES,
      "GET /trabajos-practicos?materia_id=m1": [],
      "POST /trabajos-practicos/t1/copias": trabajo({ id: "t2" }),
    })
    const router = montarEn(RUTA)
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Copiar para otra cursada" }))
    await user.click(await screen.findByLabelText("Lunes 18:00"))
    await user.click(screen.getByRole("button", { name: "Copiar" }))

    expect(await screen.findByText(/Se creó la copia/)).toBeInTheDocument()
    expect(router.state.location.pathname).toBe("/trabajos-practicos/t2/comisiones/c2/rubricas")
  })

  it("con las comisiones cerradas queda solo para consultar, pero se puede copiar", async () => {
    servidorDePrueba({ "GET /trabajos-practicos/t1": CERRADO })
    montarEn(RUTA)

    expect(await screen.findByText(/queda solo para consultar/)).toBeInTheDocument()
    expect(screen.getByLabelText("Nombre del trabajo práctico")).toBeDisabled()
    expect(screen.getByLabelText("Oral, en porcentaje")).toBeDisabled()
    expect(screen.queryByText("Agregar una entrega")).not.toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Copiar para otra cursada" })).toBeEnabled()
  })

  it("muestra el rechazo del servidor y conserva lo escrito", async () => {
    servidorDePrueba({
      "GET /trabajos-practicos/t1": trabajo(),
      "PATCH /trabajos-practicos/t1": error(403, "No tenés permisos."),
    })
    montarEn(RUTA)
    const user = userEvent.setup()

    await user.type(await screen.findByLabelText("Nombre del trabajo práctico"), " 2")
    await user.click(screen.getByRole("button", { name: "Guardar nombre" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("No tenés permisos.")
    expect(screen.getByDisplayValue("TP integrador 2")).toBeInTheDocument()
  })

  it("avisa si no se pudo cargar", async () => {
    servidorDePrueba({ "GET /trabajos-practicos/t1": error(404, "No existe.") })
    montarEn(RUTA)

    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudo cargar el trabajo práctico.")
  })
})
