import { cleanup, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import { montarEn } from "./_montar"
import {
  ANA,
  BRUNO,
  CARLA,
  conGrupo1,
  error,
  grupos,
  OTRO,
  servidorDePrueba,
  trabajo,
  YO,
} from "./_servidor-de-prueba"

const GRUPOS = "/trabajos-practicos/t1/comisiones/c1/grupos"
const LECTURAS = { "GET /trabajos-practicos/t1": trabajo(), [`GET ${GRUPOS}`]: grupos() }

function montar(manejadores: Record<string, unknown> = {}, grupo = "g1") {
  const escrituras = servidorDePrueba({ ...LECTURAS, ...manejadores })
  montarEn(`${GRUPOS}/${grupo}`)
  return { escrituras, user: userEvent.setup() }
}

describe("GrupoTrabajoPractico", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("muestra integrantes, docentes y el camino de vuelta", async () => {
    montar()

    expect(await screen.findByRole("heading", { name: "Grupo 1" })).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Cambiar a Ana Gómez de grupo" })).toBeInTheDocument()
    expect(screen.getByRole("checkbox", { name: "Laura Paz" })).toBeChecked()
    expect(screen.getByRole("checkbox", { name: "Martín Sosa" })).not.toBeChecked()
    const [miga, menu] = screen.getAllByRole("link", { name: "Grupos" })
    expect(miga).toHaveAttribute("href", GRUPOS)
    expect(menu).toHaveAttribute("aria-current", "page")
  })

  it("suma a un estudiante sin grupo", async () => {
    const { escrituras, user } = montar({
      "POST /grupos/g1/integrantes": conGrupo1({ integrantes: [ANA, BRUNO, CARLA] }, { sin_grupo: [] }),
    })

    await user.click(await screen.findByRole("button", { name: "Sumar estudiantes" }))
    await user.click(screen.getByRole("checkbox", { name: "Carla Ruiz" }))
    await user.click(screen.getByRole("button", { name: "Sumar" }))

    expect(await screen.findByText("Carla Ruiz se sumó a Grupo 1.")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Sumar estudiantes" })).not.toBeInTheDocument()
    expect(escrituras[0].body).toEqual({ estudiantes_ids: ["s3"] })
  })

  it("pasa a un integrante a otro grupo y avisa que conserva las notas", async () => {
    const { escrituras, user } = montar({
      "POST /grupos/g1/cambios-de-grupo": conGrupo1({ integrantes: [ANA] }),
    })

    await user.click(await screen.findByRole("button", { name: "Cambiar a Bruno Díaz de grupo" }))
    expect(screen.getByText(/Conserva las notas que ya tuvo/)).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Cambiar de grupo" })).toBeDisabled()
    await user.selectOptions(screen.getByLabelText("Grupo nuevo"), "Grupo 2")
    await user.click(screen.getByRole("button", { name: "Cambiar de grupo" }))

    expect(await screen.findByText("Bruno Díaz pasó a Grupo 2.")).toBeInTheDocument()
    expect(escrituras[0].body).toEqual({ estudiante_id: "s2", grupo_destino_id: "g2" })
  })

  it("no cambia al único integrante ni si no hay otro grupo", async () => {
    const { user } = montar({}, "g2")
    await user.click(await screen.findByRole("button", { name: /Cambiar a Diego Luna/ }))
    expect(screen.getByRole("heading", { name: "Es el único integrante" })).toBeInTheDocument()
    await user.click(screen.getByRole("button", { name: "Entendido" }))
    cleanup()

    const solo = grupos()
    solo.grupos = solo.grupos.slice(0, 1)
    const otra = montar({ [`GET ${GRUPOS}`]: solo })
    await otra.user.click(await screen.findByRole("button", { name: /Cambiar a Ana/ }))
    expect(screen.getByText("Todavía no hay otro grupo al que pasarlo.")).toBeInTheDocument()
  })

  it("guarda los docentes al marcarlos y al desmarcarlos", async () => {
    let asignados = [YO]
    const { escrituras, user } = montar({
      "PUT /grupos/g1/docentes": ({ body }: { body: unknown }) => {
        const { docentes_ids } = body as { docentes_ids: string[] }
        asignados = [YO, OTRO].filter(({ id }) => docentes_ids.includes(id))
        return conGrupo1({ docentes: asignados })
      },
    })

    await user.click(await screen.findByRole("checkbox", { name: "Martín Sosa" }))
    await vi.waitFor(() => expect(screen.getByRole("checkbox", { name: "Martín Sosa" })).toBeChecked())
    expect(screen.getByText("Docentes actualizados.")).toBeInTheDocument()
    for (const nombre of ["Martín Sosa", "Laura Paz"]) {
      await user.click(screen.getByRole("checkbox", { name: nombre }))
      await vi.waitFor(() => expect(screen.getByRole("checkbox", { name: nombre })).not.toBeChecked())
    }

    expect(screen.getByText("Todavía no tiene docentes asignados.")).toBeInTheDocument()
    expect(escrituras.map(({ body }) => body)).toEqual([
      { docentes_ids: ["d1", "d2"] },
      { docentes_ids: ["d1"] },
      { docentes_ids: [] },
    ])
  })

  it("si el servidor rechaza a un docente, la casilla queda como estaba", async () => {
    const { user } = montar({ "PUT /grupos/g1/docentes": error(422, "No es de la comisión.") })

    await user.click(await screen.findByRole("checkbox", { name: "Martín Sosa" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("No es de la comisión.")
    expect(screen.getByRole("checkbox", { name: "Martín Sosa" })).not.toBeChecked()
  })

  it("cambia los docentes de una sola entrega vigente y lo quita", async () => {
    const { escrituras, user } = montar({
      "PUT /grupos/g1/entregas/e2/docentes": conGrupo1({
        cambios_por_entrega: [{ entrega_id: "e2", docentes: [OTRO] }],
      }),
      "DELETE /grupos/g1/entregas/e2/docentes": grupos(),
    })

    await user.click(await screen.findByRole("button", { name: "Cambiar docentes en una entrega" }))
    const dialogo = screen.getByRole("dialog")
    expect(within(dialogo).getByRole("button", { name: "Guardar" })).toBeDisabled()
    expect(within(dialogo).queryByRole("option", { name: "Riesgos" })).not.toBeInTheDocument()
    await user.selectOptions(within(dialogo).getByLabelText("Entrega"), "Cronograma")
    await user.click(within(dialogo).getByRole("checkbox", { name: "Laura Paz" }))
    expect(within(dialogo).getByRole("button", { name: "Guardar" })).toBeDisabled()
    await user.click(within(dialogo).getByRole("checkbox", { name: "Martín Sosa" }))
    await user.click(within(dialogo).getByRole("button", { name: "Guardar" }))

    expect(await screen.findByText("Evalúan: Martín Sosa")).toBeInTheDocument()
    expect(escrituras[0].body).toEqual({ docentes_ids: ["d2"] })
    await user.click(screen.getByRole("button", { name: "Quitar el cambio de Cronograma" }))
    await vi.waitFor(() => expect(screen.queryByText("Evalúan: Martín Sosa")).not.toBeInTheDocument())
  })

  it("con la comisión cerrada no ofrece cambios", async () => {
    montar({
      "GET /trabajos-practicos/t1": trabajo({
        aplicaciones: [
          { comision_id: "c1", horario: "Jueves 16:00", abierta: false, entregas_anuladas: [] },
        ],
      }),
    })

    expect(await screen.findByText(/La comisión está cerrada/)).toBeInTheDocument()
    expect(screen.queryByRole("button")).not.toBeInTheDocument()
    expect(screen.getByRole("checkbox", { name: "Laura Paz" })).toBeDisabled()
  })

  it("con evaluaciones se cambia de grupo pero no se suma", async () => {
    montar({ [`GET ${GRUPOS}`]: grupos({ evaluacion_empezada: true }) })

    expect(await screen.findByRole("button", { name: /Cambiar a Ana/ })).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: "Sumar estudiantes" })).not.toBeInTheDocument()
  })

  it("dice si el grupo no existe, si quedó vacío o si no se pudo cargar", async () => {
    montar({}, "otro")
    expect(await screen.findByRole("alert")).toHaveTextContent("Ese grupo no existe")
    cleanup()

    montar({ [`GET ${GRUPOS}`]: conGrupo1({ integrantes: [] }) })
    expect(await screen.findByText(/Ninguno de sus integrantes sigue/)).toBeInTheDocument()
    cleanup()

    montar({ [`GET ${GRUPOS}`]: error(403, "No es tu comisión.") })
    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudo cargar el grupo.")
  })
})
