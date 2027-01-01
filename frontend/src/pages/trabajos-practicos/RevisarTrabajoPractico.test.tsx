import { cleanup, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import type { Revision } from "@/lib/revision-api"

import { montarEn } from "./_montar"
import { enTablero, error, OTRO, revision, servidorDePrueba, trabajo, YO } from "./_servidor-de-prueba"

const DE = (que: string, grupo = "g1") =>
  `/trabajos-practicos/t1/comisiones/c1/grupos/${grupo}/entregas/e1/${que}`
const LEER = "GET /grupos/g1/entregas/e1/revision"
const CERRAR = "POST /grupos/g1/entregas/e1/cierre"
const REABRIR = "POST /grupos/g1/entregas/e1/reapertura"
const TABLERO = "GET /trabajos-practicos/t1/comisiones/c1/entregas/e1/tablero"
const TODOS = [
  { ...YO, confirmo: true },
  { ...OTRO, confirmo: true },
]
const CERRADA = revision({ estado: "cerrada", cerrada_por: YO.nombre })
const BASE = {
  [LEER]: revision(),
  [TABLERO]: {
    entrega_id: "e1",
    grupos: [enTablero(1, { confirme: true, estado: "falta_otro_docente" }), enTablero(3)],
  },
  "GET /trabajos-practicos/t1": trabajo(),
}
const conNota = (valor: string, nivel: "alcanzado" | "superado"): Revision => {
  const una = revision()
  return { ...una, notas: una.notas && { ...una.notas, nota: { valor, nivel } } }
}
const boton = (name: string) => screen.findByRole("button", { name })

describe("RevisarTrabajoPractico", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("muestra la nota, quién falta, qué puso cada uno y las observaciones", async () => {
    servidorDePrueba(BASE)
    montarEn(DE("revision"))

    expect(await screen.findByText("Nota provisoria")).toBeInTheDocument()
    expect(screen.getByText("Falta Martín Sosa. La nota cambia cuando confirme.")).toBeInTheDocument()
    const filas = within(screen.getByRole("table")).getAllByRole("row")
    expect(filas[0]).toHaveTextContent("CriterioLauraMartín")
    expect(filas[1]).toHaveTextContent("Objetivos clarosAAlcanzado–")
    expect(filas[3]).toHaveTextContent("Nota8,50–")
    expect(screen.getByText("Buen trabajo")).toBeInTheDocument()
    expect(screen.getByText("Historial (1)")).toBeInTheDocument()
    expect(await screen.findByRole("link", { name: "Evaluar Grupo 3" })).toHaveAttribute(
      "href",
      DE("evaluacion", "g3"),
    )
    expect(screen.getByRole("link", { name: "Corregir lo mío" })).toHaveAttribute(
      "href",
      DE("evaluacion"),
    )
  })

  it("al cerrar dice la nota y quién no cuenta, y manda la nota que se vio", async () => {
    const escrituras = servidorDePrueba({ ...BASE, [CERRAR]: CERRADA })
    montarEn(DE("revision"))
    const user = userEvent.setup()

    await user.click(await boton("Cerrar y mostrar al grupo"))
    const dialogo = screen.getByRole("dialog")
    expect(dialogo).toHaveTextContent("El grupo va a ver su nota: 8,50, Superado.")
    expect(dialogo).toHaveTextContent("Falta Martín Sosa. Si cerrás ahora, no cuenta en el promedio.")
    await user.click(screen.getByRole("button", { name: "Cerrar y mostrar" }))

    expect(await screen.findByText("Cerrada por Laura Paz. El grupo ya ve su nota.")).toBeInTheDocument()
    expect(screen.getByRole("status")).toHaveTextContent("Cerraste la entrega.")
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
    expect(await boton("Reabrir la entrega")).toBeInTheDocument()
    expect(escrituras).toEqual([{ clave: CERRAR, body: { nota: "8.50" } }])
  })

  it("si la nota cambió, no cierra y muestra la nueva en el mismo diálogo", async () => {
    const servidor: Record<string, unknown> = {
      ...BASE,
      [CERRAR]: () => {
        servidor[LEER] = conNota("7.75", "alcanzado")
        return error(409, { codigo: "nota_cambiada", mensaje: "La nota cambió mientras la revisabas." })
      },
    }
    const escrituras = servidorDePrueba(servidor)
    montarEn(DE("revision"))
    const user = userEvent.setup()

    await user.click(await boton("Cerrar y mostrar al grupo"))
    await user.click(screen.getByRole("button", { name: "Cerrar y mostrar" }))

    const dialogo = screen.getByRole("dialog")
    expect(await within(dialogo).findByRole("alert")).toHaveTextContent("La nota cambió")
    expect(await within(dialogo).findByText("7,75")).toBeInTheDocument()
    servidor[CERRAR] = CERRADA
    await user.click(screen.getByRole("button", { name: "Cerrar y mostrar" }))
    expect(await boton("Reabrir la entrega")).toBeInTheDocument()
    expect(escrituras.map(({ body }) => body)).toEqual([{ nota: "8.50" }, { nota: "7.75" }])
  })

  it("si otro docente la cerró antes, se cierra el diálogo y lo dice", async () => {
    const servidor: Record<string, unknown> = {
      ...BASE,
      [CERRAR]: () => {
        servidor[LEER] = revision({ estado: "cerrada", cerrada_por: OTRO.nombre, docentes: TODOS })
        return error(409, { codigo: "entrega_cerrada", mensaje: "La entrega está cerrada." })
      },
    }
    servidorDePrueba(servidor)
    montarEn(DE("revision"))
    const user = userEvent.setup()

    await user.click(await boton("Cerrar y mostrar al grupo"))
    await user.click(screen.getByRole("button", { name: "Cerrar y mostrar" }))

    expect(await screen.findByText(/Cerrada por Martín Sosa/)).toBeInTheDocument()
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
    expect(screen.getByRole("alert")).toHaveTextContent("La entrega está cerrada.")
  })

  it("reabre y cuenta la historia", async () => {
    const reabierta = revision({ estado: "reabierta", docentes: TODOS })
    const [primero] = reabierta.notas?.historial ?? []
    reabierta.notas!.historial = [
      primero,
      { ...primero, hecho: "entrega_cerrada" },
      { ...primero, hecho: "entrega_reabierta", docente: OTRO.nombre },
      {
        ...primero,
        hecho: "criterio_corregido",
        criterio: "Interesados",
        anterior: "superado",
        nuevo: "alcanzado",
        nota: "7.00",
      },
      { ...primero, hecho: "observacion_corregida" },
    ]
    servidorDePrueba({ ...BASE, [LEER]: CERRADA, [REABRIR]: reabierta })
    montarEn(DE("revision"))
    const user = userEvent.setup()

    await user.click(await boton("Reabrir la entrega"))
    expect(screen.getByRole("dialog")).toHaveTextContent("El grupo deja de ver la nota")
    await user.click(screen.getByRole("button", { name: "Cancelar" }))
    await user.click(await boton("Reabrir la entrega"))
    await user.click(screen.getByRole("button", { name: "Reabrir" }))

    expect(await screen.findByText(/el grupo ve «En revisión»/)).toBeInTheDocument()
    expect(screen.getByText(/Confirmaron todos/)).toBeInTheDocument()
    const historial = screen.getByText("Historial (5)").closest("details") as HTMLElement
    expect([...historial.querySelectorAll("li")].map((li) => li.textContent?.split(" · ")[1])).toEqual([
      "Laura Paz confirmó su evaluación. La nota quedó en 8,50",
      "Laura Paz cerró la entrega con 8,50",
      "Martín Sosa reabrió la entrega",
      "Laura Paz corrigió «Interesados» de Superado a Alcanzado. La nota quedó en 7,00",
      "Laura Paz cambió su observación",
    ])
  })

  it("sin confirmar la propia no muestra notas y lleva a evaluar", async () => {
    servidorDePrueba({ ...BASE, [LEER]: revision({ notas: null }) })
    montarEn(DE("revision"))

    expect(await screen.findByText("Primero confirmá tu evaluación.")).toBeInTheDocument()
    await screen.findByRole("link", { name: "Evaluar Grupo 3" })
    const evaluar = screen.getAllByRole("link", { name: "Evaluar" }) // la del menú y la del grupo
    expect(evaluar[1]).toHaveAttribute("href", DE("evaluacion"))
    expect(screen.queryByRole("button", { name: /Cerrar/ })).not.toBeInTheDocument()
  })

  it("de un grupo ajeno dice quiénes lo evalúan y, cerrada, muestra la nota sin acciones", async () => {
    servidorDePrueba({ ...BASE, [LEER]: revision({ notas: null, me_toca: false }) })
    montarEn(DE("revision"))
    expect(
      await screen.findByText(/lo evalúan Laura Paz y Martín Sosa. Vas a ver las notas cuando/),
    ).toBeInTheDocument()
    cleanup()

    servidorDePrueba({ ...BASE, [LEER]: { ...CERRADA, me_toca: false } })
    montarEn(DE("revision"))
    expect(await screen.findByText("Nota de la entrega")).toBeInTheDocument()
    expect(await screen.findByRole("link", { name: "Evaluar Grupo 3" })).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: /Reabrir/ })).not.toBeInTheDocument()
  })

  it("con la comisión cerrada o la entrega anulada queda solo para consultar", async () => {
    const [aplicacion] = trabajo().aplicaciones
    servidorDePrueba({
      ...BASE,
      "GET /trabajos-practicos/t1": trabajo({ aplicaciones: [{ ...aplicacion, abierta: false }] }),
    })
    montarEn(DE("revision"))
    expect(await screen.findByText(/La comisión está cerrada/)).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: /Cerrar/ })).not.toBeInTheDocument()
    expect(screen.queryByRole("link", { name: /Evaluar Grupo/ })).not.toBeInTheDocument()
    cleanup()

    servidorDePrueba({
      ...BASE,
      "GET /trabajos-practicos/t1": trabajo({
        aplicaciones: [{ ...aplicacion, entregas_anuladas: ["e1"] }],
      }),
    })
    montarEn(DE("revision"))
    expect(await screen.findByText(/está anulada en esta comisión/)).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: /Cerrar/ })).not.toBeInTheDocument()
  })

  it("avisa si no se pudo cargar", async () => {
    servidorDePrueba({ ...BASE, [LEER]: error(404, { codigo: "x", mensaje: "El grupo no existe." }) })
    montarEn(DE("revision"))

    expect(await screen.findByRole("alert")).toHaveTextContent("El grupo no existe.")
  })
})
