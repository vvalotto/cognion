import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { MisActividades } from "@/pages/actividad-evaluativa/MisActividades"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function actividad(materiaId: string, titulo: string) {
  return {
    id: `act-${materiaId}`,
    materia_id: materiaId,
    titulo,
    fecha_apertura: "2026-08-01T00:00:00+00:00",
    fecha_cierre: "2099-09-01T00:00:00+00:00",
    estado: "pendiente",
    evaluacion_id: null,
  }
}

/** Responde por URL: cada materia pide sus actividades y todas piden las sesiones en vivo. */
function mockPorUrl(materias: { id: string; nombre: string }[]) {
  vi.mocked(fetch).mockImplementation(async (input) => {
    const url = String(input)
    if (url.includes("/sesiones-en-vivo")) return jsonResponse(200, [])
    if (url.includes("/identidad/estudiante/materias")) return jsonResponse(200, materias)
    const materiaId = new URL(url, "http://x").searchParams.get("materia_id") ?? ""
    return jsonResponse(200, [actividad(materiaId, `Parcial de ${materiaId}`)])
  })
}

function renderPantalla() {
  return render(
    <MemoryRouter initialEntries={["/mis-actividades"]}>
      <Routes>
        <Route path="/mis-actividades" element={<MisActividades />} />
        <Route path="/mis-materias" element={<p>Pantalla de Mis materias</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

describe("MisActividades (US-13.2.4)", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("muestra en una sola pantalla las actividades de cada materia bajo su título", async () => {
    mockPorUrl([
      { id: "m1", nombre: "Ingeniería de Software" },
      { id: "m2", nombre: "Gestión de Proyectos" },
    ])
    renderPantalla()

    expect(await screen.findByText("Parcial de m1")).toBeInTheDocument()
    expect(await screen.findByText("Parcial de m2")).toBeInTheDocument()
    expect(screen.getByRole("heading", { name: "Ingeniería de Software" })).toBeInTheDocument()
    expect(screen.getByRole("heading", { name: "Gestión de Proyectos" })).toBeInTheDocument()
  })

  it("sin comisiones muestra el estado vacío y lleva a Mis materias", async () => {
    mockPorUrl([])
    renderPantalla()

    expect(
      await screen.findByText("Las actividades aparecen cuando te anotás en una comisión."),
    ).toBeInTheDocument()
    await userEvent.setup().click(screen.getByRole("button", { name: "Ir a Mis materias" }))
    expect(await screen.findByText("Pantalla de Mis materias")).toBeInTheDocument()
  })
})
