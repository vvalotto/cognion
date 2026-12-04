import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter, Route, Routes } from "react-router"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { Login } from "@/pages/identidad/Login"
import { clearSession, getSession, setSession } from "@/lib/session"
import { registrarManejadorDeSesionPerdida } from "@/lib/sesion-perdida"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

function renderLogin() {
  return render(
    <MemoryRouter initialEntries={["/login"]}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/docentes/nuevo" element={<p>Alta de Docente</p>} />
        <Route path="/" element={<p>Inicio</p>} />
      </Routes>
    </MemoryRouter>
  )
}

async function completarFormulario(email: string, password: string) {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText("Email"), email)
  await user.type(screen.getByLabelText("Contraseña"), password)
  await user.click(screen.getByRole("button", { name: "Ingresar" }))
}

describe("Login", () => {
  beforeEach(() => {
    clearSession()
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("login exitoso guarda el JWT y redirige a / para administrador (US-ADJ-30)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, {
        access_token: "token-admin",
        rol: "administrador",
        expira_en: "2026-01-01T00:00:00Z",
      })
    )

    renderLogin()
    await completarFormulario("admin@fiuner.edu.ar", "Docente#2026")

    expect(await screen.findByText("Inicio")).toBeInTheDocument()
    expect(getSession()).toEqual({ token: "token-admin", rol: "administrador" })
  })

  it("login exitoso redirige a / para docente/estudiante", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, {
        access_token: "token-docente",
        rol: "docente",
        expira_en: "2026-01-01T00:00:00Z",
      })
    )

    renderLogin()
    await completarFormulario("docente@fiuner.edu.ar", "Docente#2026")

    expect(await screen.findByText("Inicio")).toBeInTheDocument()
  })

  it("credenciales inválidas muestra el error genérico y limpia la contraseña", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(401, { detail: "Email o contraseña incorrectos." })
    )

    renderLogin()
    await completarFormulario("estudiante@fiuner.edu.ar", "contraseña-incorrecta")

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Email o contraseña incorrectos"
    )
    expect(screen.getByLabelText("Contraseña")).toHaveValue("")
    expect(screen.getByLabelText("Email")).toHaveValue("estudiante@fiuner.edu.ar")
    expect(getSession()).toBeNull()
  })

  it("un 401 con intentos_restantes = 1 muestra el aviso y el link para recuperar la contraseña (US-ADJ-69)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(401, {
        detail: { mensaje: "Email o contraseña inválidos.", intentos_restantes: 1 },
      })
    )

    renderLogin()
    await completarFormulario("estudiante@fiuner.edu.ar", "contraseña-incorrecta")

    const alerta = await screen.findByRole("alert")
    expect(alerta).toHaveTextContent("Te queda 1 intento antes del bloqueo de la cuenta.")
    expect(screen.getByRole("link", { name: "recuperala por email" })).toHaveAttribute(
      "href",
      "/recuperar-password"
    )
  })

  it("el aviso desaparece al reintentar si el siguiente fallo ya no lo trae", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(
        jsonResponse(401, { detail: { mensaje: "x", intentos_restantes: 1 } })
      )
      .mockResolvedValueOnce(jsonResponse(401, { detail: "Email o contraseña inválidos." }))

    renderLogin()
    await completarFormulario("estudiante@fiuner.edu.ar", "mal")
    expect(await screen.findByRole("alert")).toHaveTextContent("Te queda 1 intento")

    const user = userEvent.setup()
    await user.type(screen.getByLabelText("Contraseña"), "mal-otra-vez")
    await user.click(screen.getByRole("button", { name: "Ingresar" }))

    expect(await screen.findByRole("alert")).not.toHaveTextContent("Te queda 1 intento")
  })

  it("email inexistente muestra la misma pantalla de error que credenciales inválidas", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(401, { detail: "Email o contraseña incorrectos." })
    )

    renderLogin()
    await completarFormulario("no-existe@fiuner.edu.ar", "cualquiera")

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Email o contraseña incorrectos"
    )
  })

  it("cuenta bloqueada muestra la alerta específica y deshabilita el formulario", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, { detail: "La cuenta está bloqueada. Contactá a un administrador." })
    )

    renderLogin()
    await completarFormulario("bloqueado@fiuner.edu.ar", "cualquiera")

    expect(await screen.findByRole("alert")).toHaveTextContent("Cuenta bloqueada")
    expect(screen.getByRole("link", { name: "recuperar tu contraseña por email" })).toHaveAttribute(
      "href",
      "/recuperar-password"
    )
    expect(screen.getByLabelText("Email")).toBeDisabled()
    expect(screen.getByLabelText("Contraseña")).toBeDisabled()
    expect(screen.getByRole("button", { name: "Ingresar" })).toBeDisabled()
    expect(getSession()).toBeNull()
  })

  it("cuenta bloqueada no muestra el mensaje genérico de credenciales inválidas", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, { detail: "La cuenta está bloqueada. Contactá a un administrador." })
    )

    renderLogin()
    await completarFormulario("bloqueado@fiuner.edu.ar", "cualquiera")

    expect(await screen.findByRole("alert")).not.toHaveTextContent(
      "Email o contraseña incorrectos"
    )
  })

  it("cuenta deshabilitada muestra su propia alerta y deshabilita el formulario (US-ADJ-59)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, {
        detail: {
          codigo: "cuenta_deshabilitada",
          mensaje: "La cuenta está deshabilitada. Contactá a un administrador.",
        },
      })
    )

    renderLogin()
    await completarFormulario("baja@fiuner.edu.ar", "cualquiera")

    const alerta = await screen.findByRole("alert")
    expect(alerta).toHaveTextContent("Cuenta deshabilitada")
    expect(alerta).not.toHaveTextContent("Cuenta bloqueada")
    expect(screen.getByLabelText("Email")).toBeDisabled()
    expect(screen.getByLabelText("Contraseña")).toBeDisabled()
    expect(screen.getByRole("button", { name: "Ingresar" })).toBeDisabled()
    expect(getSession()).toBeNull()
  })

  it("cuenta deshabilitada no muestra el link 'Registrate' (US-ADJ-59)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, {
        detail: { codigo: "cuenta_deshabilitada", mensaje: "La cuenta está deshabilitada." },
      })
    )

    renderLogin()
    await completarFormulario("baja@fiuner.edu.ar", "cualquiera")
    await screen.findByRole("alert")

    expect(screen.queryByRole("link", { name: "Registrate" })).toBeNull()
  })

  it("un 403 con detail estructurado de otro código se trata como cuenta bloqueada (US-ADJ-59)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, { detail: { codigo: "otro_motivo", mensaje: "Acceso restringido." } })
    )

    renderLogin()
    await completarFormulario("x@fiuner.edu.ar", "cualquiera")

    const alerta = await screen.findByRole("alert")
    expect(alerta).toHaveTextContent("Cuenta bloqueada")
    expect(alerta).not.toHaveTextContent("Cuenta deshabilitada")
  })

  it("bloqueo temporal muestra su alerta con los minutos y deja el formulario habilitado (US-ADJ-60)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, {
        detail: {
          codigo: "cuenta_bloqueada_temporal",
          mensaje: "La cuenta está bloqueada temporalmente.",
          reintentar_en_segundos: 840,
        },
      })
    )

    renderLogin()
    await completarFormulario("admin@fiuner.edu.ar", "cualquiera")

    const alerta = await screen.findByRole("alert")
    expect(alerta).toHaveTextContent("Cuenta bloqueada temporalmente")
    expect(alerta).toHaveTextContent("unos 14 minutos")
    expect(screen.getByLabelText("Email")).toBeEnabled()
    expect(screen.getByLabelText("Contraseña")).toBeEnabled()
    expect(screen.getByRole("button", { name: "Ingresar" })).toBeEnabled()
    expect(getSession()).toBeNull()
  })

  it("bloqueo temporal sin segundos usa un minuto como mínimo (US-ADJ-60)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, { detail: { codigo: "cuenta_bloqueada_temporal", mensaje: "x" } })
    )

    renderLogin()
    await completarFormulario("admin@fiuner.edu.ar", "cualquiera")

    expect(await screen.findByRole("alert")).toHaveTextContent("unos 1 minuto.")
  })

  it("mostrar/ocultar contraseña (US-ADJ-35) no pierde el valor tipeado ni rompe el submit", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(200, {
        access_token: "token-docente",
        rol: "docente",
        expira_en: "2026-01-01T00:00:00Z",
      })
    )

    const user = userEvent.setup()
    renderLogin()

    const password = screen.getByLabelText("Contraseña")
    await user.type(password, "Docente#2026")
    expect(password).toHaveAttribute("type", "password")

    await user.click(screen.getByRole("button", { name: "Mostrar contraseña" }))
    expect(password).toHaveAttribute("type", "text")
    expect(password).toHaveValue("Docente#2026")

    await user.type(screen.getByLabelText("Email"), "docente@fiuner.edu.ar")
    await user.click(screen.getByRole("button", { name: "Ingresar" }))

    expect(await screen.findByText("Inicio")).toBeInTheDocument()
  })

  it("el link '¿Olvidaste tu contraseña?' navega a /recuperar-password (US-ADJ-40)", async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter initialEntries={["/login"]}>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/recuperar-password" element={<p>Recuperar contraseña</p>} />
        </Routes>
      </MemoryRouter>
    )

    await user.click(screen.getByRole("link", { name: "¿Olvidaste tu contraseña?" }))

    expect(await screen.findByText("Recuperar contraseña")).toBeInTheDocument()
  })

  it("el link 'Registrate' navega a /autoregistro (US-ADJ-43)", async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter initialEntries={["/login"]}>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/autoregistro" element={<p>Autoregistro</p>} />
        </Routes>
      </MemoryRouter>
    )

    await user.click(screen.getByRole("link", { name: "Registrate" }))

    expect(await screen.findByText("Autoregistro")).toBeInTheDocument()
  })

  it("cuenta bloqueada no muestra el link 'Registrate'", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(403, { detail: "La cuenta está bloqueada. Contactá a un administrador." })
    )

    renderLogin()
    await completarFormulario("bloqueado@fiuner.edu.ar", "cualquiera")

    expect(await screen.findByRole("alert")).toBeInTheDocument()
    expect(screen.queryByRole("link", { name: "Registrate" })).not.toBeInTheDocument()
  })
})

