import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { InscripcionesDeCuenta } from "@/pages/cuentas/InscripcionesDeCuenta"

function json(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function comision(id: string, materiaId: string, horario: string, yaCursa: boolean) {
  return {
    id,
    materia_id: materiaId,
    materia: materiaId === "m1" ? "Ingeniería de Software" : "Gestión de Proyectos",
    horario,
    docentes: ["Víctor Valotto"],
    ya_cursa_la_materia: yaCursa,
  }
}

const listas = {
  cursando: [comision("c1", "m1", "Lunes 14", true)],
  abiertas: [comision("c2", "m1", "Martes 10", true), comision("c3", "m2", "Jueves 8", false)],
  anteriores: [
    {
      id: "c0",
      materia_id: "m2",
      materia: "Gestión de Proyectos",
      horario: "Viernes 9",
      docentes: [],
      motivo: "de_baja",
      fecha: "2025-08-01T10:00:00Z",
    },
  ],
}

function renderBloque(activa = true) {
  render(<InscripcionesDeCuenta usuarioId="u1" nombre="Juan Benítez" activa={activa} />)
  return userEvent.setup()
}

function pedido(indice: number) {
  const [url, init] = vi.mocked(fetch).mock.calls[indice]
  return { url: String(url), method: init?.method, body: init?.body }
}

describe("InscripcionesDeCuenta", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
    vi.mocked(fetch).mockImplementation(async () => json(200, listas))
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("muestra lo que cursa y las cursadas anteriores con su motivo", async () => {
    renderBloque()

    expect(await screen.findByText("Lunes 14 · Víctor Valotto")).toBeInTheDocument()
    expect(screen.getByText("Gestión de Proyectos · Viernes 9 · 2025")).toBeInTheDocument()
    expect(screen.getByText("De baja")).toBeInTheDocument()
  })

  it("una cuenta inactiva no ofrece inscribir", async () => {
    renderBloque(false)

    await screen.findByText("Cursando")
    expect(screen.queryByText("Inscribir en una comisión")).not.toBeInTheDocument()
  })

  it("si ya cursa la materia avisa y cambia de comisión", async () => {
    const user = renderBloque()

    await user.click(await screen.findByText("Inscribir en una comisión"))
    expect(screen.getByRole("dialog")).toHaveTextContent("Ya cursa Ingeniería de Software en Lunes 14")
    await user.click(screen.getByRole("button", { name: "Cambiar de comisión" }))

    expect(await screen.findByRole("status")).toHaveTextContent("Cambiaste a Juan Benítez")
    expect(pedido(1).url).toMatch(/\/cuentas\/u1\/inscripciones\/cambio$/)
    expect(pedido(1).body).toContain("c2")
  })

  it("inscribe en una materia que no cursa", async () => {
    const user = renderBloque()

    await user.click(await screen.findByText("Inscribir en una comisión"))
    await user.selectOptions(screen.getByRole("combobox", { name: "Comisión" }), "c3")
    await user.click(screen.getByRole("button", { name: "Inscribir" }))

    await screen.findByRole("status")
    expect(pedido(1).url).toMatch(/\/cuentas\/u1\/inscripciones$/)
    expect(pedido(1).method).toBe("POST")
  })

  it("sin comisiones abiertas lo dice", async () => {
    vi.mocked(fetch).mockImplementation(async () => json(200, { ...listas, abiertas: [] }))
    const user = renderBloque()

    await user.click(await screen.findByText("Inscribir en una comisión"))

    expect(screen.getByRole("dialog")).toHaveTextContent("No hay comisiones abiertas")
  })

  it("da de baja y vuelve a pedir las listas", async () => {
    const user = renderBloque()

    await user.click(await screen.findByRole("button", { name: "Dar de baja de Ingeniería de Software" }))
    vi.mocked(fetch).mockResolvedValueOnce(new Response(null, { status: 204 }))
    await user.click(screen.getByRole("button", { name: "Dar de baja" }))

    expect(await screen.findByRole("status")).toHaveTextContent("Diste de baja a Juan Benítez")
    expect(pedido(1).url).toMatch(/\/comisiones\/c1\/estudiantes\/u1$/)
    expect(pedido(2).url).toMatch(/\/cuentas\/u1\/comisiones$/)
  })

  it("con una evaluación a medias explica por qué no se puede", async () => {
    const user = renderBloque()

    await user.click(await screen.findByRole("button", { name: "Dar de baja de Ingeniería de Software" }))
    vi.mocked(fetch).mockResolvedValueOnce(
      json(409, { detail: { codigo: "tiene_evaluacion_sin_terminar", mensaje: "x" } }),
    )
    await user.click(screen.getByRole("button", { name: "Dar de baja" }))

    expect(
      await screen.findByRole("dialog", { name: "No se puede dar de baja a Juan Benítez todavía" }),
    ).toBeInTheDocument()
  })
})
