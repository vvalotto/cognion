import { beforeEach, describe, expect, it, vi } from "vitest"

import { getSession, setSession } from "@/lib/session"
import { avisarSesionRechazada, manejadorDeSesionPerdida, registrarManejadorDeSesionPerdida } from "@/lib/sesion-perdida"

function tokenDe(sub: string): string {
  return `x.${btoa(JSON.stringify({ sub }))}.x`
}

const navigate = vi.fn()

function enLaRuta(pathname: string, search = "") {
  registrarManejadorDeSesionPerdida(
    manejadorDeSesionPerdida({ state: { location: { pathname, search, hash: "" } }, navigate }),
  )
}

describe("sesión perdida (FE-03)", () => {
  beforeEach(() => {
    localStorage.clear()
    navigate.mockClear()
    enLaRuta("/materias", "?pagina=2")
  })

  it("con la sesión rechazada limpia y lleva a /login con el usuario y la pantalla de origen", () => {
    setSession({ token: tokenDe("u1"), rol: "docente" })

    avisarSesionRechazada(tokenDe("u1"))

    expect(getSession()).toBeNull()
    expect(navigate).toHaveBeenCalledWith("/login", {
      state: { sesionVencida: { usuarioId: "u1", origen: "/materias?pagina=2" } },
    })
  })

  it("un segundo rechazo en paralelo no vuelve a navegar ni pisa el aviso", () => {
    setSession({ token: tokenDe("u1"), rol: "docente" })

    avisarSesionRechazada(tokenDe("u1"))
    avisarSesionRechazada(tokenDe("u1"))

    expect(navigate).toHaveBeenCalledTimes(1)
  })

  it("un rechazo viejo no cierra la sesión de quien volvió a ingresar", () => {
    setSession({ token: tokenDe("u2"), rol: "docente" })

    avisarSesionRechazada(tokenDe("u1"))

    expect(getSession()).not.toBeNull()
    expect(navigate).not.toHaveBeenCalled()
  })

  it("sin sesión va a /login sin aviso", () => {
    avisarSesionRechazada(null)

    expect(navigate).toHaveBeenCalledWith("/login")
  })

  it("sin sesión y ya en /login no navega: conservaría mal el aviso ante una contraseña incorrecta", () => {
    enLaRuta("/login")

    avisarSesionRechazada(null)

    expect(navigate).not.toHaveBeenCalled()
  })
})
