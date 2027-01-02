import { cleanup, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import { montarEn } from "./_montar"
import {
  comision,
  COMISIONES,
  enTablero,
  error,
  MATERIAS,
  OTRO,
  servidorDePrueba,
  trabajo,
  YO,
} from "./_servidor-de-prueba"

const RESUMEN = { id: "t1", nombre: "TP integrador", cantidad_entregas: 3, comisiones_ids: ["c1"] }
const TABLERO = (entrega: string) =>
  `GET /trabajos-practicos/t1/comisiones/c1/entregas/${entrega}/tablero`
const TABLERO_FINAL = "GET /trabajos-practicos/t1/comisiones/c1/final/tablero"
const tablero = (entrega_id: string, ...grupos: ReturnType<typeof enTablero>[]) => ({
  entrega_id,
  grupos,
})
const EN_E2 = (grupo: string, que: string) =>
  `/trabajos-practicos/t1/comisiones/c1/grupos/${grupo}/entregas/e2/${que}`
const CONFIRME = [
  { ...YO, confirmo: true },
  { ...OTRO, confirmo: false },
]
const BASE = {
  "GET /trabajos-practicos/t1": trabajo(),
  [TABLERO("e1")]: tablero("e1", enTablero(1, { estado: "lista_para_cerrar", confirme: true })),
  [TABLERO("e2")]: tablero(
    "e2",
    enTablero(1),
    enTablero(2, { estado: "falta_otro_docente", confirme: true, docentes: CONFIRME }),
    enTablero(3, { estado: "a_medias", criterios_marcados: 1 }),
    enTablero(4, { me_toca: false, estado: "sin_evaluar" }),
    enTablero(5, { me_toca: false, estado: "con_confirmaciones", docentes: CONFIRME }),
  ),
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

  it("abre la primera entrega con grupos sin evaluar y destaca el próximo", async () => {
    servidorDePrueba(BASE)
    montarEn("/trabajos-practicos?comision=c1")

    expect(await screen.findByRole("heading", { name: "Cronograma" })).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "2. Cronograma" })).toHaveAttribute("aria-current", "page")
    expect(screen.getByText("Evaluaste 1 de 3 grupos")).toBeInTheDocument()
    const sigue = within(screen.getByRole("region", { name: "Sigue" }))
    expect(sigue.getByRole("heading", { name: "Grupo 1" })).toBeInTheDocument()
    expect(sigue.getByRole("link", { name: "Evaluar" })).toHaveAttribute(
      "href",
      "/trabajos-practicos/t1/comisiones/c1/grupos/g1/entregas/e2/evaluacion",
    )
  })

  it("muestra el estado de los demás grupos, propios y de otros docentes", async () => {
    servidorDePrueba(BASE)
    montarEn("/trabajos-practicos?comision=c1&entrega=e2")

    const otros = await screen.findByRole("heading", { name: "Tus otros grupos" })
    const propios = within(otros.nextElementSibling as HTMLElement).getAllByRole("listitem")
    expect(propios[0]).toHaveTextContent("Grupo 3 · 1 de 1 criterios")
    expect(propios[1]).toHaveTextContent("Grupo 2 · Falta Martín")
    expect(within(propios[0]).getByRole("link")).toHaveAttribute("href", EN_E2("g3", "evaluacion"))
    expect(within(propios[1]).getByRole("link")).toHaveAttribute("href", EN_E2("g2", "revision"))
    expect(screen.getByText("Grupos de otros docentes (2)")).toBeInTheDocument()
    expect(screen.getByText("· Sin evaluar")).toBeInTheDocument()
    expect(screen.getByText("· Confirmaron 1 de 2")).toBeInTheDocument()
    expect(screen.getByRole("link", { name: /Grupo 4/ })).toHaveAttribute(
      "href",
      EN_E2("g4", "revision"),
    )
  })

  it("si ya empezó con el próximo, ofrece seguir evaluando", async () => {
    servidorDePrueba({
      ...BASE,
      [TABLERO("e2")]: tablero("e2", enTablero(1, { estado: "a_medias", criterios_marcados: 1 })),
    })
    montarEn("/trabajos-practicos?comision=c1&entrega=e2")

    expect(await screen.findByRole("link", { name: "Seguir evaluando" })).toBeInTheDocument()
    expect(screen.getByText("Sigue · 1 de 1 criterios")).toBeInTheDocument()
  })

  it("sin nada por evaluar abre la última vigente y ofrece cerrar la que está lista", async () => {
    servidorDePrueba({
      ...BASE,
      [TABLERO("e2")]: tablero("e2", enTablero(1, { estado: "lista_para_cerrar", confirme: true })),
    })
    montarEn("/trabajos-practicos?comision=c1")

    expect(await screen.findByText("Evaluaste a todos tus grupos")).toBeInTheDocument()
    expect(screen.getByRole("heading", { name: "Cronograma" })).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Revisar y cerrar" })).toHaveAttribute(
      "href",
      EN_E2("g1", "revision"),
    )
  })

  it("muestra las cerradas al final y con su nota, y las reabiertas", async () => {
    const todos = CONFIRME.map((docente) => ({ ...docente, confirmo: true }))
    servidorDePrueba({
      ...BASE,
      [TABLERO("e2")]: tablero(
        "e2",
        enTablero(1, { estado: "cerrada", nota: { valor: "7.75", nivel: "alcanzado" } }),
        enTablero(2, { estado: "falta_otro_docente", confirme: true, docentes: CONFIRME }),
        enTablero(3, { estado: "reabierta", confirme: true, docentes: CONFIRME }),
        enTablero(4, { estado: "reabierta", confirme: true, docentes: todos }),
      ),
    })
    montarEn("/trabajos-practicos?comision=c1&entrega=e2")

    const sigue = within(await screen.findByRole("region", { name: "Sigue" }))
    expect(sigue.getByRole("heading", { name: "Grupo 4" })).toBeInTheDocument()
    const otros = screen.getByRole("heading", { name: "Tus otros grupos" })
    const propios = within(otros.nextElementSibling as HTMLElement).getAllByRole("listitem")
    expect(propios.map((uno) => uno.textContent)).toEqual([
      expect.stringContaining("Grupo 2 · Falta Martín"),
      expect.stringContaining("Grupo 3 · Reabierta"),
      expect.stringMatching(/Grupo 1 · Cerrada.*7,75/),
    ])
  })

  it("cambia de entrega con las pestañas; la anulada lo dice y no pide su tablero", async () => {
    servidorDePrueba(BASE)
    const router = montarEn("/trabajos-practicos?comision=c1")
    const user = userEvent.setup()

    await user.click(await screen.findByRole("link", { name: "3. Riesgos" }))

    expect(await screen.findByText(/está anulada en esta comisión/)).toBeInTheDocument()
    expect(router.state.location.search).toBe("?comision=c1&entrega=e3")
  })

  it("la entrega final destaca al grupo al que le faltan notas y después los que se pueden cerrar", async () => {
    const grupo = (numero: number, estado: string, pendientes = 0, me_toca = true) => ({
      id: `g${numero}`,
      nombre: `Grupo ${numero}`,
      integrantes: [{ id: `s${numero}`, nombre: `Estudiante ${numero}` }],
      me_toca,
      estado,
      pendientes,
    })
    const grupos = [
      grupo(1, "cerrada"),
      grupo(2, "lista_para_cerrar"),
      grupo(3, "con_pendientes", 2),
      grupo(4, "con_pendientes", 1, false),
    ]
    servidorDePrueba({ ...BASE, [TABLERO_FINAL]: () => grupos })
    const router = montarEn("/trabajos-practicos?comision=c1")
    const user = userEvent.setup()

    await user.click(await screen.findByRole("link", { name: "Entrega final" }))

    expect(await screen.findByText("Con todas las notas 2 de 3 grupos")).toBeInTheDocument()
    expect(screen.getByRole("heading", { name: "Entrega final" })).toBeInTheDocument()
    expect(router.state.location.search).toBe("?comision=c1&entrega=final")
    const sigue = within(screen.getByRole("region", { name: "Sigue" }))
    expect(sigue.getByRole("heading", { name: "Grupo 3" })).toBeInTheDocument()
    expect(sigue.getByRole("link", { name: "Evaluar" })).toHaveAttribute(
      "href",
      "/trabajos-practicos/t1/comisiones/c1/grupos/g3/final",
    )
    const tarjetas = screen.getAllByRole("listitem").map(({ textContent }) => textContent)
    expect(tarjetas.slice(-3)).toEqual([
      expect.stringContaining("Grupo 2 · Lista para cerrar"),
      expect.stringContaining("Grupo 1 · Cerrada"),
      expect.stringContaining("Grupo 4 · 1 pendiente"),
    ])

    grupos[2] = grupo(3, "cerrada")
    await user.click(screen.getByRole("link", { name: "1. Acta de constitución" }))
    await user.click(await screen.findByRole("link", { name: "Entrega final" }))
    expect(await screen.findByText("Tus grupos tienen todas las notas")).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Revisar y cerrar" })).toHaveAttribute(
      "href",
      "/trabajos-practicos/t1/comisiones/c1/grupos/g2/final",
    )
  })

  it("en una comisión cerrada queda solo para consultar", async () => {
    servidorDePrueba({
      ...BASE,
      "GET /materias/m1/comisiones": [comision("c1", "Jueves 16:00", true)],
    })
    montarEn("/trabajos-practicos?comision=c1&entrega=e2")

    expect(await screen.findByText(/queda solo para consultar/)).toBeInTheDocument()
    expect(await screen.findByText("· Sin empezar")).toBeInTheDocument()
    expect(screen.getByRole("link", { name: /Grupo 1/ })).toHaveAttribute(
      "href",
      EN_E2("g1", "revision"),
    )
    expect(screen.queryByRole("region", { name: "Sigue" })).not.toBeInTheDocument()
  })

  it("dice qué falta si no hay grupos, no le toca ninguno o no hay entregas", async () => {
    servidorDePrueba({
      ...BASE,
      [TABLERO("e1")]: tablero("e1"),
      [TABLERO("e2")]: tablero("e2", enTablero(1, { me_toca: false, estado: "sin_evaluar" })),
    })
    montarEn("/trabajos-practicos?comision=c1&entrega=e1")
    expect(await screen.findByText(/Todavía no hay grupos armados/)).toBeInTheDocument()
    await userEvent.setup().click(screen.getByRole("link", { name: "2. Cronograma" }))
    expect(
      await screen.findByText("No tenés grupos asignados en esta entrega."),
    ).toBeInTheDocument()
    cleanup()

    servidorDePrueba({ ...BASE, "GET /trabajos-practicos/t1": trabajo({ entregas: [] }) })
    montarEn("/trabajos-practicos?comision=c1")
    expect(await screen.findByText(/todavía no tiene entregas/)).toBeInTheDocument()
  })

  it("avisa si no se pudo cargar el tablero", async () => {
    servidorDePrueba({ ...BASE, [TABLERO("e2")]: error(500, "falla") })
    montarEn("/trabajos-practicos?comision=c1")

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "No se pudo cargar el trabajo práctico.",
    )
  })

  it("se llega desde la materia y su comisión, y sin trabajo ofrece definir o copiar", async () => {
    servidorDePrueba(BASE)
    const router = montarEn("/trabajos-practicos")
    const user = userEvent.setup()

    expect(await screen.findByRole("heading", { name: "Mis materias" })).toBeInTheDocument()
    await user.click(await screen.findByRole("link", { name: /Gestión de Proyectos.*2 comisiones/ }))
    expect(router.state.location.pathname).toBe("/trabajos-practicos/materias/m1")
    expect(await screen.findByRole("link", { name: /Jueves 16:00.*TP integrador/ })).toHaveAttribute(
      "href",
      "/trabajos-practicos?comision=c1",
    )
    await user.click(screen.getByRole("link", { name: /Lunes 18:00.*Sin trabajo práctico/ }))

    expect(
      await screen.findByText("Esta comisión no tiene un trabajo práctico"),
    ).toBeInTheDocument()
    await user.click(screen.getByRole("link", { name: "Gestión de Proyectos" }))
    expect(await screen.findByRole("link", { name: /Jueves 16:00/ })).toBeInTheDocument()
  })

  it("lista las comisiones cerradas al final y lo dice", async () => {
    servidorDePrueba({
      ...BASE,
      "GET /materias/m1/comisiones": [comision("c1", "Jueves 16:00", true), comision("c2", "Lunes 18:00")],
    })
    montarEn("/trabajos-practicos/materias/m1")

    await screen.findByRole("link", { name: /Jueves/ })
    const filas = screen.getAllByRole("listitem").map((fila) => fila.textContent)
    expect(filas).toEqual([
      "Lunes 18:00Sin trabajo práctico",
      "Jueves 16:00TP integrador · Comisión cerrada",
    ])
  })

  it("avisa si la materia o la comisión no son del docente", async () => {
    servidorDePrueba({ ...BASE, "GET /trabajos-practicos?materia_id=m9": [] })
    montarEn("/trabajos-practicos/materias/m9")
    expect(
      await screen.findByText("No tenés comisiones asignadas en esta materia."),
    ).toBeInTheDocument()
    cleanup()

    montarEn("/trabajos-practicos?comision=c9")
    expect(await screen.findByText("No tenés asignada esa comisión.")).toBeInTheDocument()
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
    montarEn("/trabajos-practicos?comision=c2")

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

  it("avisa si no se pudo cargar cada paso", async () => {
    servidorDePrueba({ "GET /materias": error(500, "falla") })
    for (const [ruta, mensaje] of [
      ["/trabajos-practicos", "No se pudieron cargar tus materias."],
      ["/trabajos-practicos/materias/m1", "No se pudieron cargar las comisiones."],
      ["/trabajos-practicos?comision=c1", "No se pudo cargar la comisión."],
    ]) {
      montarEn(ruta)
      expect(await screen.findByRole("alert")).toHaveTextContent(mensaje)
      cleanup()
    }
  })
})
