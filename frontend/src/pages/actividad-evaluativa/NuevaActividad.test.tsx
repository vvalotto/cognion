import { cleanup, fireEvent, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { NuevaActividad } from "@/pages/actividad-evaluativa/NuevaActividad"

const MATERIA_ID = "materia-1"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function mockListarMaterias(cantidadPreguntasActivas = 68) {
  vi.mocked(fetch).mockResolvedValueOnce(
    jsonResponse(200, [
      {
        id: MATERIA_ID,
        nombre: "Ingeniería de Software",
        banco_id: "banco-1",
        cantidad_preguntas_activas: cantidadPreguntasActivas,
      },
    ]),
  )
}

const COMISION_POR_DEFECTO = {
  id: "comision-1",
  horario: "Martes 10 a 13",
  docentes_asignados: [],
  activa: true,
}

function mockListarComisiones(comisiones: unknown[] = [COMISION_POR_DEFECTO]) {
  vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(200, comisiones))
}

function pregunta(id: string, tema: string, unidadTematica = "Unidad 1") {
  return {
    id,
    texto: `Pregunta ${id}`,
    opciones: [{ texto: "a", es_correcta: true }, { texto: "b", es_correcta: false }],
    unidad_tematica: unidadTematica,
    tema,
    dificultad: "medio",
    importancia: "medio",
    activa: true,
  }
}

function mockFiltrarBanco(preguntas: unknown[] = []) {
  vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(200, { preguntas, total: preguntas.length }))
}

function renderNuevaActividad() {
  return render(
    <MemoryRouter initialEntries={[`/actividad-evaluativa/materias/${MATERIA_ID}/actividades/nueva`]}>
      <Routes>
        <Route
          path="/actividad-evaluativa/materias/:materiaId/actividades/nueva"
          element={<NuevaActividad />}
        />
        <Route
          path="/actividad-evaluativa/materias/:materiaId/actividades"
          element={<p>Actividades listado</p>}
        />
      </Routes>
    </MemoryRouter>,
  )
}

async function completarFormulario(opciones?: {
  apertura?: string
  cierre?: string
  preguntas?: string
  intentos?: string
  sinMarcarComision?: boolean
}) {
  const user = userEvent.setup()
  if (!opciones?.sinMarcarComision) {
    const casilla = screen.queryByLabelText("Martes 10 a 13") as HTMLInputElement | null
    if (casilla && !casilla.checked) await user.click(casilla)
  }
  const apertura = opciones?.apertura ?? "2026-09-20T09:00"
  const cierre = opciones?.cierre ?? "2026-09-27T23:59"

  const inputApertura = screen.getByLabelText("Apertura (fecha y hora)")
  await user.clear(inputApertura)
  await user.type(inputApertura, apertura)

  const inputCierre = screen.getByLabelText("Cierre (fecha y hora)")
  await user.clear(inputCierre)
  await user.type(inputCierre, cierre)

  if (opciones?.preguntas !== undefined) {
    const inputPreguntas = screen.getByLabelText("Cantidad de preguntas")
    await user.clear(inputPreguntas)
    await user.type(inputPreguntas, opciones.preguntas)
  }

  if (opciones?.intentos !== undefined) {
    const inputIntentos = screen.getByLabelText("Intentos permitidos por pregunta")
    await user.clear(inputIntentos)
    await user.type(inputIntentos, opciones.intentos)
  }

  await user.click(screen.getByRole("button", { name: "Crear actividad" }))
}

