import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes, useLocation } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { EliminarActividad } from "@/pages/actividad-evaluativa/EliminarActividad"

function json(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function actividad(estado = "en_curso") {
  return {
    id: "act-1",
    materia_id: "materia-1",
    titulo: "Parcial 1",
    fecha_apertura: "2026-09-20T09:00:00",
    fecha_cierre: "2026-09-27T23:59:00",
    cantidad_preguntas: 10,
    cantidad_intentos_permitidos: 1,
    estado,
    cerrada_manualmente: false,
    cantidad_evaluaciones_activas: 0,
    cantidad_evaluaciones_finalizadas: 0,
  }
}

/** Responde por método: la carga de la actividad y el `POST .../eliminar`. */
function mockFetch(estado = "en_curso", eliminar = new Response(null, { status: 204 })) {
  vi.mocked(fetch).mockImplementation(async (_input, init) =>
    init?.method === "POST" ? eliminar : json(200, actividad(estado)),
  )
}

function cuerpoEnviado(): unknown {
  const post = vi.mocked(fetch).mock.calls.find(([, init]) => init?.method === "POST")
  expect(String(post?.[0])).toContain("/actividades/act-1/eliminar")
  return JSON.parse(String(post?.[1]?.body))
}

function Lista() {
  return <p>Lista {JSON.stringify(useLocation().state)}</p>
}

function renderPagina() {
  return render(
    <MemoryRouter initialEntries={["/actividad-evaluativa/actividades/act-1/eliminar"]}>
      <Routes>
        <Route
          path="/actividad-evaluativa/actividades/:actividadId/eliminar"
          element={<EliminarActividad />}
        />
        <Route path="/actividad-evaluativa/actividades/:actividadId" element={<p>Detalle</p>} />
        <Route
          path="/actividad-evaluativa/materias/:materiaId/actividades"
          element={<Lista />}
        />
      </Routes>
    </MemoryRouter>,
  )
}

const confirmar = () => screen.findByRole("button", { name: "Sí, eliminar actividad" })

describe("EliminarActividad", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("elimina sin avisar si no se marca la casilla, que arranca desmarcada", async () => {
    mockFetch()
    renderPagina()
    const user = userEvent.setup()

    const boton = await confirmar()
    expect(screen.getByRole("checkbox")).not.toBeChecked()
    await user.click(boton)

    expect(await screen.findByText('Lista {"eliminada":"Parcial 1","avisada":false}')).toBeVisible()
    expect(cuerpoEnviado()).toEqual({ avisar_estudiantes: false })
  })

  it("pide el aviso por correo si se marca la casilla", async () => {
    mockFetch("programada")
    renderPagina()
    const user = userEvent.setup()

    const boton = await confirmar()
    await user.click(screen.getByRole("checkbox"))
    await user.click(boton)

    expect(await screen.findByText('Lista {"eliminada":"Parcial 1","avisada":true}')).toBeVisible()
    expect(cuerpoEnviado()).toEqual({ avisar_estudiantes: true })
  })

  it("no ofrece avisar si la actividad está cerrada o vencida", async () => {
    mockFetch("cerrada")
    renderPagina()

    await confirmar()
    expect(screen.queryByRole("checkbox")).not.toBeInTheDocument()
  })

  it("explica el rechazo si un estudiante ya la inició y permite volver", async () => {
    mockFetch("en_curso", json(422, { detail: "tiene evaluaciones" }))
    renderPagina()
    const user = userEvent.setup()

    await user.click(await confirmar())

    expect(
      await screen.findByText("No se puede eliminar: un estudiante ya la inició."),
    ).toBeVisible()
    await user.click(screen.getByRole("button", { name: "Volver a la actividad" }))
    expect(screen.getByText("Detalle")).toBeVisible()
  })

  it("Cancelar vuelve al detalle sin eliminar", async () => {
    mockFetch()
    renderPagina()
    const user = userEvent.setup()

    await confirmar()
    await user.click(screen.getByRole("button", { name: "Cancelar" }))

    expect(screen.getByText("Detalle")).toBeVisible()
    expect(vi.mocked(fetch).mock.calls.every(([, init]) => init?.method !== "POST")).toBe(true)
  })
})
