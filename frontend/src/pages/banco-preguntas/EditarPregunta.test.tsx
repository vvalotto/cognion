import { cleanup, render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { EditarPregunta } from "@/pages/banco-preguntas/EditarPregunta"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function paginado<T>(preguntas: T[]): { preguntas: T[]; total: number } {
  return { preguntas, total: preguntas.length }
}

const materiaResponse = [
  { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 2 },
]

const preguntaOpcionMultiple = {
  id: "p1",
  banco_id: "b1",
  texto: "¿Qué principio de Clean Architecture prohíbe importar una capa externa?",
  opciones: [
    { texto: "DIP", es_correcta: true },
    { texto: "SRP", es_correcta: false },
  ],
  unidad_tematica: "Unidad 3",
  tema: "Arquitectura",
  dificultad: "alto",
  importancia: "alto",
  activa: true,
}

const preguntaVerdaderoFalso = {
  id: "p2",
  banco_id: "b1",
  texto: "Un Aggregate Root solo referencia a otro por identidad.",
  respuesta_correcta: true,
  unidad_tematica: "Unidad 2",
  tema: "DDD",
  dificultad: "medio",
  importancia: "alto",
  activa: true,
}

const preguntasResponse = [preguntaOpcionMultiple, preguntaVerdaderoFalso]

function renderEdicion(preguntaId: string) {
  return render(
    <MemoryRouter initialEntries={[`/materias/m1/banco/preguntas/${preguntaId}/editar`]}>
      <Routes>
        <Route
          path="/materias/:materiaId/banco/preguntas/:preguntaId/editar"
          element={<EditarPregunta />}
        />
        <Route path="/materias/:materiaId/banco" element={<p>Banco</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

describe("EditarPregunta", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("prellena el formulario de Opción Múltiple con los valores actuales", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))

    renderEdicion("p1")

    expect(await screen.findByDisplayValue(preguntaOpcionMultiple.texto)).toBeInTheDocument()
    expect(screen.getByDisplayValue("DIP")).toBeInTheDocument()
    expect(screen.getByDisplayValue("SRP")).toBeInTheDocument()
    expect(screen.getByLabelText("Marcar opción 1 como correcta")).toBeChecked()
    expect(screen.getByDisplayValue("Unidad 3")).toBeInTheDocument()
    expect(screen.queryByText(/Elegir tipo/)).not.toBeInTheDocument()
  })

  it("[Iteración 8] las sugerencias de Tema son solo las de la unidad de la pregunta y siguen a la unidad escrita", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))

    renderEdicion("p1")
    await screen.findByDisplayValue(preguntaOpcionMultiple.texto)
    const opcionesTema = () =>
      [...(document.getElementById("editar-tema-sugerencias")?.querySelectorAll("option") ?? [])].map(
        (o) => o.getAttribute("value"),
      )

    // La pregunta es de "Unidad 3": solo se sugieren los temas de esa unidad (no "DDD", de "Unidad 2").
    await waitFor(() => expect(opcionesTema()).toEqual(["Arquitectura"]))

    // Al escribir otra unidad del banco, las sugerencias pasan a ser las suyas.
    const user = userEvent.setup()
    await user.clear(screen.getByLabelText("Unidad temática"))
    await user.type(screen.getByLabelText("Unidad temática"), "Unidad 2")
    expect(opcionesTema()).toEqual(["DDD"])
  })

  it("edición exitosa de Opción Múltiple persiste los cambios y vuelve al banco", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))
      .mockResolvedValueOnce(jsonResponse(200, { ...preguntaOpcionMultiple, texto: "Texto editado" }))
    const user = userEvent.setup()

    renderEdicion("p1")
    const textoInput = await screen.findByDisplayValue(preguntaOpcionMultiple.texto)
    await user.clear(textoInput)
    await user.type(textoInput, "Texto editado")

    await user.click(screen.getByText("Guardar cambios"))

    expect(await screen.findByText("Banco")).toBeInTheDocument()
    const ultimaLlamada = vi.mocked(fetch).mock.calls.at(-1)
    expect(ultimaLlamada?.[0]).toContain("/preguntas/p1")
    expect((ultimaLlamada![1] as RequestInit).method).toBe("PUT")
    const body = JSON.parse((ultimaLlamada![1] as RequestInit).body as string)
    expect(body.texto).toBe("Texto editado")
  })

  it("rechazo de cliente por opciones inválidas bloquea el envío sin llamar al backend", async () => {
    const preguntaSinCorrecta = {
      ...preguntaOpcionMultiple,
      opciones: preguntaOpcionMultiple.opciones.map((o) => ({ ...o, es_correcta: false })),
    }
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado([preguntaSinCorrecta, preguntaVerdaderoFalso])))
    const user = userEvent.setup()

    renderEdicion("p1")
    await screen.findByDisplayValue(preguntaOpcionMultiple.texto)

    await user.click(screen.getByText("Guardar cambios"))

    expect(
      await screen.findByText("Marcá exactamente una opción como correcta."),
    ).toBeInTheDocument()
    expect(fetch).toHaveBeenCalledTimes(2)
  })

  it("prellena el formulario de Verdadero/Falso con la respuesta actual", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))

    renderEdicion("p2")

    expect(await screen.findByDisplayValue(preguntaVerdaderoFalso.texto)).toBeInTheDocument()
    expect(screen.getByText("Verdadero")).toHaveAttribute("aria-pressed", "true")
    expect(screen.getByText("Falso")).toHaveAttribute("aria-pressed", "false")
  })

  it("pregunta inexistente muestra un mensaje en vez del formulario", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))

    renderEdicion("no-existe")

    expect(
      await screen.findByText("No se encontró la pregunta a editar."),
    ).toBeInTheDocument()
  })

  it("edición exitosa de Verdadero/Falso persiste los cambios y vuelve al banco", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))
      .mockResolvedValueOnce(
        jsonResponse(200, { ...preguntaVerdaderoFalso, respuesta_correcta: false }),
      )
    const user = userEvent.setup()

    renderEdicion("p2")
    await screen.findByDisplayValue(preguntaVerdaderoFalso.texto)

    await user.click(screen.getByText("Falso"))
    await user.selectOptions(screen.getByLabelText("Dificultad"), "bajo")
    await user.selectOptions(screen.getByLabelText("Importancia"), "bajo")

    await user.click(screen.getByText("Guardar cambios"))

    expect(await screen.findByText("Banco")).toBeInTheDocument()
    const ultimaLlamada = vi.mocked(fetch).mock.calls.at(-1)
    const body = JSON.parse((ultimaLlamada![1] as RequestInit).body as string)
    expect(body.respuesta_correcta).toBe(false)
    expect(body.dificultad).toBe("bajo")
    expect(body.importancia).toBe("bajo")
  })

  it("editar el texto de una opción y agregar/quitar opciones en Opción Múltiple", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))
      .mockResolvedValueOnce(jsonResponse(200, preguntaOpcionMultiple))
    const user = userEvent.setup()

    renderEdicion("p1")
    await screen.findByDisplayValue(preguntaOpcionMultiple.texto)

    await user.click(screen.getByText("+ Agregar opción"))
    const opciones = screen.getAllByPlaceholderText(/Opción \d/)
    await user.type(opciones[2], "LSP")
    await user.click(screen.getByLabelText("Marcar opción 3 como correcta"))

    const dipInput = screen.getByDisplayValue("DIP")
    await user.clear(dipInput)
    await user.type(dipInput, "DIP editado")

    await user.click(screen.getByLabelText("Quitar opción 2"))
    await user.click(screen.getByText("Guardar cambios"))

    expect(await screen.findByText("Banco")).toBeInTheDocument()
    const ultimaLlamada = vi.mocked(fetch).mock.calls.at(-1)
    const body = JSON.parse((ultimaLlamada![1] as RequestInit).body as string)
    expect(body.opciones).toHaveLength(2)
    expect(body.opciones.map((o: { texto: string }) => o.texto)).toEqual([
      "DIP editado",
      "LSP",
    ])
  })

  it("sugiere las unidades y temas de las demás preguntas del banco (US-ADJ-02)", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))

    renderEdicion("p1")
    await screen.findByDisplayValue(preguntaOpcionMultiple.texto)

    await waitFor(() => {
      const valores = Array.from(
        document.getElementById("editar-unidad-sugerencias")?.querySelectorAll("option") ?? [],
      ).map((o) => o.getAttribute("value"))
      expect(valores).toEqual(["Unidad 2", "Unidad 3"])
    })
  })

  it("'Cancelar' vuelve al banco sin llamar al backend", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))
    const user = userEvent.setup()

    renderEdicion("p1")
    await screen.findByDisplayValue(preguntaOpcionMultiple.texto)

    await user.click(screen.getByText("Cancelar"))

    expect(await screen.findByText("Banco")).toBeInTheDocument()
    expect(fetch).toHaveBeenCalledTimes(2)
  })

  it("si el cambio de tema deja a una actividad sin preguntas muestra el motivo y no navega (US-RT-01)", async () => {
    const mensaje = "La pregunta está en uso: la actividad «Parcial 1» quedaría con 4 de 5 preguntas."
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))
      .mockResolvedValueOnce(jsonResponse(409, { detail: { codigo: "pregunta_en_uso", mensaje } }))
    const user = userEvent.setup()

    renderEdicion("p1")
    const textoInput = await screen.findByDisplayValue(preguntaOpcionMultiple.texto)
    await user.type(textoInput, " bis")
    await user.click(screen.getByText("Guardar cambios"))

    expect(await screen.findByText("No se pueden guardar los cambios")).toBeInTheDocument()
    expect(screen.getByText(mensaje)).toBeInTheDocument()
    expect(screen.queryByText("Banco")).not.toBeInTheDocument()
  })

  it("un 409 que no es de uso avisa que la pregunta ya fue modificada (US-RT-01)", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(jsonResponse(200, materiaResponse))
      .mockResolvedValueOnce(jsonResponse(200, paginado(preguntasResponse)))
      .mockResolvedValueOnce(jsonResponse(409, { detail: "La pregunta está inactiva." }))
    const user = userEvent.setup()

    renderEdicion("p1")
    const textoInput = await screen.findByDisplayValue(preguntaOpcionMultiple.texto)
    await user.type(textoInput, " bis")
    await user.click(screen.getByText("Guardar cambios"))

    expect(await screen.findByText("Esta pregunta ya fue modificada")).toBeInTheDocument()
    await user.click(screen.getByText("Volver al banco"))
    expect(await screen.findByText("Banco")).toBeInTheDocument()
  })
})
