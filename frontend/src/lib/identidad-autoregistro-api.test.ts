import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import {
  autoregistrarDocente,
  autoregistrarEstudiante,
} from "@/lib/identidad-autoregistro-api"

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  })
}

describe("identidad-autoregistro-api", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn())
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it("autoregistrarDocente hace POST a /identidad/autoregistro/docente sin token", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, { id: "u1", nombre: "Nico", email: "nico@fiuner.edu.ar", tipo_perfil: "docente" }),
    )

    const resultado = await autoregistrarDocente("Nico", "nico@fiuner.edu.ar", "Password#123x")

    expect(resultado).toEqual({ id: "u1", nombre: "Nico", email: "nico@fiuner.edu.ar" })
    const [url, options] = vi.mocked(fetch).mock.calls[0]
    expect(String(url)).toContain("/identidad/autoregistro/docente")
    expect(options?.method).toBe("POST")
    expect(new Headers(options?.headers).has("Authorization")).toBe(false)
  })

  it("autoregistrarEstudiante hace POST solo con nombre, email y contraseña (US-13.2.1)", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      jsonResponse(201, { id: "u2", nombre: "Vale", email: "vale@fiuner.edu.ar", tipo_perfil: "estudiante" }),
    )

    await autoregistrarEstudiante("Vale", "vale@fiuner.edu.ar", "Password#123x")

    const [url, options] = vi.mocked(fetch).mock.calls[0]
    expect(String(url)).toContain("/identidad/autoregistro/estudiante")
    expect(JSON.parse(options?.body as string)).toEqual({
      nombre: "Vale",
      email: "vale@fiuner.edu.ar",
      password: "Password#123x",
    })
  })
})
