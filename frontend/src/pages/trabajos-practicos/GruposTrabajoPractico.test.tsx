import { cleanup, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import { montarEn } from "./_montar"
import { CARLA, error, grupos, servidorDePrueba, trabajo } from "./_servidor-de-prueba"

const RUTA = "/trabajos-practicos/t1/comisiones/c1/grupos"
const TRABAJO = "GET /trabajos-practicos/t1"
const GRUPOS = `GET ${RUTA}`
const ARMAR = `POST ${RUTA}`
const CERRADO = trabajo({
  aplicaciones: [
    { comision_id: "c1", horario: "Jueves 16:00", abierta: false, entregas_anuladas: [] },
  ],
})

describe("GruposTrabajoPractico", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("muestra primero quiénes no tienen grupo y señala al grupo sin docentes", async () => {
    servidorDePrueba({ [TRABAJO]: trabajo(), [GRUPOS]: grupos() })
    montarEn(RUTA)

    const sin = await screen.findByRole("region", { name: "Estudiantes sin grupo" })
    expect(within(sin).getByText("1 sin grupo")).toBeInTheDocument()
    expect(within(sin).getByText("Carla Ruiz")).toBeInTheDocument()
    expect(screen.getByText("2 grupos · 3 estudiantes")).toBeInTheDocument()

    const uno = screen.getByRole("link", { name: /Grupo 1/ })
    expect(uno).toHaveAttribute("href", `${RUTA}/g1`)
    expect(uno).toHaveTextContent("Ana Gómez y Bruno Díaz")
    expect(uno).toHaveTextContent("Laura Paz")
    expect(screen.getByRole("link", { name: /Grupo 2/ })).toHaveTextContent("Sin docentes asignados")
    expect(screen.getByRole("link", { name: "Grupos", current: "page" })).toBeInTheDocument()
  })

  it("arma un grupo y lleva a asignarle docentes", async () => {
    const armados = grupos({ sin_grupo: [] })
    armados.grupos.push({
      id: "g3",
      nombre: "Grupo 3",
      integrantes: [CARLA],
      docentes: [],
      cambios_por_entrega: [],
    })
    let listos = false
    const escrituras = servidorDePrueba({
      [TRABAJO]: trabajo(),
      [GRUPOS]: () => (listos ? armados : grupos()),
      [ARMAR]: () => {
        listos = true
        return { status: 201, body: armados }
      },
    })
    const router = montarEn(RUTA)
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Armar un grupo" }))
    const confirmar = screen.getByRole("button", { name: "Armar grupo" })
    expect(confirmar).toBeDisabled()
    await user.click(screen.getByRole("checkbox", { name: "Carla Ruiz" }))
    await user.click(confirmar)

    expect(await screen.findByRole("heading", { name: "Grupo 3" })).toBeInTheDocument()
    expect(screen.getByText("Grupo armado. Falta asignarle docentes.")).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(`${RUTA}/g3`)
    expect(escrituras).toEqual([{ clave: ARMAR, body: { estudiantes_ids: ["s3"] } }])
  })

  it("muestra el rechazo del servidor dentro del diálogo", async () => {
    servidorDePrueba({
      [TRABAJO]: trabajo(),
      [GRUPOS]: grupos(),
      [ARMAR]: error(409, { codigo: "ya_tiene_grupo", mensaje: "Ya tienen grupo: Carla Ruiz." }),
    })
    montarEn(RUTA)
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Armar un grupo" }))
    const casilla = screen.getByRole("checkbox", { name: "Carla Ruiz" })
    await user.click(casilla)
    await user.click(casilla)
    expect(screen.getByRole("button", { name: "Armar grupo" })).toBeDisabled()
    await user.click(casilla)
    await user.click(screen.getByRole("button", { name: "Armar grupo" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("Ya tienen grupo: Carla Ruiz.")
    await user.click(screen.getByRole("button", { name: "Cancelar" }))
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
  })

  it("con evaluaciones confirmadas ya no se arman grupos", async () => {
    servidorDePrueba({ [TRABAJO]: trabajo(), [GRUPOS]: grupos({ evaluacion_empezada: true }) })
    montarEn(RUTA)

    expect(await screen.findByText(/Ya hay evaluaciones/)).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Armar un grupo" })).not.toBeInTheDocument()
  })

  it("con la comisión cerrada solo se consulta", async () => {
    servidorDePrueba({ [TRABAJO]: CERRADO, [GRUPOS]: grupos() })
    montarEn(RUTA)

    expect(await screen.findByText(/La comisión está cerrada/)).toBeInTheDocument()
    expect(screen.getByText("1 sin grupo")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Armar un grupo" })).not.toBeInTheDocument()
  })

  it("avisa si la comisión no tiene estudiantes o si no se pudo cargar", async () => {
    servidorDePrueba({ [TRABAJO]: trabajo(), [GRUPOS]: grupos({ grupos: [], sin_grupo: [] }) })
    montarEn(RUTA)
    expect(await screen.findByText(/todavía no tiene estudiantes/)).toBeInTheDocument()
    cleanup()

    servidorDePrueba({ [TRABAJO]: trabajo(), [GRUPOS]: error(500, "x") })
    montarEn(RUTA)
    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudieron cargar los grupos.")
  })

  it("un grupo sin inscriptos lo dice", async () => {
    const vacio = grupos()
    vacio.grupos[1].integrantes = []
    servidorDePrueba({ [TRABAJO]: trabajo(), [GRUPOS]: vacio })
    montarEn(RUTA)
    expect(await screen.findByText("Sin integrantes en la comisión")).toBeInTheDocument()
  })
})
