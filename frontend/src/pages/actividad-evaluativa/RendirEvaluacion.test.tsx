import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { RendirEvaluacion } from "@/pages/actividad-evaluativa/RendirEvaluacion"

const ACTIVIDAD_ID = "act-1"
const EVALUACION_ID = "eval-1"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function preguntaOpcionMultiple(preguntaId: string, orden: number) {
  return {
    pregunta_id: preguntaId,
    orden,
    enunciado: `Enunciado ${orden}`,
    opciones: ["Opción A", "Opción B", "Opción C"],
  }
}

function evaluacionBody(overrides?: Partial<Record<string, unknown>>) {
  return {
    id: EVALUACION_ID,
    actividad_id: ACTIVIDAD_ID,
    estudiante_id: "est-1",
    preguntas_asignadas: [preguntaOpcionMultiple("p1", 0), preguntaOpcionMultiple("p2", 1)],
    preguntas_respondidas: [],
    respuestas_confirmadas: [],
    estado: "EnCurso",
    iniciada_en: "2026-09-01T00:00:00+00:00",
    ...overrides,
  }
}

function renderRendirEvaluacion() {
  return render(
    <MemoryRouter initialEntries={[`/mis-actividades/actividades/${ACTIVIDAD_ID}/rendir`]}>
      <Routes>
        <Route
          path="/mis-actividades/actividades/:actividadId/rendir"
          element={<RendirEvaluacion />}
        />
        <Route
          path="/mis-actividades/actividades/:actividadId/suspendida"
          element={<p>Suspendida</p>}
        />
        <Route path="/mis-actividades/:actividadId/fuera-de-periodo" element={<p>Fuera de período</p>} />
        <Route path="/mis-actividades/:actividadId/no-es-tu-comision" element={<p>No es de tu comisión</p>} />
        <Route
          path="/mis-actividades/evaluaciones/:evaluacionId/revision"
          element={<p>Revisión</p>}
        />
      </Routes>
    </MemoryRouter>,
  )
}

