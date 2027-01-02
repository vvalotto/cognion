import { cleanup, render, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter } from "react-router"
import { afterEach, describe, expect, it, vi } from "vitest"

import type { MiEntrega, MiTrabajo } from "@/lib/mis-trabajos-practicos-api"

import { MisTrabajosPracticos } from "./MisTrabajosPracticos"
import { error, servidorDePrueba } from "./_servidor-de-prueba"

const LISTA = "GET /mis-trabajos-practicos"
const ENCABEZADO = {
  id: "t1",
  nombre: "TP integrador",
  materia_nombre: "Gestión de Proyectos",
  horario: "Jueves 16:00",
}
const SIN_NOTA = { nota: null, ausente: false, oral: null, material: null } as const

const entrega = (cambios: Partial<MiEntrega> = {}): MiEntrega => ({
  id: "e1",
  nombre: "Acta",
  consigna: "Presentar el acta",
  estado: "sin_nota",
  nota: null,
  criterios: [{ texto: "Alcance", nota: null }],
  ...cambios,
})
const trabajo = (cambios: Partial<MiTrabajo> = {}): MiTrabajo => ({
  ...ENCABEZADO,
  pesos: { entregas: 70, oral: 20, material: 10 },
  grupo: {
    nombre: "Grupo 1",
    integrantes: [
      { nombre: "Ana", soy_yo: true },
      { nombre: "Bruno", soy_yo: false },
      { nombre: "Carla", soy_yo: false },
    ],
  },
  entregas: [entrega()],
  promedio: null,
  entregas_con_nota: 0,
  entregas_que_cuentan: 1,
  final: { estado: "sin_nota", ...SIN_NOTA },
  ...cambios,
})

function montar(cambios: Partial<MiTrabajo> = {}) {
  servidorDePrueba({ [LISTA]: [ENCABEZADO], [`${LISTA}/t1`]: trabajo(cambios) })
  return mostrar()
}
const UNO = "/mis-trabajos-practicos?trabajo=t1"
const mostrar = (ruta = UNO) =>
  render(
    <MemoryRouter initialEntries={[ruta]}>
      <MisTrabajosPracticos />
    </MemoryRouter>,
  )
const punto = async (nombre: string) =>
  (await screen.findByText(nombre, { selector: "li b" })).closest("li") as HTMLElement

describe("MisTrabajosPracticos", () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it("sin notas muestra el grupo, la rúbrica y cómo se calcula la final", async () => {
    montar()

    expect(await screen.findByText("Con Bruno y Carla")).toBeInTheDocument()
    expect(screen.getByText(/Todavía no hay notas/)).toBeInTheDocument()
    const acta = await punto("Acta")
    expect(acta).toHaveTextContent("ActaSin notaPresentar el actaAlcance")
    expect(await punto("Nota final")).toHaveTextContent(
      "Se calcula con 70 % entregas, 20 % oral y 10 % material.",
    )
    expect(screen.queryByRole("combobox")).not.toBeInTheDocument()
  })

  it("una cerrada muestra su nota y la de cada criterio; las demás dicen en qué están", async () => {
    const nota = { valor: "7.75", nivel: "alcanzado" } as const
    montar({
      entregas: [
        entrega({
          estado: "cerrada",
          nota,
          criterios: [{ texto: "Alcance", nota: { valor: "9.25", nivel: "superado" } }],
        }),
        entrega({ id: "e2", nombre: "Cronograma", estado: "en_revision" }),
        entrega({ id: "e3", nombre: "Riesgos", estado: "anulada" }),
      ],
      promedio: nota,
      entregas_con_nota: 1,
      entregas_que_cuentan: 2,
    })

    const acta = await punto("Acta")
    await userEvent.click(within(acta).getByText("Acta"))
    expect(acta).toHaveTextContent("Acta · 7,75, Alcanzado")
    expect(acta).toHaveTextContent("Alcance9,25, Superado")
    expect(await punto("Cronograma")).toHaveTextContent("En revisión")
    expect(await punto("Riesgos")).toHaveTextContent("Anulada: no cuenta")
    expect(screen.getByText("1 de 2 entregas con nota")).toBeInTheDocument()
  })

  it("la final cerrada muestra el número, el nivel y de dónde sale", async () => {
    montar({
      final: {
        estado: "cerrada",
        nota: {
          valor: 8,
          nivel: "alcanzado",
          calculo: { entregas: "4.90", oral: "1.50", material: "1.00", total: "7.40" },
        },
        ausente: false,
        oral: "7.50",
        material: "superado",
      },
    })

    const final = await punto("Nota final")
    expect(final).toHaveTextContent("8 · Alcanzado")
    expect(final).toHaveTextContent("Entregas 4,90 + oral 1,50 + material 1,00 = 7,40")
    expect(final).toHaveTextContent("Tu oral7,5")
    expect(final).toHaveTextContent("Material del grupoSuperado")
  })

  it("con ausencia al oral lo dice; reabierta, «En revisión»", async () => {
    montar({
      final: {
        ...SIN_NOTA,
        estado: "cerrada",
        nota: { valor: 4, nivel: "insuficiente", calculo: null },
        ausente: true,
      },
    })
    expect(await punto("Nota final")).toHaveTextContent(
      "4 · InsuficienteNo te presentaste al oral.",
    )
    cleanup()

    montar({ final: { ...SIN_NOTA, estado: "en_revision" } })
    expect(await punto("Nota final")).toHaveTextContent("En revisión")
  })

  it("sin grupo y sin trabajos lo dice", async () => {
    montar({ grupo: null })
    expect(
      await screen.findByText("Todavía no tenés grupo. Lo arma tu docente."),
    ).toBeInTheDocument()
    cleanup()

    servidorDePrueba({ [LISTA]: [] })
    mostrar("/mis-trabajos-practicos")
    expect(await screen.findByText("No tenés trabajos prácticos.")).toBeInTheDocument()
  })

  it("parte de las materias y abre el trabajo elegido", async () => {
    const otro = { ...ENCABEZADO, id: "t2", nombre: "TP de diseño", materia_nombre: "Ingeniería" }
    servidorDePrueba({ [LISTA]: [ENCABEZADO, otro], [`${LISTA}/t2`]: trabajo(otro) })
    mostrar("/mis-trabajos-practicos")

    const ingenieria = within(await screen.findByRole("region", { name: "Ingeniería" }))
    expect(screen.getByRole("region", { name: "Gestión de Proyectos" })).toHaveTextContent(
      "TP integradorJueves 16:00",
    )
    await userEvent.click(ingenieria.getByRole("link", { name: /TP de diseño/ }))

    expect(await screen.findByRole("heading", { name: "TP de diseño" })).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Trabajos prácticos" })).toHaveAttribute(
      "href",
      "/mis-trabajos-practicos",
    )
  })

  it("dice si no se pudo cargar", async () => {
    servidorDePrueba({ [LISTA]: error(500, "x"), [`${LISTA}/t1`]: error(500, "x") })
    mostrar("/mis-trabajos-practicos")
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "No se pudieron cargar tus trabajos prácticos.",
    )
    cleanup()

    mostrar()
    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudieron cargar tus notas.")
  })
})
