import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { MiDesempeno } from "@/pages/analytics/MiDesempeno"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

const IS_ABIERTA = {
  id: "c-is",
  materia_id: "m-is",
  materia: "Ingeniería de Software",
  horario: "Lunes 18:00",
  docentes: ["Ana"],
  ya_cursa_la_materia: true,
}
const GP_ANTERIOR = {
  id: "c-gp",
  materia_id: "m-gp",
  materia: "Gestión de Proyectos",
  horario: "Martes 10:00",
  docentes: ["Beto"],
  motivo: "cerrada",
  fecha: "2026-11-01T00:00:00Z",
}

function comisiones(cursando: unknown[], anteriores: unknown[]) {
  return { cursando, abiertas: [], anteriores }
}

function evaluacion(actividadId: string, titulo: string, apertura: string | null) {
  return {
    evaluacion_id: `ev-${actividadId}`,
    actividad_id: actividadId,
    finalizada_en: "2026-08-30T10:00:00Z",
    cantidad_correctas: 14,
    cantidad_incorrectas: 3,
    actividad_titulo: titulo,
    actividad_apertura: apertura,
  }
}

function desempeno(evaluaciones: unknown[]) {
  return {
    evaluaciones,
    resumen: {
      total_correctas: 14,
      total_incorrectas: 3,
      porcentaje_acierto: 82,
      cantidad_evaluaciones: evaluaciones.length,
    },
    sesiones_en_vivo: [],
  }
}

/** Responde por URL; guarda a qué materia y comisión se pidió el desempeño. */
function mockPorUrl(lista: unknown, resultados: Record<string, unknown> = {}) {
  vi.mocked(fetch).mockImplementation(async (input) => {
    const url = String(input)
    if (url.includes("/identidad/estudiante/comisiones")) return jsonResponse(200, lista)
    const comision = new URL(url, "http://x").searchParams.get("comision_id") ?? ""
    return jsonResponse(200, resultados[comision] ?? desempeno([]))
  })
}

function renderPantalla(ruta = "/analytics/mi-desempeno") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <Routes>
        <Route path="/analytics/mi-desempeno" element={<MiDesempeno />} />
        <Route path="/mis-materias" element={<p>Pantalla de Mis materias</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

function pedidosDeDesempeno() {
  return vi
    .mocked(fetch)
    .mock.calls.map(([url]) => String(url))
    .filter((url) => url.includes("/mi-desempeno"))
}

describe("MiDesempeno (US-13.2.4)", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("ofrece lo que cursa primero y luego las cursadas anteriores, y abre la primera", async () => {
    mockPorUrl(comisiones([IS_ABIERTA], [GP_ANTERIOR]), {
      "c-is": desempeno([evaluacion("a1", "Parcial 1", "2026-08-01T00:00:00Z")]),
    })
    renderPantalla()

    expect(await screen.findByText("Parcial 1")).toBeInTheDocument()
    const opciones = screen.getAllByRole("option").map((o) => o.textContent)
    expect(opciones).toEqual([
      "Ingeniería de Software · Lunes 18:00 (cursando)",
      "Gestión de Proyectos · Martes 10:00 (cerrada)",
    ])
    expect(pedidosDeDesempeno()[0]).toContain("/materias/m-is/mi-desempeno?comision_id=c-is")
    expect(screen.queryByText(/cursada anterior/)).not.toBeInTheDocument()
  })

  it("al elegir una cursada anterior pide solo esa comisión, avisa que es de consulta y nombra la actividad", async () => {
    mockPorUrl(comisiones([IS_ABIERTA], [GP_ANTERIOR]), {
      "c-gp": desempeno([evaluacion("a9", "Parcial viejo", "2026-05-01T00:00:00Z")]),
    })
    renderPantalla()
    await screen.findByRole("combobox", { name: "Materia y comisión" })

    await userEvent
      .setup()
      .selectOptions(screen.getByRole("combobox"), "Gestión de Proyectos · Martes 10:00 (cerrada)")

    expect(await screen.findByText("Parcial viejo")).toBeInTheDocument()
    expect(screen.getByText("Estás viendo una cursada anterior. Es solo de consulta.")).toBeInTheDocument()
    expect(pedidosDeDesempeno().at(-1)).toContain("/materias/m-gp/mi-desempeno?comision_id=c-gp")
  })

  it("una actividad sin título se nombra con su fecha de apertura", async () => {
    mockPorUrl(comisiones([IS_ABIERTA], []), {
      "c-is": desempeno([evaluacion("a1", "", "2026-08-01T12:00:00Z")]),
    })
    renderPantalla()

    expect(await screen.findByText(/^Actividad del /)).toBeInTheDocument()
  })

  it("?comision= abre la pantalla con esa cursada elegida", async () => {
    mockPorUrl(comisiones([IS_ABIERTA], [GP_ANTERIOR]))
    renderPantalla("/analytics/mi-desempeno?comision=c-gp")

    expect(
      await screen.findByText("Estás viendo una cursada anterior. Es solo de consulta."),
    ).toBeInTheDocument()
    await waitFor(() => expect(pedidosDeDesempeno()[0]).toContain("comision_id=c-gp"))
  })

  it("una cursada anterior sin nada rendido muestra el detalle vacío", async () => {
    mockPorUrl(comisiones([], [{ ...GP_ANTERIOR, motivo: "la_dejaste" }]))
    renderPantalla()

    expect(
      await screen.findByText("Todavía no finalizaste ninguna evaluación de esta comisión."),
    ).toBeInTheDocument()
    expect(screen.getByRole("option", { name: /\(la dejaste\)/ })).toBeInTheDocument()
  })

  it("sin comisiones ni cursadas anteriores muestra el estado vacío y lleva a Mis materias", async () => {
    mockPorUrl(comisiones([], []))
    renderPantalla()

    expect(await screen.findByText("Todavía no hay resultados para mostrar.")).toBeInTheDocument()
    expect(pedidosDeDesempeno()).toHaveLength(0)
    await userEvent.setup().click(screen.getByRole("button", { name: "Ir a Mis materias" }))
    expect(await screen.findByText("Pantalla de Mis materias")).toBeInTheDocument()
  })

  it("si falla la carga muestra el error", async () => {
    vi.mocked(fetch).mockImplementation(async (input) => {
      if (String(input).includes("/comisiones")) {
        return jsonResponse(200, comisiones([IS_ABIERTA], []))
      }
      return jsonResponse(500, { detail: "boom" })
    })
    renderPantalla()

    expect(await screen.findByRole("alert")).toHaveTextContent("No se pudo cargar tu desempeño")
  })
})