describe("RendirEvaluacion", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("muestra la pregunta actual con sus opciones, sin marcar cuál es correcta", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(200, evaluacionBody()))
    renderRendirEvaluacion()

    expect(await screen.findByText("Enunciado 0")).toBeInTheDocument()
    expect(screen.getByText("Opción A")).toBeInTheDocument()
    expect(screen.getByText("Pregunta 1 de 2")).toBeInTheDocument()
  })

  it("cada pregunta muestra sus propias opciones, también tras reconectar a mitad del cuestionario", async () => {
    const distintas = [
      {
        pregunta_id: "p1",
        orden: 0,
        enunciado: "¿Qué es un riesgo?",
        opciones: ["Evento incierto", "Una tarea", "Un entregable", "Un hito"],
      },
      {
        pregunta_id: "p2",
        orden: 1,
        enunciado: "¿Para qué sirve la matriz RACI?",
        opciones: ["Asignar responsabilidades", "Estimar costos", "Medir calidad", "Cerrar el proyecto"],
      },
    ]
    // Reconexión: la primera pregunta ya está respondida, se retoma en la segunda.
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(
        200,
        evaluacionBody({
          preguntas_asignadas: distintas,
          preguntas_respondidas: ["p1"],
          respuestas_confirmadas: [{ pregunta_id: "p1", contenido: { opcion_indice: 0 } }],
        }),
      ),
    )
    renderRendirEvaluacion()

    expect(await screen.findByText("¿Para qué sirve la matriz RACI?")).toBeInTheDocument()
    expect(screen.getByText("Asignar responsabilidades")).toBeInTheDocument()
    expect(screen.getByText("Cerrar el proyecto")).toBeInTheDocument()
    expect(screen.queryByText("Evento incierto")).not.toBeInTheDocument()

    // Al volver a la primera pregunta, cambian el enunciado Y las opciones.
    await userEvent.click(screen.getByRole("button", { name: "1" }))
    expect(await screen.findByText("¿Qué es un riesgo?")).toBeInTheDocument()
    expect(screen.getByText("Evento incierto")).toBeInTheDocument()
    expect(screen.queryByText("Asignar responsabilidades")).not.toBeInTheDocument()
  })

  it("confirmar una respuesta la persiste y avanza a la siguiente pregunta", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(200, evaluacionBody()))
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 0")

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "resp-1",
        pregunta_id: "p1",
        numero_intento: 1,
        confirmada_en: "2026-09-01T00:05:00+00:00",
      }),
    )

    const user = userEvent.setup()
    await user.click(screen.getByText("Opción A"))
    await user.click(screen.getByRole("button", { name: "Confirmar y siguiente" }))

    expect(await screen.findByText("Enunciado 1")).toBeInTheDocument()

    const ultimaLlamada = vi.mocked(fetch).mock.calls.at(-1)
    expect(ultimaLlamada?.[0]).toContain(`/evaluaciones/${EVALUACION_ID}/respuestas`)
    const body = JSON.parse((ultimaLlamada?.[1] as RequestInit).body as string)
    expect(body).toEqual({ pregunta_id: "p1", contenido: { opcion_indice: 0 } })
  })

  it("reconexión: retoma con las respuestas previas marcadas y en la primera pendiente", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, evaluacionBody({ preguntas_respondidas: ["p1"] })),
    )
    renderRendirEvaluacion()

    expect(await screen.findByText("Enunciado 1")).toBeInTheDocument()
    expect(screen.getByText("Pregunta 2 de 2")).toBeInTheDocument()
    expect(screen.getByText("1 respondidas")).toBeInTheDocument()
  })

  it("pausar y salir suspende la evaluación y navega a la pantalla de suspendida", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(200, evaluacionBody()))
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 0")

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, evaluacionBody({ estado: "Suspendida" })),
    )

    const user = userEvent.setup()
    await user.click(screen.getByRole("button", { name: "Pausar y salir" }))

    expect(await screen.findByText("Suspendida")).toBeInTheDocument()
    const ultimaLlamada = vi.mocked(fetch).mock.calls.at(-1)
    expect(ultimaLlamada?.[0]).toContain(`/evaluaciones/${EVALUACION_ID}/suspender`)
  })

  it("si la evaluación ya está suspendida al entrar, redirige sin mostrar la pregunta", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, evaluacionBody({ estado: "Suspendida" })),
    )
    renderRendirEvaluacion()

    expect(await screen.findByText("Suspendida")).toBeInTheDocument()
    expect(screen.queryByText("Enunciado 0")).not.toBeInTheDocument()
  })

  it("fuera de período redirige a la pantalla correspondiente", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(422, { detail: "La actividad no está en su período vigente." }),
    )
    renderRendirEvaluacion()

    expect(await screen.findByText("Fuera de período")).toBeInTheDocument()
  })

  it("una actividad de otra comisión (403) lleva a la pantalla «no es de tu comisión» (US-RT-02)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, { detail: "Esta actividad no es de tu comisión." }),
    )
    renderRendirEvaluacion()

    expect(await screen.findByText("No es de tu comisión")).toBeInTheDocument()
  })

  it("en la última pregunta el botón dice 'Confirmar respuesta' y no finaliza solo", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, evaluacionBody({ preguntas_respondidas: ["p1"] })),
    )
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 1")

    expect(screen.getByRole("button", { name: "Confirmar respuesta" })).toBeInTheDocument()

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "resp-2",
        pregunta_id: "p2",
        numero_intento: 1,
        confirmada_en: "2026-09-01T00:05:00+00:00",
      }),
    )

    const user = userEvent.setup()
    await user.click(screen.getByText("Opción A"))
    await user.click(screen.getByRole("button", { name: "Confirmar respuesta" }))

    expect(
      vi.mocked(fetch).mock.calls.some((llamada) => String(llamada[0]).includes("/finalizar")),
    ).toBe(false)
  })

  it("el Estudiante decide cuándo finalizar — habilitado recién con todo respondido, desde cualquier pregunta", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(200, evaluacionBody()))
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 0")

    expect(screen.getByRole("button", { name: "Finalizar evaluación" })).toBeDisabled()
    expect(screen.getByText(/Respondé las 2 preguntas que faltan/)).toBeInTheDocument()

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "resp-1",
        pregunta_id: "p1",
        numero_intento: 1,
        confirmada_en: "2026-09-01T00:05:00+00:00",
      }),
    )
    const user = userEvent.setup()
    await user.click(screen.getByText("Opción A"))
    await user.click(screen.getByRole("button", { name: "Confirmar y siguiente" }))
    await screen.findByText("Enunciado 1")

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "resp-2",
        pregunta_id: "p2",
        numero_intento: 1,
        confirmada_en: "2026-09-01T00:05:00+00:00",
      }),
    )
    await user.click(screen.getByText("Opción A"))
    await user.click(screen.getByRole("button", { name: "Confirmar respuesta" }))

    // El botón existe siempre (deshabilitado): esperar a que se habilite, no solo a que exista.
    const finalizar = await screen.findByRole("button", { name: "Finalizar evaluación" })
    await waitFor(() => expect(finalizar).toBeEnabled())

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, evaluacionBody({ estado: "Finalizada" })),
    )
    await user.click(screen.getByRole("button", { name: "Finalizar evaluación" }))

    expect(await screen.findByText("Revisión")).toBeInTheDocument()
    const llamadaFinalizar = vi.mocked(fetch).mock.calls.at(-1)
    expect(llamadaFinalizar?.[0]).toContain(`/evaluaciones/${EVALUACION_ID}/finalizar`)
  })

  it("al volver a una pregunta ya respondida, muestra la selección confirmada y permite cambiarla", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(
        200,
        evaluacionBody({
          preguntas_respondidas: ["p1"],
          respuestas_confirmadas: [{ pregunta_id: "p1", contenido: { opcion_indice: 1 } }],
        }),
      ),
    )
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 1")

    const user = userEvent.setup()
    await user.click(screen.getByRole("button", { name: "Anterior" }))

    expect(await screen.findByText("Enunciado 0")).toBeInTheDocument()
    const opcionB = screen.getByRole("radio", { name: "Opción B" })
    expect(opcionB).toBeChecked()
    expect(opcionB).toBeEnabled()
    expect(screen.getByRole("radio", { name: "Opción A" })).toBeEnabled()
  })

  it("sin cambiar la selección de una pregunta ya respondida, el botón avanza sin volver a registrar", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(
        200,
        evaluacionBody({
          preguntas_respondidas: ["p1"],
          respuestas_confirmadas: [{ pregunta_id: "p1", contenido: { opcion_indice: 1 } }],
        }),
      ),
    )
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 1")

    const user = userEvent.setup()
    await user.click(screen.getByRole("button", { name: "Anterior" }))
    await screen.findByText("Enunciado 0")

    const llamadasAntes = vi.mocked(fetch).mock.calls.length
    await user.click(screen.getByRole("button", { name: "Confirmar y siguiente" }))

    expect(await screen.findByText("Enunciado 1")).toBeInTheDocument()
    expect(vi.mocked(fetch).mock.calls.length).toBe(llamadasAntes)
  })

  it("cambiar la selección de una pregunta ya respondida vuelve a registrar la respuesta", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(
        200,
        evaluacionBody({
          preguntas_respondidas: ["p1"],
          respuestas_confirmadas: [{ pregunta_id: "p1", contenido: { opcion_indice: 1 } }],
        }),
      ),
    )
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 1")

    const user = userEvent.setup()
    await user.click(screen.getByRole("button", { name: "Anterior" }))
    await screen.findByText("Enunciado 0")

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, {
        id: "resp-2",
        pregunta_id: "p1",
        numero_intento: 2,
        confirmada_en: "2026-09-01T00:10:00+00:00",
      }),
    )

    await user.click(screen.getByText("Opción A"))
    await user.click(screen.getByRole("button", { name: "Confirmar y siguiente" }))

    expect(await screen.findByText("Enunciado 1")).toBeInTheDocument()
    const ultimaLlamada = vi.mocked(fetch).mock.calls.at(-1)
    expect(ultimaLlamada?.[0]).toContain(`/evaluaciones/${EVALUACION_ID}/respuestas`)
    const body = JSON.parse((ultimaLlamada?.[1] as RequestInit).body as string)
    expect(body).toEqual({ pregunta_id: "p1", contenido: { opcion_indice: 0 } })
  })

  it("con todo ya respondido, 'Finalizar evaluación' está habilitado desde la primera pregunta", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(
        200,
        evaluacionBody({
          preguntas_respondidas: ["p1", "p2"],
          respuestas_confirmadas: [
            { pregunta_id: "p1", contenido: { opcion_indice: 0 } },
            { pregunta_id: "p2", contenido: { opcion_indice: 1 } },
          ],
        }),
      ),
    )
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 1")

    expect(screen.getByRole("button", { name: "Confirmar respuesta" })).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Finalizar evaluación" })).toBeEnabled()

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, evaluacionBody({ estado: "Finalizada" })),
    )

    const user = userEvent.setup()
    await user.click(screen.getByRole("button", { name: "Finalizar evaluación" }))

    expect(await screen.findByText("Revisión")).toBeInTheDocument()
    const ultimaLlamada = vi.mocked(fetch).mock.calls.at(-1)
    expect(ultimaLlamada?.[0]).toContain(`/evaluaciones/${EVALUACION_ID}/finalizar`)
    expect(
      vi.mocked(fetch).mock.calls.some((llamada) =>
        String(llamada[0]).includes("/respuestas"),
      ),
    ).toBe(false)
  })

  it("al agotar los intentos de una pregunta, muestra el error y deshabilita los inputs", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(
        200,
        evaluacionBody({
          preguntas_respondidas: ["p1"],
          respuestas_confirmadas: [{ pregunta_id: "p1", contenido: { opcion_indice: 1 } }],
        }),
      ),
    )
    renderRendirEvaluacion()
    await screen.findByText("Enunciado 1")

    const user = userEvent.setup()
    await user.click(screen.getByRole("button", { name: "Anterior" }))
    await screen.findByText("Enunciado 0")

    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(422, { detail: "Se agotaron los 3 intentos permitidos para la pregunta." }),
    )

    await user.click(screen.getByText("Opción A"))
    await user.click(screen.getByRole("button", { name: "Confirmar y siguiente" }))

    expect(
      await screen.findByText("Se agotaron los 3 intentos permitidos para la pregunta."),
    ).toBeInTheDocument()
    expect(screen.getByRole("radio", { name: "Opción A" })).toBeDisabled()
    expect(screen.getByRole("radio", { name: "Opción B" })).toBeDisabled()
  })

  it("una pregunta de Verdadero/Falso muestra las dos opciones fijas", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(
        200,
        evaluacionBody({
          preguntas_asignadas: [
            {
              pregunta_id: "p1",
              orden: 0,
              enunciado: "Python es interpretado.",
              opciones: null,
            },
          ],
        }),
      ),
    )
    renderRendirEvaluacion()

    expect(await screen.findByText("Verdadero")).toBeInTheDocument()
    expect(screen.getByText("Falso")).toBeInTheDocument()
  })
})