describe("Login con sesión vencida (FE-03)", () => {
  const tokenDe = (sub: string) => `x.${btoa(JSON.stringify({ sub }))}.x`

  function renderVencida() {
    return render(
      <MemoryRouter
        initialEntries={[{ pathname: "/login", state: { sesionVencida: { usuarioId: "u1", origen: "/materias" } } }]}
      >
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/materias" element={<p>Materias</p>} />
          <Route path="/" element={<p>Inicio</p>} />
        </Routes>
      </MemoryRouter>
    )
  }

  const respuestaDe = (sub: string) =>
    jsonResponse(200, { access_token: tokenDe(sub), rol: "docente", expira_en: "2026-01-01T00:00:00Z" })

  beforeEach(() => {
    clearSession()
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    cleanup()
  })

  it("muestra el aviso, y no lo muestra al entrar a /login sin una sesión vencida", () => {
    renderVencida()
    expect(screen.getByRole("status").textContent).toContain("Tu sesión venció")

    cleanup()
    renderLogin()
    expect(screen.queryByText("Tu sesión venció")).toBeNull()
  })

  it("con la misma cuenta vuelve a la pantalla de origen", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(respuestaDe("u1"))
    renderVencida()

    await completarFormulario("docente@fiuner.edu.ar", "x")

    expect(await screen.findByText("Materias")).toBeTruthy()
  })

  it("con otra cuenta va a Inicio", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(respuestaDe("u2"))
    renderVencida()

    await completarFormulario("otro@fiuner.edu.ar", "x")

    expect(await screen.findByText("Inicio")).toBeTruthy()
  })

  it("si el reingreso falla muestra solo el error y después conserva la pantalla de origen", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(401, { detail: "Credenciales inválidas." }))
    vi.mocked(fetch).mockResolvedValueOnce(respuestaDe("u1"))
    renderVencida()

    await completarFormulario("docente@fiuner.edu.ar", "mal")
    expect(await screen.findByRole("alert")).toBeTruthy()
    expect(screen.queryByText("Tu sesión venció")).toBeNull()

    const user = userEvent.setup()
    await user.type(screen.getByLabelText("Contraseña"), "x")
    await user.click(screen.getByRole("button", { name: "Ingresar" }))

    expect(await screen.findByText("Materias")).toBeTruthy()
  })

  it("una clave mal escrita con una sesión vieja guardada no se toma como sesión vencida", async () => {
    const manejador = vi.fn()
    registrarManejadorDeSesionPerdida(manejador)
    setSession({ token: tokenDe("u1"), rol: "docente" })
    vi.mocked(fetch).mockResolvedValueOnce(jsonResponse(401, { detail: "Credenciales inválidas." }))
    renderLogin()

    await completarFormulario("docente@fiuner.edu.ar", "mal")

    expect(await screen.findByRole("alert")).toBeTruthy()
    expect(manejador).not.toHaveBeenCalled()
    registrarManejadorDeSesionPerdida(() => {})
  })
})
