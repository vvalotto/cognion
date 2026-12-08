import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import type { VistaPrevia } from "@/lib/importacion-api"
import { ImportarPreguntas } from "@/pages/banco-preguntas/ImportarPreguntas"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

const materias = [
  { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 2 },
]

const nueva = {
  posicion: 1,
  texto: "¿Qué verifica?",
  unidad_tematica: "Calidad",
  tema: "Revisiones",
  dificultad: "medio",
  importancia: "alto",
  opciones: [
    { texto: "Revisión de código", es_correcta: true },
    { texto: "Relevamiento", es_correcta: false },
  ],
  respuesta_correcta: null,
} as const

function vista(cambios: Partial<VistaPrevia> = {}): VistaPrevia {
  return {
    total: 1,
    rechazo: null,
    errores: [],
    a_importar: [nueva],
    duplicadas: [],
    pares_nuevos: [],
    ...cambios,
  } as VistaPrevia
}

const duplicada = { posicion: 2, enunciado: "Repetida", posicion_original: null }

function responder(...respuestas: Response[]) {
  for (const respuesta of [jsonResponse(200, materias), ...respuestas]) {
    vi.mocked(fetch).mockResolvedValueOnce(respuesta)
  }
}

async function subir(contenido = '{"version":1,"preguntas":[]}') {
  const usuario = userEvent.setup()
  render(
    <MemoryRouter initialEntries={["/materias/m1/banco/importar"]}>
      <Routes>
        <Route path="/materias/:materiaId/banco/importar" element={<ImportarPreguntas />} />
        <Route path="/materias/:materiaId/banco" element={<p>Pantalla del banco</p>} />
      </Routes>
    </MemoryRouter>,
  )
  const selector = await screen.findByLabelText("Archivo JSON")
  await usuario.upload(
    selector,
    new File([contenido], "unidad3.json", { type: "application/json" }),
  )
  return usuario
}

describe("ImportarPreguntas", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("rechaza en el navegador un archivo que no es JSON, sin llamar al servidor", async () => {
    responder()

    await subir("esto no es json")

    expect(await screen.findByRole("alert")).toHaveTextContent("No es un archivo JSON válido.")
    expect(fetch).toHaveBeenCalledTimes(1) // solo la consulta de materias
  })

  it("muestra el motivo cuando el servidor rechaza el archivo", async () => {
    const rechazo = { motivo: "demasiadas", mensaje: "El archivo trae más de 200 preguntas." }
    responder(jsonResponse(200, vista({ rechazo, a_importar: [] } as Partial<VistaPrevia>)))

    await subir()

    expect(await screen.findByRole("alert")).toHaveTextContent(rechazo.mensaje)
  })

  it("con errores los lista y no deja importar", async () => {
    const errores = [
      { posicion: 1, enunciado: "¿Qué verifica?", campo: "dificultad", problema: "No es válida." },
    ]
    responder(jsonResponse(200, vista({ errores, a_importar: [] })))

    await subir()

    expect(await screen.findByText("No es válida.")).toBeInTheDocument()
    expect(screen.getByText(/1 error en 1 pregunta/)).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: /^Importar/ })).not.toBeInTheDocument()
  })

  it("sin preguntas nuevas avisa y ofrece ver las duplicadas", async () => {
    responder(jsonResponse(200, vista({ a_importar: [], duplicadas: [duplicada] })))

    await subir()

    expect(
      await screen.findByRole("heading", { name: "No hay preguntas nuevas" }),
    ).toBeInTheDocument()
    expect(screen.getByText("Ver la duplicada")).toBeInTheDocument()
  })

  it("muestra la vista previa, importa al confirmar e informa el resultado", async () => {
    const pares_nuevos = [{ unidad_tematica: "Calidad", tema: "Revisiones" }]
    responder(
      jsonResponse(200, vista({ pares_nuevos, duplicadas: [duplicada] })),
      jsonResponse(201, { agregadas: 1, omitidas: 1, total_activas: 3 }),
    )

    const usuario = await subir()

    expect(await screen.findByText("Calidad › Revisiones")).toBeInTheDocument()
    expect(screen.getByText("Ya está en el banco")).toBeInTheDocument()
    await usuario.click(screen.getByRole("button", { name: "Importar 1 pregunta" }))

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Se agregó 1 pregunta al banco de Ingeniería de Software. Se omitió 1 duplicada.",
    )
    const [ruta, opciones] = vi.mocked(fetch).mock.calls[2]
    expect(String(ruta)).toMatch(/\/preguntas\/importacion$/)
    expect(JSON.parse(String(opciones?.body))).toEqual({
      banco_id: "b1",
      archivo: { version: 1, preguntas: [] },
    })
  })

  it("ante una falla informa que no se importó nada y permite reintentar", async () => {
    responder(
      jsonResponse(500, { detail: "Error interno." }),
      jsonResponse(200, vista()),
    )

    const usuario = await subir()

    expect(await screen.findByRole("alert")).toHaveTextContent("No se importó nada.")
    await usuario.click(screen.getByRole("button", { name: "Reintentar" }))
    expect(await screen.findByRole("heading", { name: "Vista previa" })).toBeInTheDocument()
  })

  it("concuerda en plural y marca la respuesta correcta de verdadero/falso", async () => {
    const binaria = { ...nueva, posicion: 2, opciones: null, respuesta_correcta: true }
    responder(
      jsonResponse(200, vista({ a_importar: [nueva, binaria] as VistaPrevia["a_importar"] })),
      jsonResponse(201, { agregadas: 2, omitidas: 0, total_activas: 4 }),
    )

    const usuario = await subir()

    const correcta = await screen.findByText(
      (_, elemento) => elemento?.tagName === "LI" && !!elemento.textContent?.includes("Verdadero"),
    )
    expect(correcta).toHaveTextContent("(correcta)")
    await usuario.click(screen.getByRole("button", { name: "Importar 2 preguntas" }))
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Se agregaron 2 preguntas al banco de Ingeniería de Software. Se omitieron 0 duplicadas.",
    )
    await usuario.click(screen.getByRole("button", { name: "Importar otro archivo" }))
    expect(screen.getByRole("heading", { name: "Importar preguntas" })).toBeInTheDocument()
  })

  it("si se corta la conexión al importar lo dice y deja volver al banco", async () => {
    responder(jsonResponse(200, vista()))
    vi.mocked(fetch).mockRejectedValueOnce(new TypeError("sin red"))

    const usuario = await subir()
    await usuario.click(await screen.findByRole("button", { name: "Importar 1 pregunta" }))

    expect(await screen.findByRole("alert")).toHaveTextContent("No se importó nada.")
    await usuario.click(screen.getByRole("button", { name: "Cancelar" }))
    expect(screen.getByText("Pantalla del banco")).toBeInTheDocument()
  })

  it("rechaza un JSON que no es un objeto", async () => {
    responder()

    await subir("[1, 2]")

    expect(await screen.findByRole("alert")).toHaveTextContent("No es un archivo JSON válido.")
  })
})