describe("NuevaActividad", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("envía las fechas con zona: la hora escrita es la hora local, no UTC (hallazgo #7 de la UAT)", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "act-1",
        materia_id: MATERIA_ID,
        fecha_apertura: "2026-09-20T12:00:00Z",
        fecha_cierre: "2026-09-27T23:59:00Z",
        cantidad_preguntas: 10,
        cantidad_intentos_permitidos: 1,
        cerrada_manualmente: false,
        titulo: "",
      }),
    )

    renderNuevaActividad()
    expect(await screen.findByLabelText("Apertura (fecha y hora)")).toBeInTheDocument()
    await completarFormulario({ preguntas: "10", intentos: "1" })
    expect(await screen.findByText("Actividades listado")).toBeInTheDocument()

    const llamada = vi.mocked(fetch).mock.calls.find(([, init]) => init?.method === "POST")
    const cuerpo = JSON.parse(String(llamada?.[1]?.body)) as {
      fecha_apertura: string
      fecha_cierre: string
    }
    expect(cuerpo.fecha_apertura.endsWith("Z")).toBe(true)
    expect(cuerpo.fecha_cierre.endsWith("Z")).toBe(true)
    expect(new Date(cuerpo.fecha_apertura).getTime()).toBe(new Date(2026, 8, 20, 9, 0).getTime())
    expect(new Date(cuerpo.fecha_cierre).getTime()).toBe(new Date(2026, 8, 27, 23, 59).getTime())
  })

  it("creación exitosa crea la actividad y vuelve al listado", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "act-1",
        materia_id: MATERIA_ID,
        fecha_apertura: "2026-09-20T09:00:00",
        fecha_cierre: "2026-09-27T23:59:00",
        cantidad_preguntas: 10,
        cantidad_intentos_permitidos: 1,
        cerrada_manualmente: false,
        titulo: "",
      }),
    )

    renderNuevaActividad()
    expect(await screen.findByLabelText("Apertura (fecha y hora)")).toBeInTheDocument()
    await completarFormulario({ preguntas: "10", intentos: "1" })

    expect(await screen.findByText("Actividades listado")).toBeInTheDocument()
    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining("/actividades"),
      expect.objectContaining({ method: "POST" }),
    )
  })

  it("marcar una comisión la manda en comisiones_ids al crear", async () => {
    mockListarMaterias()
    mockListarComisiones([
      { id: "comision-1", horario: "Martes 10 a 13", docentes_asignados: [], activa: true },
      { id: "comision-2", horario: "Jueves 18 a 21", docentes_asignados: [], activa: true },
    ])
    mockFiltrarBanco()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "act-1",
        materia_id: MATERIA_ID,
        fecha_apertura: "2026-09-20T09:00:00",
        fecha_cierre: "2026-09-27T23:59:00",
        cantidad_preguntas: 10,
        cantidad_intentos_permitidos: 1,
        cerrada_manualmente: false,
        titulo: "",
        comisiones_ids: ["comision-1"],
      }),
    )

    renderNuevaActividad()
    expect(await screen.findByLabelText("Martes 10 a 13")).toBeInTheDocument()
    const user = userEvent.setup()
    await user.click(screen.getByLabelText("Martes 10 a 13"))
    await completarFormulario({ preguntas: "10", intentos: "1" })

    expect(await screen.findByText("Actividades listado")).toBeInTheDocument()
    const [, opciones] = vi.mocked(fetch).mock.calls.find(([url]) =>
      String(url).includes("/actividades"),
    )!
    const body = JSON.parse(String((opciones as RequestInit).body))
    expect(body.comisiones_ids).toEqual(["comision-1"])
  })

  it("sin ninguna comisión marcada no deja crear y explica por qué (US-RT-02)", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()

    renderNuevaActividad()
    const user = userEvent.setup()
    const casilla = await screen.findByLabelText("Martes 10 a 13")
    expect(screen.getByRole("button", { name: "Crear actividad" })).toBeDisabled()

    await user.click(casilla)
    expect(screen.getByRole("button", { name: "Crear actividad" })).toBeEnabled()
    await user.click(casilla)

    expect(screen.getByRole("button", { name: "Crear actividad" })).toBeDisabled()
    expect(screen.getByText(/Marcá al menos una comisión/)).toBeInTheDocument()
    expect(
      vi.mocked(fetch).mock.calls.some(([url]) => String(url).endsWith("/actividades")),
    ).toBe(false)
  })

  it("«Marcar todas» marca todas las comisiones", async () => {
    mockListarMaterias()
    mockListarComisiones([
      COMISION_POR_DEFECTO,
      { id: "comision-2", horario: "Jueves 18 a 21", docentes_asignados: [], activa: true },
    ])
    mockFiltrarBanco()

    renderNuevaActividad()
    const user = userEvent.setup()
    await user.click(await screen.findByRole("button", { name: "Marcar todas" }))

    expect(screen.getByLabelText("Martes 10 a 13")).toBeChecked()
    expect(screen.getByLabelText("Jueves 18 a 21")).toBeChecked()
  })

  it("una materia sin comisiones no se puede crear y se explica", async () => {
    mockListarMaterias()
    mockListarComisiones([])
    mockFiltrarBanco()

    renderNuevaActividad()

    expect(await screen.findByText("Esta materia todavía no tiene comisiones")).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Crear actividad" })).toBeDisabled()
  })

  it("rechazo de cliente por período inválido no llama al backend", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()

    renderNuevaActividad()
    expect(await screen.findByLabelText("Apertura (fecha y hora)")).toBeInTheDocument()
    await completarFormulario({
      apertura: "2026-09-27T23:59",
      cierre: "2026-09-20T09:00",
      preguntas: "10",
      intentos: "1",
    })

    expect(
      await screen.findByText("La fecha de cierre debe ser posterior a la de apertura."),
    ).toBeInTheDocument()
    expect(fetch).toHaveBeenCalledTimes(3)
  })

  it("no deja tipear un signo menos en las cantidades", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()

    renderNuevaActividad()
    const inputPreguntas = await screen.findByLabelText("Cantidad de preguntas")
    const user = userEvent.setup()
    await user.clear(inputPreguntas)
    await user.type(inputPreguntas, "-5")

    expect(inputPreguntas).toHaveValue(5)
  })

  it("un valor negativo pegado se rechaza en el cliente sin llamar al backend", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()

    renderNuevaActividad()
    expect(await screen.findByLabelText("Apertura (fecha y hora)")).toBeInTheDocument()
    // Pegado (no tipeado): el bloqueo de teclas no lo frena, lo frena la validación al enviar.
    fireEvent.change(screen.getByLabelText("Cantidad de preguntas"), { target: { value: "-2" } })
    await completarFormulario({ intentos: "1" })

    expect(await screen.findByText(/cantidad de preguntas debe ser un número entero/)).toBeInTheDocument()
    expect(fetch).toHaveBeenCalledTimes(3)
  })

  it("rechazo del servidor por preguntas insuficientes muestra el error inline", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(422, { detail: "PreguntasInsuficientes: el banco no tiene suficientes." }),
    )

    renderNuevaActividad()
    expect(await screen.findByLabelText("Apertura (fecha y hora)")).toBeInTheDocument()
    await completarFormulario({ preguntas: "500", intentos: "1" })

    expect(
      await screen.findByText("PreguntasInsuficientes: el banco no tiene suficientes."),
    ).toBeInTheDocument()
  })

  it("muestra la cantidad de preguntas activas del banco como hint", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco([
      pregunta("p1", "Cohesión"),
      pregunta("p2", "Cohesión"),
      pregunta("p3", "Acoplamiento"),
    ])

    renderNuevaActividad()

    expect(await screen.findByText(/3 disponibles/)).toBeInTheDocument()
  })

  it("[Iteración 8] el Tema ofrece solo los de la unidad elegida y vuelve a 'Todos' al cambiar de unidad", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco([
      pregunta("p1", "Cohesión", "Principios de Diseño"),
      pregunta("p2", "Acoplamiento", "Principios de Diseño"),
      pregunta("p3", "Casos de uso", "Arquitectura"),
    ])
    const user = userEvent.setup()

    renderNuevaActividad()
    await screen.findByRole("option", { name: "Cohesión" })
    const tema = screen.getByLabelText("Tema") as HTMLSelectElement
    const opciones = () => [...tema.options].map((o) => o.text)

    expect(opciones()).toEqual(["Todos", "Acoplamiento", "Casos de uso", "Cohesión"])

    await user.selectOptions(screen.getByLabelText("Unidad temática"), "Arquitectura")
    expect(opciones()).toEqual(["Todos", "Casos de uso"])

    await user.selectOptions(screen.getByLabelText("Unidad temática"), "Principios de Diseño")
    await user.selectOptions(tema, "Cohesión")
    await user.selectOptions(screen.getByLabelText("Unidad temática"), "Arquitectura")
    expect(tema.value).toBe("")
  })

  it("elegir un tema restringe la cantidad disponible y lo manda en el body", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco([
      pregunta("p1", "Cohesión"),
      pregunta("p2", "Cohesión"),
      pregunta("p3", "Acoplamiento"),
    ])
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "act-1",
        materia_id: MATERIA_ID,
        fecha_apertura: "2026-09-20T09:00:00",
        fecha_cierre: "2026-09-27T23:59:00",
        cantidad_preguntas: 2,
        cantidad_intentos_permitidos: 1,
        cerrada_manualmente: false,
        titulo: "",
        comisiones_ids: [],
        tema: "Cohesión",
      }),
    )
    const user = userEvent.setup()

    renderNuevaActividad()
    await screen.findByRole("option", { name: "Cohesión" })
    await user.selectOptions(screen.getByLabelText("Tema"), "Cohesión")

    expect(await screen.findByText(/2 disponibles/)).toBeInTheDocument()

    await completarFormulario({ preguntas: "2", intentos: "1" })

    expect(await screen.findByText("Actividades listado")).toBeInTheDocument()
    const [, opciones] = vi.mocked(fetch).mock.calls.find(([url]) =>
      String(url).includes("/actividades"),
    )!
    const body = JSON.parse(String((opciones as RequestInit).body))
    expect(body.tema).toBe("Cohesión")
  })

  it("combinar unidad temática y tema restringe la cantidad a la intersección y lo manda en el body", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco([
      pregunta("p1", "Cohesión", "Principios de Diseño"),
      pregunta("p2", "Cohesión", "Principios de Diseño"),
      // Mismo tema, otra unidad — no debería contar en la intersección.
      pregunta("p3", "Cohesión", "Arquitectura de Software"),
      // Misma unidad, otro tema — tampoco.
      pregunta("p4", "Acoplamiento", "Principios de Diseño"),
    ])
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "act-1",
        materia_id: MATERIA_ID,
        fecha_apertura: "2026-09-20T09:00:00",
        fecha_cierre: "2026-09-27T23:59:00",
        cantidad_preguntas: 2,
        cantidad_intentos_permitidos: 1,
        cerrada_manualmente: false,
        titulo: "",
        comisiones_ids: [],
        unidad_tematica: "Principios de Diseño",
        tema: "Cohesión",
      }),
    )
    const user = userEvent.setup()

    renderNuevaActividad()
    await screen.findByRole("option", { name: "Principios de Diseño" })
    await user.selectOptions(screen.getByLabelText("Unidad temática"), "Principios de Diseño")
    await user.selectOptions(screen.getByLabelText("Tema"), "Cohesión")

    expect(await screen.findByText(/2 disponibles/)).toBeInTheDocument()

    await completarFormulario({ preguntas: "2", intentos: "1" })

    expect(await screen.findByText("Actividades listado")).toBeInTheDocument()
    const [, opciones] = vi.mocked(fetch).mock.calls.find(([url]) =>
      String(url).includes("/actividades"),
    )!
    const body = JSON.parse(String((opciones as RequestInit).body))
    expect(body.unidad_tematica).toBe("Principios de Diseño")
    expect(body.tema).toBe("Cohesión")
  })

  it("cancelar vuelve al listado sin llamar al backend", async () => {
    mockListarMaterias()
    mockListarComisiones()
    mockFiltrarBanco()

    renderNuevaActividad()
    expect(await screen.findByLabelText("Apertura (fecha y hora)")).toBeInTheDocument()
    const user = userEvent.setup()
    await user.click(screen.getByRole("button", { name: "Cancelar" }))

    expect(await screen.findByText("Actividades listado")).toBeInTheDocument()
    expect(fetch).toHaveBeenCalledTimes(3)
  })
})
