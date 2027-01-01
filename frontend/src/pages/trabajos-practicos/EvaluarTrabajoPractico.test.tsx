import { act, cleanup, screen, waitFor, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { clearSession, setSession } from "@/lib/session"

import { montarEn } from "./_montar"
import {
  COMISIONES,
  enTablero,
  error,
  evaluacion,
  MATERIAS,
  OTRO,
  revision,
  servidorDePrueba,
  trabajo,
} from "./_servidor-de-prueba"

const RUTA = "/trabajos-practicos/t1/comisiones/c1/grupos/g1/entregas/e1/evaluacion"
const API = "/grupos/g1/entregas/e1/evaluacion"
const LEER = `GET ${API}`
const MARCAR = (criterio: string) => `PUT ${API}/criterios/${criterio}`
const CONFIRMAR = `POST ${API}/confirmacion`
const MARCADA = evaluacion({
  criterios: [
    { id: "k1", texto: "Objetivos claros", valor: "alcanzado" },
    { id: "k2", texto: "Interesados", valor: "superado" },
  ],
})
const BASE = {
  "GET /grupos/g1/entregas/e1/revision": revision(),
  [LEER]: evaluacion(),
  [MARCAR("k1")]: evaluacion(),
  [MARCAR("k2")]: evaluacion(),
  [`PUT ${API}/observacion`]: evaluacion(),
  [CONFIRMAR]: evaluacion({ confirmada: true }),
  "GET /materias": MATERIAS,
  "GET /materias/m1/comisiones": COMISIONES,
  "GET /trabajos-practicos?comision_id=c1": [
    { id: "t1", nombre: "TP", cantidad_entregas: 3, comisiones_ids: ["c1"] },
  ],
  "GET /trabajos-practicos/t1": trabajo(),
  "GET /trabajos-practicos/t1/comisiones/c1/entregas/e1/tablero": {
    entrega_id: "e1",
    grupos: [enTablero(1, { estado: "falta_otro_docente" })],
  },
}
const sinRed = () => {
  throw new TypeError("Failed to fetch")
}
const boton = (criterio: string, valor: string) =>
  within(screen.getByRole("group", { name: criterio })).getByRole("button", { name: valor })
const confirmar = () => screen.getByRole("button", { name: "Confirmar mi evaluación" })

describe("EvaluarTrabajoPractico", () => {
  beforeEach(() => setSession({ token: "t", rol: "docente" }))
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
    clearSession()
  })

  it("marca un criterio con un toque y dice que se guardó", async () => {
    const escrituras = servidorDePrueba(BASE)
    montarEn(RUTA)
    const user = userEvent.setup()

    expect(await screen.findByRole("heading", { name: "Grupo 1" })).toBeInTheDocument()
    expect(screen.getByText("0 de 2 criterios")).toBeInTheDocument()
    await user.click(boton("Objetivos claros", "Alcanzado"))

    expect(boton("Objetivos claros", "Alcanzado")).toHaveAttribute("aria-pressed", "true")
    expect(screen.getByText("1 de 2 criterios")).toBeInTheDocument()
    expect(await screen.findByText("Guardado")).toBeInTheDocument()
    await user.click(boton("Objetivos claros", "Alcanzado"))
    expect(escrituras).toEqual([{ clave: MARCAR("k1"), body: { valor: "alcanzado" } }])
  })

  it("dice quiénes confirmaron, sin mostrar qué pusieron", async () => {
    servidorDePrueba({
      ...BASE,
      [LEER]: evaluacion({ otros_docentes: [{ ...OTRO, confirmo: true }] }),
    })
    montarEn(RUTA)

    expect(await screen.findByText("Martín Sosa: ya confirmó")).toBeInTheDocument()
    expect(screen.getByText("Vas a ver lo que puso cada uno cuando confirmes.")).toBeInTheDocument()
  })

  it("confirmar con un criterio sin marcar lleva a ese criterio", async () => {
    const escrituras = servidorDePrueba(BASE)
    montarEn(RUTA)
    const user = userEvent.setup()

    await screen.findByRole("heading", { name: "Grupo 1" })
    await user.click(boton("Objetivos claros", "Superado"))
    await user.click(confirmar())

    expect(screen.getByText("Falta marcar este criterio.")).toBeInTheDocument()
    expect(boton("Interesados", "Insuficiente")).toHaveFocus()
    expect(escrituras.some(({ clave }) => clave === CONFIRMAR)).toBe(false)
    await user.click(boton("Interesados", "Insuficiente"))
    expect(screen.queryByText("Falta marcar este criterio.")).not.toBeInTheDocument()
  })

  it("confirma recién cuando se guardó todo y lleva a revisar con un aviso", async () => {
    const escrituras = servidorDePrueba({ ...BASE, [LEER]: MARCADA })
    const router = montarEn(RUTA)
    const user = userEvent.setup()

    await user.type(await screen.findByLabelText("Observación (opcional)"), "Bien")
    await user.click(confirmar())

    expect(await screen.findByText("Confirmaste tu evaluación.")).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(RUTA.replace(/evaluacion$/, "revision"))
    expect(escrituras).toEqual([
      { clave: `PUT ${API}/observacion`, body: { texto: "Bien" } },
      { clave: CONFIRMAR, body: undefined },
    ])
  })

  it("al corregir lo avisa, guarda el cambio y no vuelve a confirmar", async () => {
    const escrituras = servidorDePrueba({ ...BASE, [LEER]: { ...MARCADA, confirmada: true } })
    montarEn(RUTA)
    const user = userEvent.setup()

    expect(await screen.findByText(/Estás corrigiendo tu evaluación/)).toBeInTheDocument()
    await user.click(boton("Objetivos claros", "Superado"))
    await user.click(screen.getByRole("button", { name: "Terminar la corrección" }))

    expect(await screen.findByText("Corregiste tu evaluación.")).toBeInTheDocument()
    expect(escrituras.map(({ clave }) => clave)).toEqual([MARCAR("k1")])
  })

  it("sin conexión lo dice, no deja confirmar y guarda el último valor cuando vuelve", async () => {
    const servidor: Record<string, unknown> = {
      ...BASE,
      [LEER]: MARCADA,
      [MARCAR("k1")]: sinRed,
    }
    const escrituras = servidorDePrueba(servidor)
    montarEn(RUTA)
    const user = userEvent.setup()

    await screen.findByRole("heading", { name: "Grupo 1" })
    await user.click(boton("Objetivos claros", "Superado"))
    expect(await screen.findByText("Sin conexión: no se guardó. Reintentando…")).toBeInTheDocument()
    expect(screen.getByText("Sin guardar.")).toBeInTheDocument()
    await user.click(boton("Objetivos claros", "Insuficiente"))

    await user.click(confirmar())
    expect(screen.getByRole("dialog")).toHaveTextContent("Sin conexión no se puede confirmar")
    await user.click(screen.getByRole("button", { name: "Entendido" }))

    servidor[MARCAR("k1")] = MARCADA
    escrituras.length = 0
    act(() => void window.dispatchEvent(new Event("online")))

    expect(await screen.findByText("Guardado")).toBeInTheDocument()
    expect(escrituras).toEqual([{ clave: MARCAR("k1"), body: { valor: "insuficiente" } }])
  })

  it("al salir con algo sin guardar pregunta; puede quedarse o salir", async () => {
    servidorDePrueba({ ...BASE, [MARCAR("k1")]: sinRed })
    const router = montarEn(RUTA)
    const user = userEvent.setup()

    await screen.findByRole("heading", { name: "Grupo 1" })
    await user.click(boton("Objetivos claros", "Superado"))
    await screen.findByText(/Reintentando/)
    const alCerrar = new Event("beforeunload", { cancelable: true })
    window.dispatchEvent(alCerrar)
    expect(alCerrar.defaultPrevented).toBe(true)

    await user.click(screen.getByRole("link", { name: "Acta de constitución" }))
    expect(await screen.findByRole("dialog")).toHaveTextContent("se pierde lo que falta guardar")
    await user.click(screen.getByRole("button", { name: "Cancelar" }))
    expect(router.state.location.pathname).toBe(RUTA)

    await user.click(screen.getByRole("link", { name: "Acta de constitución" }))
    await user.click(await screen.findByRole("button", { name: "Salir sin guardar" }))
    await waitFor(() => expect(router.state.location.pathname).toBe("/trabajos-practicos"))
  })

  it("si se guarda mientras pregunta, sale solo", async () => {
    const servidor: Record<string, unknown> = { ...BASE, [MARCAR("k1")]: sinRed }
    servidorDePrueba(servidor)
    const router = montarEn(RUTA)
    const user = userEvent.setup()

    await screen.findByRole("heading", { name: "Grupo 1" })
    await user.click(boton("Objetivos claros", "Superado"))
    await screen.findByText(/Reintentando/)
    await user.click(screen.getByRole("link", { name: "Acta de constitución" }))
    await screen.findByRole("dialog")
    servidor[MARCAR("k1")] = evaluacion()
    act(() => void window.dispatchEvent(new Event("online")))

    await waitFor(() => expect(router.state.location.pathname).toBe("/trabajos-practicos"))
  })

  it("un rechazo se muestra, no se reintenta y vuelve a lo que hay guardado", async () => {
    const servidor: Record<string, unknown> = {
      ...BASE,
      [MARCAR("k1")]: error(409, { codigo: "rubrica_cambiada", mensaje: "La rúbrica cambió." }),
    }
    const escrituras = servidorDePrueba(servidor)
    montarEn(RUTA)
    const user = userEvent.setup()

    await screen.findByRole("heading", { name: "Grupo 1" })
    servidor[LEER] = evaluacion({ criterios: [{ id: "k9", texto: "Otro criterio", valor: null }] })
    await user.click(boton("Objetivos claros", "Superado"))

    expect(await screen.findByRole("alert")).toHaveTextContent("La rúbrica cambió.")
    expect(await screen.findByRole("group", { name: "Otro criterio" })).toBeInTheDocument()
    expect(screen.getByText("0 de 1 criterios")).toBeInTheDocument()
    expect(escrituras).toHaveLength(1)
  })

  it("si no se pudo confirmar dice por qué y vuelve a leer la rúbrica", async () => {
    const servidor: Record<string, unknown> = {
      ...BASE,
      [LEER]: MARCADA,
      [CONFIRMAR]: error(422, { codigo: "criterios_sin_marcar", mensaje: "Falta marcar un criterio." }),
    }
    servidorDePrueba(servidor)
    montarEn(RUTA)

    await screen.findByRole("heading", { name: "Grupo 1" })
    servidor[LEER] = evaluacion()
    await userEvent.setup().click(confirmar())

    expect(await screen.findByRole("alert")).toHaveTextContent("Falta marcar un criterio.")
    expect(await screen.findByText("0 de 2 criterios")).toBeInTheDocument()
  })

  it("dice por qué no se puede abrir", async () => {
    servidorDePrueba({
      ...BASE,
      [LEER]: error(403, { codigo: "no_evalua_al_grupo", mensaje: "No evaluás a este grupo." }),
    })
    montarEn(RUTA)
    expect(await screen.findByRole("alert")).toHaveTextContent("No evaluás a este grupo.")
    cleanup()

    servidorDePrueba({ ...BASE, [LEER]: sinRed })
    montarEn(RUTA)
    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudo cargar la evaluación.")
  })
})
