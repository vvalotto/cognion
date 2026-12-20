import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { RouterProvider } from "react-router"
import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from "vitest"

import { clearSession, setSession } from "@/lib/session"
import { router } from "@/router"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

describe("router (integración)", () => {
  // El fetch mockeado se deja stubeado durante todo el archivo (no se restaura entre tests):
  // varias pantallas (Banco, EditarPregunta, NuevaPregunta*) disparan más de un fetch en
  // paralelo tras montar, y alguno puede resolverse después de que el test que lo montó ya
  // terminó. Si `unstubAllGlobals()` corriera en cada `afterEach`, ese fetch tardío pegaría
  // contra la red real en vez del mock — restaurar el fetch real recién en `afterAll` evita
  // esa carrera sin importar el timing exacto de cada efecto.
  // Las pantallas de sesión en vivo abren el canal con un `WebSocket` real de jsdom, que falla al no haber
  // servidor y, sin haberse abierto, hace que `CanalSesionEnVivo` consulte la sesión por HTTP (#605): ese fetch
  // de más se comería una de las respuestas encoladas con `mockResolvedValueOnce`. Se reemplaza por uno inerte.
  class WebSocketInerte {
    onopen: (() => void) | null = null
    onmessage: (() => void) | null = null
    onclose: (() => void) | null = null
    close(): void {}
  }

  beforeAll(() => {
    vi.stubGlobal("fetch", vi.fn())
    vi.stubGlobal("WebSocket", WebSocketInerte)
  })

  afterAll(() => {
    vi.unstubAllGlobals()
  })

  beforeEach(() => {
    clearSession()
    vi.mocked(fetch).mockReset().mockResolvedValue(jsonResponse(200, []))
  })

  afterEach(() => {
    cleanup()
  })

  it("la ruta /login renderiza dentro del layout de auth", async () => {
    await router.navigate("/login")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Iniciar sesión")).toBeInTheDocument()
  })

  it("las rutas viejas de invitación muestran el aviso dentro del layout de auth (US-13.3.4)", async () => {
    for (const ruta of ["/registro", "/registro?token=abc", "/registro/error", "/registro/exito"]) {
      await router.navigate(ruta)
      const { unmount } = render(<RouterProvider router={router} />)

      expect(
        await screen.findByRole("heading", { name: "Los links de invitación ya no se usan" }),
      ).toBeInTheDocument()
      unmount()
    }
  })

  it("la ruta /docentes/nuevo redirige a login sin sesión", async () => {
    await router.navigate("/docentes/nuevo")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Iniciar sesión")).toBeInTheDocument()
  })

  it("la ruta /docentes/nuevo renderiza dentro del layout de app con sesión de administrador", async () => {
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/docentes/nuevo")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Crear cuenta de Docente" })).toBeInTheDocument()
  })

  it("la ruta /materias redirige a login sin sesión", async () => {
    await router.navigate("/materias")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Iniciar sesión")).toBeInTheDocument()
  })

  it("la ruta /materias muestra acceso denegado con sesión de rol distinto de docente o administrador", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate("/materias")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /materias renderiza el listado de materias con sesión de docente", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Materias" })).toBeInTheDocument()
  })

  it("la ruta /materias renderiza el listado de materias con sesión de administrador", async () => {
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/materias")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Materias" })).toBeInTheDocument()
  })

  it("la ruta /materias/nueva muestra acceso denegado con sesión de docente (unificación con Comisión)", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias/nueva")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /materias/nueva renderiza el formulario de alta con sesión de administrador", async () => {
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/materias/nueva")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Crear materia" })).toBeInTheDocument()
  })

  it("la ruta /comisiones/nueva muestra acceso denegado con sesión de rol distinto de administrador", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/comisiones/nueva")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /comisiones/nueva renderiza el formulario de alta con sesión de administrador", async () => {
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/comisiones/nueva")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Crear comisión" })).toBeInTheDocument()
  })

  it("la ruta .../preguntas/:id/editar renderiza el formulario de edición con sesión de docente", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, [
          { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 1 },
        ]),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, {
          preguntas: [
            {
              id: "p1",
              banco_id: "b1",
              texto: "¿Qué principio prohíbe importar una capa externa?",
              respuesta_correcta: true,
              unidad_tematica: "Unidad 3",
              tema: "Arquitectura",
              dificultad: "alto",
              importancia: "alto",
              activa: true,
            },
          ],
          total: 1,
        }),
      )
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias/m1/banco/preguntas/p1/editar")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Editar pregunta de Verdadero/Falso" }),
    ).toBeInTheDocument()
  })

  it("la ruta /materias/:id/banco/preguntas/nueva renderiza la selección de tipo con sesión de docente", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias/m1/banco/preguntas/nueva")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "¿Qué tipo de pregunta querés cargar?" }),
    ).toBeInTheDocument()
  })

  it("la ruta .../nueva/opcion-multiple renderiza el formulario de Opción múltiple con sesión de docente", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, [
          { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 0 },
        ]),
      )
      .mockResolvedValueOnce(jsonResponse(200, { preguntas: [], total: 0 }))
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias/m1/banco/preguntas/nueva/opcion-multiple")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Nueva pregunta — Opción múltiple" }),
    ).toBeInTheDocument()
  })

  it("la ruta .../nueva/verdadero-falso renderiza el formulario de Verdadero/Falso con sesión de docente", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, [
          { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 0 },
        ]),
      )
      .mockResolvedValueOnce(jsonResponse(200, { preguntas: [], total: 0 }))
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias/m1/banco/preguntas/nueva/verdadero-falso")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Nueva pregunta — Verdadero/Falso" }),
    ).toBeInTheDocument()
  })

  it("la ruta .../preguntas/:id/eliminar renderiza la confirmación con sesión de docente", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, [
          { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 1 },
        ]),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, {
          preguntas: [
            {
              id: "p1",
              banco_id: "b1",
              texto: "¿Qué principio prohíbe importar una capa externa?",
              respuesta_correcta: true,
              unidad_tematica: "Unidad 3",
              tema: "Arquitectura",
              dificultad: "alto",
              importancia: "alto",
              activa: true,
            },
          ],
          total: 1,
        }),
      )
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias/m1/banco/preguntas/p1/eliminar")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Eliminar pregunta" }),
    ).toBeInTheDocument()
  })

  it("la ruta /materias/:id/banco renderiza el banco de preguntas con sesión de docente", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, [
          { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 0 },
        ]),
      )
      .mockResolvedValueOnce(jsonResponse(200, { preguntas: [], total: 0 }))
      .mockResolvedValueOnce(jsonResponse(200, { preguntas: [], total: 0 }))
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/materias/m1/banco")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Ingeniería de Software" })).toBeInTheDocument()
    expect(await screen.findByText("0 preguntas activas en el banco")).toBeInTheDocument()
    // Banco.tsx dispara dos fetch en paralelo (sugerencias + tabla) tras cargar la materia —
    // hay que esperar a que ambos se resuelvan antes de que el afterEach restaure el fetch
    // real, o el que todavía esté pendiente termina pegándole a la red real.
    await vi.waitFor(() => expect(fetch).toHaveBeenCalledTimes(3))
  })

  it("la ruta /cuentas muestra acceso denegado con sesión de rol distinto de administrador", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/cuentas")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /cuentas renderiza el listado de cuentas con sesión de administrador", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, {
        cuentas: [
          { id: "u1", nombre: "Ana", email: "ana@fiuner.edu.ar", perfil: "docente", bloqueada: false },
        ],
        total: 1,
      }),
    )
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/cuentas")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Cuentas" })).toBeInTheDocument()
    expect(await screen.findByText("Ana")).toBeInTheDocument()
  })

  it("la ruta /cuentas/:usuarioId renderiza el detalle de cuenta con sesión de administrador", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, {
        id: "u1",
        nombre: "Ana",
        email: "ana@fiuner.edu.ar",
        perfil: "docente",
        bloqueada: false,
        creado_en: "2026-08-01T10:00:00Z",
        comision_id: null,
      }),
    )
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/cuentas/u1")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Ana" })).toBeInTheDocument()
  })

  it("la ruta /cuentas/:usuarioId/resetear-password renderiza el formulario de reseteo con sesión de administrador", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, {
        id: "u1",
        nombre: "Ana",
        email: "ana@fiuner.edu.ar",
        perfil: "docente",
        bloqueada: true,
        creado_en: "2026-08-01T10:00:00Z",
        comision_id: null,
      }),
    )
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/cuentas/u1/resetear-password")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Resetear contraseña" })).toBeInTheDocument()
  })

  it("la ruta /cuentas/:usuarioId/reseteada renderiza la confirmación con sesión de administrador", async () => {
    setSession({ token: "t", rol: "administrador" })
    await router.navigate("/cuentas/u1/reseteada")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Contraseña reseteada" })).toBeInTheDocument()
  })

  it("la ruta /actividad-evaluativa/materias muestra acceso denegado con sesión de rol distinto de docente", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate("/actividad-evaluativa/materias")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /actividad-evaluativa/materias renderiza el listado de materias con sesión de docente", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, [
        { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 1 },
      ]),
    )
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/actividad-evaluativa/materias")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Mis materias" })).toBeInTheDocument()
    expect(await screen.findByText("Ingeniería de Software")).toBeInTheDocument()
  })

  it("la ruta /actividad-evaluativa/materias/:id/actividades renderiza el listado de actividades con sesión de docente", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, [
          { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 1 },
        ]),
      )
      .mockResolvedValueOnce(jsonResponse(200, []))
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/actividad-evaluativa/materias/m1/actividades")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Actividades de período abierto" }),
    ).toBeInTheDocument()
    expect(
      await screen.findByText("Todavía no hay actividades creadas para esta materia."),
    ).toBeInTheDocument()
  })

  it("la ruta .../actividades muestra una tarjeta por actividad con estado y fallback de título", async () => {
    vi.mocked(fetch).mockReset()
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, [
          { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 1 },
        ]),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, [
          {
            id: "a1",
            materia_id: "m1",
            titulo: "",
            fecha_apertura: "2026-08-20T09:00:00Z",
            fecha_cierre: "2026-08-27T23:59:00Z",
            cantidad_preguntas: 10,
            cantidad_intentos_permitidos: 1,
            estado: "en_curso",
            cantidad_evaluaciones_activas: 3,
            cantidad_evaluaciones_finalizadas: 0,
            comisiones_ids: [],
          },
        ]),
      )
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/actividad-evaluativa/materias/m1/actividades")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("En curso")).toBeInTheDocument()
    expect(await screen.findByText("3 evaluaciones activas")).toBeInTheDocument()
    expect(await screen.findByText(/^Actividad del /)).toBeInTheDocument()
  })

  it("la ruta /mis-actividades muestra acceso denegado con sesión de rol distinto de estudiante", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/mis-actividades")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /mis-actividades renderiza Mis actividades con sesión de estudiante", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate("/mis-actividades")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Mis actividades" })).toBeInTheDocument()
  })

  it("los enlaces viejos de Mis actividades por materia llevan a /mis-actividades", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate("/mis-actividades/materias/m1/actividades")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Mis actividades" })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe("/mis-actividades")
  })

  it("la ruta /analytics/mi-desempeno muestra acceso denegado con sesión de rol distinto de estudiante", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/analytics/mi-desempeno")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /analytics/mi-desempeno renderiza Mi desempeño con sesión de estudiante", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate("/analytics/mi-desempeno")
    render(<RouterProvider router={router} />)

    expect(await screen.findByRole("heading", { name: "Mi desempeño" })).toBeInTheDocument()
  })

  it("la ruta /analytics/desempeno-por-comision muestra acceso denegado con sesión de estudiante", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate("/analytics/desempeno-por-comision")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta /analytics/desempeno-por-comision renderiza Desempeño por comisión con sesión de docente", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate("/analytics/desempeno-por-comision")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Desempeño por comisión" }),
    ).toBeInTheDocument()
  })

  it("la ruta de drill-down 1° de desempeño por comisión renderiza el detalle del estudiante con sesión de docente (US-ADJ-48)", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate(
      "/analytics/desempeno-por-comision/materias/m1/comisiones/c1/estudiantes/u1",
    )
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Detalle del estudiante" }),
    ).toBeInTheDocument()
  })

  it("la ruta de drill-down 2° de desempeño por comisión renderiza la revisión con sesión de docente (US-ADJ-48)", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate(
      "/analytics/desempeno-por-comision/materias/m1/comisiones/c1/estudiantes/u1/evaluaciones/ev1/revision",
    )
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Revisión completa" }),
    ).toBeInTheDocument()
  })

  it("la ruta de evolución temporal de desempeño por comisión muestra acceso denegado con sesión de estudiante (US-ADJ-49)", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate(
      "/analytics/desempeno-por-comision/materias/m1/comisiones/c1/estudiantes/u1/evolucion",
    )
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta de evolución temporal de desempeño por comisión renderiza con sesión de docente (US-ADJ-49)", async () => {
    setSession({ token: "t", rol: "docente" })
    await router.navigate(
      "/analytics/desempeno-por-comision/materias/m1/comisiones/c1/estudiantes/u1/evolucion",
    )
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Evolución temporal" }),
    ).toBeInTheDocument()
  })

  it("la ruta de completitud de actividad muestra acceso denegado con sesión de estudiante (US-ADJ-51)", async () => {
    setSession({ token: "t", rol: "estudiante" })
    await router.navigate("/actividad-evaluativa/actividades/act-1/completitud")
    render(<RouterProvider router={router} />)

    expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
  })

  it("la ruta de completitud de actividad renderiza con sesión de docente (US-ADJ-51)", async () => {
    setSession({ token: "t", rol: "docente" })
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(200, {
          id: "act-1",
          materia_id: "m1",
          titulo: "Parcial 1",
          fecha_apertura: "2026-09-20T09:00:00",
          fecha_cierre: "2026-09-27T23:59:00",
          cantidad_preguntas: 10,
          cantidad_intentos_permitidos: 1,
          estado: "en_curso",
          cerrada_manualmente: false,
          cantidad_evaluaciones_activas: 0,
          cantidad_evaluaciones_finalizadas: 0,
          comisiones_ids: [],
          unidad_tematica: null,
          tema: null,
        }),
      )
      .mockResolvedValueOnce(
        jsonResponse(200, {
          detalle: [],
          resumen: { finalizadas: 0, en_curso: 0, suspendidas: 0, sin_iniciar: 0 },
        }),
      )
    await router.navigate("/actividad-evaluativa/actividades/act-1/completitud")
    render(<RouterProvider router={router} />)

    expect(
      await screen.findByRole("heading", { name: "Completitud de la actividad" }),
    ).toBeInTheDocument()
  })

  describe("AppNav — navegación real por clic (US-ADJ-27)", () => {
    it("Docente navega de Mis materias a Banco de Preguntas por el menú", async () => {
      setSession({ token: "t", rol: "docente" })
      await router.navigate("/actividad-evaluativa/materias")
      render(<RouterProvider router={router} />)
      await screen.findByRole("heading", { name: "Mis materias" })

      const user = userEvent.setup()
      await user.click(screen.getByRole("link", { name: "Banco de Preguntas" }))

      expect(await screen.findByRole("heading", { name: "Materias" })).toBeInTheDocument()
    })

    it("Docente navega a Analytics por el menú y de ahí a Desempeño por comisión por la tarjeta", async () => {
      setSession({ token: "t", rol: "docente" })
      await router.navigate("/actividad-evaluativa/materias")
      render(<RouterProvider router={router} />)
      await screen.findByRole("heading", { name: "Mis materias" })

      const user = userEvent.setup()
      await user.click(screen.getByRole("link", { name: "Reportes" }))
      await screen.findByRole("heading", { name: "Reportes" })

      await user.click(screen.getByText("Desempeño por comisión"))

      expect(
        await screen.findByRole("heading", { name: "Desempeño por comisión" }),
      ).toBeInTheDocument()
    })

    it("el menú del Administrador no tiene Comisiones (se gestionan desde Materias)", async () => {
      setSession({ token: "t", rol: "administrador" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)

      expect(await screen.findByRole("link", { name: "Materias" })).toBeInTheDocument()
      expect(screen.queryByRole("link", { name: "Comisiones" })).not.toBeInTheDocument()
    })

    it("Estudiante no ve ítems de menú de otros roles", async () => {
      setSession({ token: "t", rol: "estudiante" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)

      expect(await screen.findByRole("link", { name: "Mis Actividades" })).toBeInTheDocument()
      expect(screen.queryByText("Comisiones")).not.toBeInTheDocument()
      expect(screen.queryByText("Banco de Preguntas")).not.toBeInTheDocument()
    })
  })

  describe("Inicio (US-ADJ-28)", () => {
    it("la ruta / renderiza la Home del Docente con sesión de docente", async () => {
      setSession({ token: "t", rol: "docente" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)

      expect(await screen.findByRole("heading", { name: "Hola, Docente" })).toBeInTheDocument()
    })

    it("la ruta / renderiza la Home del Estudiante con sesión de estudiante (US-ADJ-29)", async () => {
      setSession({ token: "t", rol: "estudiante" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)

      expect(
        await screen.findByRole("heading", { name: "Hola, Estudiante" }),
      ).toBeInTheDocument()
    })

    it("la ruta / renderiza la Home del Administrador con sesión de administrador (US-ADJ-30)", async () => {
      setSession({ token: "t", rol: "administrador" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)

      expect(
        await screen.findByRole("heading", { name: "Hola, Administrador" }),
      ).toBeInTheDocument()
    })

    it("Administrador navega de la Home a Cuentas por clic en la card", async () => {
      vi.mocked(fetch).mockReset()
      vi.mocked(fetch).mockResolvedValue(jsonResponse(200, { cuentas: [], total: 0 }))
      setSession({ token: "t", rol: "administrador" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)
      await screen.findByRole("heading", { name: "Hola, Administrador" })

      const user = userEvent.setup()
      // "Cuentas" aparece dos veces: en el ítem del AppNav y en la card de la Home.
      const [, cardCuentas] = screen.getAllByText("Cuentas")
      await user.click(cardCuentas)

      expect(await screen.findByRole("heading", { name: "Cuentas" })).toBeInTheDocument()
    })

    it("Docente navega de la Home a Actividades por clic en la card", async () => {
      setSession({ token: "t", rol: "docente" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)
      await screen.findByRole("heading", { name: "Hola, Docente" })

      const user = userEvent.setup()
      // "Actividades" aparece dos veces: en el ítem del AppNav (US-ADJ-27) y en la card de
      // la Home — la card es la segunda en el orden del DOM (AppNav se renderiza antes).
      const [, cardActividades] = screen.getAllByText("Actividades")
      await user.click(cardActividades)

      expect(await screen.findByRole("heading", { name: "Mis materias" })).toBeInTheDocument()
    })

    it("Estudiante navega de la Home a Mis Actividades por clic en la card", async () => {
      vi.mocked(fetch).mockImplementation(async (input) =>
        String(input).endsWith("/identidad/estudiante/comisiones")
          ? jsonResponse(200, { cursando: [], abiertas: [] })
          : jsonResponse(200, [{ id: "mat-1", nombre: "Ingeniería de Software" }]),
      )
      setSession({ token: "t", rol: "estudiante" })
      await router.navigate("/")
      render(<RouterProvider router={router} />)
      await screen.findByText("Ver y rendir las actividades disponibles")

      const user = userEvent.setup()
      // "Mis Actividades" aparece dos veces: en el ítem del AppNav y en la card de la Home.
      const [, cardMisActividades] = screen.getAllByText("Mis Actividades")
      await user.click(cardMisActividades)

      expect(await screen.findByRole("heading", { name: "Mis actividades" })).toBeInTheDocument()
    })
  })

  describe("Recuperación de contraseña (US-ADJ-40)", () => {
    it("Login → clic en '¿Olvidaste tu contraseña?' → pantalla de solicitud, dentro del layout de auth", async () => {
      await router.navigate("/login")
      render(<RouterProvider router={router} />)
      await screen.findByText("Iniciar sesión")

      const user = userEvent.setup()
      await user.click(screen.getByRole("link", { name: "¿Olvidaste tu contraseña?" }))

      expect(
        await screen.findByRole("heading", { name: "¿Olvidaste tu contraseña?" }),
      ).toBeInTheDocument()
    })

    it("flujo completo: solicitar → email enviado → abrir link con token → guardar → éxito → login", async () => {
      vi.mocked(fetch).mockReset()
      vi.mocked(fetch)
        .mockResolvedValueOnce(jsonResponse(202, {})) // solicitar
        .mockResolvedValueOnce(jsonResponse(200, {})) // confirmar
      const user = userEvent.setup()

      await router.navigate("/recuperar-password")
      render(<RouterProvider router={router} />)
      await user.type(screen.getByLabelText("Email"), "ana@fiuner.edu.ar")
      await user.click(screen.getByRole("button", { name: "Enviar link de recuperación" }))
      expect(await screen.findByText("Revisá tu email")).toBeInTheDocument()

      await router.navigate("/recuperar-password/tok-abc")
      await screen.findByRole("heading", { name: "Definí tu nueva contraseña" })
      await user.type(screen.getByLabelText("Contraseña nueva"), "nuevaClave123")
      await user.type(screen.getByLabelText("Confirmar contraseña nueva"), "nuevaClave123")
      await user.click(screen.getByRole("button", { name: "Guardar nueva contraseña" }))
      expect(await screen.findByText("Contraseña actualizada")).toBeInTheDocument()

      await user.click(screen.getByRole("link", { name: "Iniciar sesión" }))
      expect(await screen.findByText("Iniciar sesión")).toBeInTheDocument()
    })

    it("un token vencido/inválido/ya usado navega a la pantalla de link no válido, con salida a pedir uno nuevo", async () => {
      vi.mocked(fetch).mockReset()
      vi.mocked(fetch).mockResolvedValueOnce(
        jsonResponse(422, { detail: "El token de recuperación 'tok-viejo' ya venció." }),
      )
      const user = userEvent.setup()

      await router.navigate("/recuperar-password/tok-viejo")
      render(<RouterProvider router={router} />)
      await user.type(screen.getByLabelText("Contraseña nueva"), "nuevaClave123")
      await user.type(screen.getByLabelText("Confirmar contraseña nueva"), "nuevaClave123")
      await user.click(screen.getByRole("button", { name: "Guardar nueva contraseña" }))

      expect(await screen.findByText("Este link ya no es válido")).toBeInTheDocument()

      await user.click(screen.getByRole("link", { name: "Pedir un nuevo link" }))
      expect(
        await screen.findByRole("heading", { name: "¿Olvidaste tu contraseña?" }),
      ).toBeInTheDocument()
    })
  })

  describe("Autoregistro (US-ADJ-43)", () => {
    it("Login → clic en 'Registrate' → elegir perfil Docente → completar → éxito", async () => {
      vi.mocked(fetch).mockReset()
      vi.mocked(fetch).mockResolvedValueOnce(
        jsonResponse(201, {
          id: "u1",
          nombre: "Nico",
          email: "nico@fiuner.edu.ar",
          tipo_perfil: "docente",
        }),
      )
      const user = userEvent.setup()

      await router.navigate("/login")
      render(<RouterProvider router={router} />)
      await screen.findByText("Iniciar sesión")

      await user.click(screen.getByRole("link", { name: "Registrate" }))
      expect(await screen.findByRole("heading", { name: "Creá tu cuenta" })).toBeInTheDocument()

      await user.click(screen.getByText("Soy Docente"))
      await screen.findByRole("heading", { name: "Creá tu cuenta de Docente" })
      await user.type(screen.getByLabelText("Nombre completo"), "Nico")
      await user.type(screen.getByLabelText("Email"), "nico@fiuner.edu.ar")
      await user.type(screen.getByLabelText("Repetir email"), "nico@fiuner.edu.ar")
      await user.type(screen.getByLabelText("Contraseña"), "Password#123x")
      await user.type(screen.getByLabelText("Confirmar contraseña"), "Password#123x")
      await user.click(screen.getByRole("button", { name: "Crear cuenta" }))

      expect(await screen.findByRole("heading", { name: "Cuenta creada" })).toBeInTheDocument()

      await user.click(screen.getByRole("link", { name: "Iniciar sesión" }))
      expect(await screen.findByText("Iniciar sesión")).toBeInTheDocument()
    })

    it("elegir perfil Estudiante y volver a elegir otro perfil vuelve a /autoregistro", async () => {
      vi.mocked(fetch).mockReset().mockResolvedValue(jsonResponse(200, []))
      const user = userEvent.setup()

      await router.navigate("/autoregistro")
      render(<RouterProvider router={router} />)
      await screen.findByRole("heading", { name: "Creá tu cuenta" })

      await user.click(screen.getByText("Soy Estudiante"))
      await screen.findByRole("heading", { name: "Creá tu cuenta de Estudiante" })

      await user.click(screen.getByRole("link", { name: "‹ Elegir otro perfil" }))
      expect(await screen.findByRole("heading", { name: "Creá tu cuenta" })).toBeInTheDocument()
    })
  })

  describe("Sesión en Vivo (US-6.3.4)", () => {
    it("la ruta de nueva sesión redirige a login sin sesión", async () => {
      await router.navigate("/sesiones-en-vivo/comisiones/c1/nueva")
      render(<RouterProvider router={router} />)

      expect(await screen.findByText("Iniciar sesión")).toBeInTheDocument()
    })

    it("la ruta de nueva sesión renderiza con sesión de docente", async () => {
      setSession({ token: "t", rol: "docente" })
      vi.mocked(fetch)
        .mockResolvedValueOnce(
          jsonResponse(200, {
            id: "c1",
            materia_id: "m1",
            horario: "Lunes 18-20hs",
            administrador_id: "a1",
            docentes_asignados: ["d1"],
          }),
        )
        .mockResolvedValueOnce(
          jsonResponse(200, [
            { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 10, activa: true },
          ]),
        )
        .mockResolvedValueOnce(jsonResponse(200, { preguntas: [], total: 0 }))
      await router.navigate("/sesiones-en-vivo/comisiones/c1/nueva")
      render(<RouterProvider router={router} />)

      expect(
        await screen.findByRole("heading", { name: "Nueva sesión en vivo" }),
      ).toBeInTheDocument()
    })

    it("la sala del Docente renderiza con sesión de docente", async () => {
      setSession({ token: "t", rol: "docente" })
      vi.mocked(fetch)
        .mockResolvedValueOnce(
          jsonResponse(200, {
            estado: "EnEspera",
            comision_id: "c1",
            cantidad_preguntas: 5,
            tiempo_limite_por_pregunta_segundos: 20,
            pregunta_actual_indice: null,
            opciones_mostradas: false,
            opciones_mostradas_en: null,
            pregunta_actual_cerrada: false,
            pregunta_actual: null,
            ya_respondio: null,
            puntaje_acumulado: null,
            total_participantes: 0,
            cantidad_respuestas: 0,
            resultado_pregunta: null,
          }),
        )
        .mockResolvedValueOnce(jsonResponse(200, []))
        .mockResolvedValueOnce(
          jsonResponse(200, {
            id: "c1",
            materia_id: "m1",
            horario: "Lunes 18-20hs",
            administrador_id: "a1",
            docentes_asignados: ["d1"],
          }),
        )
        .mockResolvedValueOnce(
          jsonResponse(200, [
            { id: "m1", nombre: "Ingeniería de Software", banco_id: "b1", cantidad_preguntas_activas: 10, activa: true },
          ]),
        )
      await router.navigate("/sesiones-en-vivo/s1/sala")
      render(<RouterProvider router={router} />)

      expect(await screen.findByRole("heading", { name: "Sala de espera" })).toBeInTheDocument()
    })

    it("un Estudiante no puede abrir la sala del Docente", async () => {
      setSession({ token: "t", rol: "estudiante" })
      await router.navigate("/sesiones-en-vivo/s1/sala")
      render(<RouterProvider router={router} />)

      expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
    })

    it("un Estudiante no puede abrir la proyección del Docente", async () => {
      setSession({ token: "t", rol: "estudiante" })
      await router.navigate("/sesiones-en-vivo/s1/proyeccion")
      render(<RouterProvider router={router} />)

      expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
    })

    it("la ruta de proyección usa StageLayout, sin el menú de navegación", async () => {
      setSession({ token: "t", rol: "docente" })
      await router.navigate("/sesiones-en-vivo/s1/proyeccion")
      render(<RouterProvider router={router} />)

      await screen.findByText("Cargando…")
      expect(screen.queryByRole("navigation")).not.toBeInTheDocument()
    })

    it("la ruta de mi sesión en vivo del Estudiante requiere sesión de estudiante", async () => {
      setSession({ token: "t", rol: "docente" })
      await router.navigate("/mis-sesiones-en-vivo/s1")
      render(<RouterProvider router={router} />)

      expect(await screen.findByText("Acceso denegado")).toBeInTheDocument()
    })

    it("la ruta de mi sesión en vivo renderiza con sesión de estudiante", async () => {
      setSession({ token: "t", rol: "estudiante" })
      await router.navigate("/mis-sesiones-en-vivo/s1")
      render(<RouterProvider router={router} />)

      expect(await screen.findByText("Cargando…")).toBeInTheDocument()
    })
  })
})
