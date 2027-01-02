import { cleanup, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import type { CambioFinal, Final } from "@/lib/final-api"

import { montarEn } from "./_montar"
import { BRUNO, error, final, finalDe, OTRO, servidorDePrueba, trabajo } from "./_servidor-de-prueba"

const RUTA = "/trabajos-practicos/t1/comisiones/c1/grupos/g1/final"
const LEER = "GET /grupos/g1/final"
const oral = (nota: number | null) => [{ docente_id: OTRO.id, nombre: OTRO.nombre, nota }]
const PENDIENTE = { mi_oral: null, nota: null, falta: ["cerrar «Cronograma»", "el oral"] }
const boton = (name: string | RegExp) => screen.findByRole("button", { name })

function montar(una: Final, otros: Record<string, unknown> = {}) {
  const escrituras = servidorDePrueba({
    "GET /trabajos-practicos/t1": trabajo(),
    [LEER]: una,
    ...otros,
  })
  montarEn(RUTA)
  return escrituras
}

describe("FinalTrabajoPractico", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("muestra el material, el oral de cada uno y de dónde sale su nota", async () => {
    montar(final({ estudiantes: [finalDe({ otros_orales: oral(7) }), finalDe({ ...BRUNO, ...PENDIENTE })] }))

    const material = within(await screen.findByRole("group", { name: "Material del grupo" }))
    expect(material.getByRole("button", { name: "Superado" })).toHaveAttribute("aria-pressed", "true")
    expect(screen.getByText("Tu nota: 8 · Martín: 7")).toBeInTheDocument()
    expect(screen.getByText("8 · Alcanzado")).toBeInTheDocument()
    expect(screen.getByText(/Entregas 5,43 \+ oral 1,60 \+ material 1,00 = 8,03/)).toBeInTheDocument()
    expect(screen.getByText("Sin nota oral")).toBeInTheDocument()
    expect(
      screen.getByText("Nota final pendiente: falta cerrar «Cronograma» y el oral."),
    ).toBeInTheDocument()
    expect(await screen.findByText("Para cerrar falta completar a Bruno Díaz.")).toBeInTheDocument()
    expect(await boton("Cerrar y mostrar a los estudiantes")).toBeDisabled()
  })

  it("carga el material y el oral con un toque", async () => {
    const vacia = final({ material: null, estudiantes: [finalDe(PENDIENTE)] })
    const escrituras = montar(vacia, {
      "PUT /grupos/g1/final/material": { ...vacia, material: "alcanzado" },
      "PUT /grupos/g1/final/orales/s1": final({ estudiantes: [finalDe()] }),
    })
    const user = userEvent.setup()

    expect(await boton(/^Poner nota/)).toBeInTheDocument()
    await user.click(await boton("Alcanzado"))
    expect(await boton("Alcanzado")).toHaveAttribute("aria-pressed", "true")
    await user.click(await boton("Poner nota, Ana Gómez"))
    await user.click(screen.getByRole("button", { name: "8" }))

    expect(await screen.findByText("Tu nota: 8")).toBeInTheDocument()
    expect(escrituras.map(({ body }) => body)).toEqual([{ valor: "alcanzado" }, { nota: 8 }])
    await user.click(await boton("Listo, Ana Gómez"))
    expect(screen.queryByRole("group", { name: /Nota oral/ })).not.toBeInTheDocument()
    expect(await boton("Cambiar, Ana Gómez")).toHaveAttribute("aria-expanded", "false")
  })

  it("marca ausente con confirmación y lo deshace sin ella", async () => {
    const ausente = finalDe({
      ausente: true,
      nota: { valor: 4, nivel: "insuficiente", calculo: null },
    })
    const escrituras = montar(final(), {
      "PUT /grupos/g1/final/ausencias/s1": final({ estudiantes: [ausente] }),
      "DELETE /grupos/g1/final/ausencias/s1": final({ estudiantes: [finalDe()] }),
    })
    const user = userEvent.setup()

    await user.click(await boton("Cambiar, Ana Gómez"))
    await user.click(await boton("No se presentó al oral"))
    expect(screen.getByRole("dialog")).toHaveTextContent("Su nota final queda en 4, Insuficiente")
    await user.click(await boton("Marcar ausente"))

    expect(await screen.findByText(/no cuentan las entregas ni el material/)).toBeInTheDocument()
    expect(screen.getByText("4 · Insuficiente")).toBeInTheDocument()
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument()
    await user.click(await boton("Cambiar, Ana Gómez"))
    expect(screen.queryByRole("group", { name: /Nota oral/ })).not.toBeInTheDocument()
    await user.click(await boton("Sí se presentó"))

    expect(await screen.findByText("Tu nota: 8")).toBeInTheDocument()
    expect(escrituras.map(({ clave }) => clave.split(" ")[0])).toEqual(["PUT", "DELETE"])
  })

  it("lo que no se ve todavía lo dice, también al cerrar, y no lo manda", async () => {
    const oculta = finalDe({
      ...BRUNO,
      mi_oral: null,
      otros_orales: oral(null),
      nota: null,
      nota_oculta: true,
    })
    const escrituras = montar(final({ estudiantes: [finalDe(), oculta] }), {
      "POST /grupos/g1/final/cierre": final({ estado: "cerrada", cerrada_por: "Laura Paz" }),
    })
    const user = userEvent.setup()

    expect(await screen.findByText("Martín ya puso su nota")).toBeInTheDocument()
    expect(screen.getByText(/Vas a ver el cálculo cuando pongas tu nota/)).toBeInTheDocument()
    await user.click(await boton("Cerrar y mostrar a los estudiantes"))
    const filas = within(screen.getByRole("dialog")).getAllByRole("listitem")
    expect(filas.map(({ textContent }) => textContent)).toEqual([
      "Ana Gómez: 8, Alcanzado",
      "Bruno Díaz: la vas a ver al cerrar",
    ])
    await user.click(await boton("Cerrar y mostrar"))

    expect(
      await screen.findByText("Nota final cerrada por Laura Paz. Cada estudiante ya ve la suya."),
    ).toBeInTheDocument()
    expect(escrituras[0].body).toEqual({ notas: { s1: 8 } })
    expect(screen.queryByRole("button", { name: /^Cambiar/ })).not.toBeInTheDocument()
    expect(await boton("Superado")).toBeDisabled()
  })

  it("si una nota cambió, lo dice en el diálogo y muestra la nueva", async () => {
    let una = final()
    montar(una, {
      [LEER]: () => una,
      "POST /grupos/g1/final/cierre": () => {
        una = final({
          estudiantes: [finalDe({ nota: { valor: 7, nivel: "alcanzado", calculo: null } })],
        })
        return error(409, { codigo: "nota_cambiada", mensaje: "La nota cambió mientras la mirabas." })
      },
    })
    const user = userEvent.setup()

    await user.click(await boton("Cerrar y mostrar a los estudiantes"))
    await user.click(await boton("Cerrar y mostrar"))

    const dialogo = await screen.findByRole("dialog")
    expect(await within(dialogo).findByText("La nota cambió mientras la mirabas.")).toBeInTheDocument()
    expect(await within(dialogo).findByText("7")).toBeInTheDocument()
  })

  it("se reabre con confirmación", async () => {
    montar(final({ estado: "cerrada", cerrada_por: OTRO.nombre }), {
      "POST /grupos/g1/final/reapertura": final({ estado: "reabierta" }),
    })
    const user = userEvent.setup()

    await user.click(await boton("Reabrir la nota final"))
    await user.click(await boton("Reabrir"))

    expect(
      await screen.findByText("Reabierta: los estudiantes ven «En revisión»."),
    ).toBeInTheDocument()
  })

  it("cuenta en el historial qué pasó", async () => {
    const cambio = (hecho: CambioFinal["hecho"], cambios: Partial<CambioFinal> = {}): CambioFinal => ({
      hecho,
      docente: "Laura Paz",
      en: "2026-11-10T18:20:00Z",
      estudiante: "Ana Gómez",
      anterior: "",
      nuevo: "",
      ...cambios,
    })
    montar(
      final({
        historial: [
          cambio("material_evaluado", { estudiante: null, anterior: "alcanzado", nuevo: "superado" }),
          cambio("oral_puesto", { nuevo: "8" }),
          cambio("ausencia_marcada"),
          cambio("ausencia_quitada"),
          cambio("estudiante_recibido"),
          cambio("nota_guardada", { anterior: "7", nuevo: "8" }),
          cambio("final_cerrada", { estudiante: null }),
          cambio("final_reabierta", { estudiante: null }),
        ],
      }),
    )

    expect(await screen.findByText("Historial (8)")).toBeInTheDocument()
    for (const texto of [
      "calificó el material: Superado (era Alcanzado)",
      "puso 8 en el oral de Ana Gómez",
      "marcó ausente a Ana Gómez",
      "quitó la ausencia de Ana Gómez",
      "pasó a Ana Gómez a este grupo, con su oral",
      "cerró la nota de Ana Gómez con 8 (era 7)",
      "cerró la nota final",
      "reabrió la nota final",
    ])
      expect(screen.getByText((visto) => visto.endsWith(`Laura Paz ${texto}`))).toBeInTheDocument()
  })

  it("quien no evalúa al grupo, o una comisión cerrada, solo consulta", async () => {
    const otros_orales = [...oral(null), { docente_id: "d3", nombre: "Inés Roa", nota: null }]
    const ajena = finalDe({ mi_oral: null, otros_orales, nota: null, nota_oculta: true })
    montar(final({ me_toca: false, estudiantes: [ajena] }), {
      "GET /trabajos-practicos/t1": trabajo({
        aplicaciones: [
          { comision_id: "c1", horario: "Jueves 16:00", abierta: false, entregas_anuladas: [] },
        ],
      }),
    })

    expect(await screen.findByText("Vas a ver la nota cuando la cierren.")).toBeInTheDocument()
    expect(screen.getByText("Martín e Inés ya pusieron su nota")).toBeInTheDocument()
    expect(await screen.findByText(/queda solo para consultar/)).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: /nota/i })).not.toBeInTheDocument()
  })

  it("si no se puede cargar, lo dice", async () => {
    montar(final(), { [LEER]: error(404, "Grupo no encontrado") })

    expect(await screen.findByRole("alert")).toHaveTextContent("Grupo no encontrado")
  })
})
