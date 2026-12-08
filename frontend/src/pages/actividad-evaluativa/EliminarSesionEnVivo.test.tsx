import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { EliminarSesionEnVivo } from "@/pages/actividad-evaluativa/EliminarSesionEnVivo"
import { MATERIAS_TEST } from "@/test/fetch-con-materias"

function json(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

const comision = {
  id: "c1",
  materia_id: "m1",
  horario: "Lunes 18-20hs",
  administrador_id: "a1",
  docentes_asignados: ["d1"],
}

const participante = { estudiante_id: "e1", unido_en: "2026-09-27T10:00:00Z", nombre: "Ana" }

function mockFetch({
  estado = "EnEspera",
  participantes = [participante] as unknown[],
  eliminar = new Response(null, { status: 204 }),
} = {}) {
  vi.mocked(fetch).mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === "POST" && url.endsWith("/sesiones-en-vivo/s1/eliminar")) return eliminar
    if (url.endsWith("/sesiones-en-vivo/s1")) {
      return json(200, { estado, comision_id: "c1", cantidad_preguntas: 5 })
    }
    if (url.endsWith("/sesiones-en-vivo/s1/participantes")) return json(200, participantes)
    if (url.endsWith("/comisiones/c1")) return json(200, comision)
    if (/\/materias(\?[^/]*)?$/.test(url)) return json(200, MATERIAS_TEST)
    throw new Error(`fetch inesperado: ${url}`)
  })
}

function renderPagina() {
  return render(
    <MemoryRouter initialEntries={["/sesiones-en-vivo/s1/eliminar"]}>
      <Routes>
        <Route path="/sesiones-en-vivo/:sesionId/eliminar" element={<EliminarSesionEnVivo />} />
        <Route path="/actividad-evaluativa/comisiones/:comisionId" element={<p>Comisión</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

const confirmar = () => screen.findByRole("button", { name: "Eliminar sesión" })

describe("EliminarSesionEnVivo", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("advierte si hay gente en la sala, elimina y vuelve a la comisión", async () => {
    mockFetch()
    renderPagina()
    const user = userEvent.setup()

    expect(await screen.findByRole("note")).toHaveTextContent("ven que la sesión se canceló")
    await user.click(await confirmar())

    expect(await screen.findByText("Comisión")).toBeVisible()
  })

  it.each([
    ["sin participantes", { participantes: [] }],
    ["cancelada", { estado: "Cancelada" }],
  ])("no advierte en una sesión %s", async (_caso, opciones) => {
    mockFetch(opciones)
    renderPagina()

    await confirmar()
    expect(screen.queryByRole("note")).not.toBeInTheDocument()
  })

  it("muestra el rechazo si la sesión ya se inició", async () => {
    mockFetch({ eliminar: json(422, { detail: "ya iniciada" }) })
    renderPagina()
    const user = userEvent.setup()

    await user.click(await confirmar())

    expect(
      await screen.findByText("La sesión ya no se puede eliminar: ya se inició."),
    ).toBeVisible()
  })

  it("Volver regresa a la comisión sin eliminar", async () => {
    mockFetch()
    renderPagina()
    const user = userEvent.setup()

    await user.click(await screen.findByRole("button", { name: "Volver" }))

    expect(screen.getByText("Comisión")).toBeVisible()
    expect(vi.mocked(fetch).mock.calls.every(([, init]) => init?.method !== "POST")).toBe(true)
  })
})
