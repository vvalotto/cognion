import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"

import { ApiError } from "@/lib/api-client"
import { ColaDeGuardado } from "@/lib/cola-de-guardado"

describe("ColaDeGuardado (US-14.2.1)", () => {
  const alRechazar = vi.fn()
  let cola: ColaDeGuardado
  let apagar: () => void
  let enviados: string[]
  let fallo: unknown

  beforeEach(() => {
    vi.useFakeTimers()
    alRechazar.mockReset()
    enviados = []
    fallo = null
    cola = new ColaDeGuardado(alRechazar)
    apagar = cola.encender()
  })
  afterEach(() => {
    apagar()
    vi.useRealTimers()
  })

  const enviar = (valor: string) => async () => {
    if (fallo) throw fallo
    enviados.push(valor)
  }
  const avanzar = (ms = 0) => vi.advanceTimersByTimeAsync(ms)

  it("guarda en orden y dice «guardado» solo cuando respondió todo", async () => {
    cola.encolar("a", enviar("a1"))
    cola.encolar("b", enviar("b1"))
    expect(cola.leer()).toEqual({ estado: "guardando", pendientes: ["a", "b"] })

    await avanzar()

    expect(enviados).toEqual(["a1", "b1"])
    expect(cola.leer()).toEqual({ estado: "guardado", pendientes: [] })
  })

  it("sin red conserva solo el último valor de cada clave y lo manda al reintentar", async () => {
    fallo = new TypeError("Failed to fetch")
    cola.encolar("a", enviar("a1"))
    await avanzar()
    cola.encolar("a", enviar("a2"))
    cola.encolar("b", enviar("b1"))
    expect(cola.leer()).toEqual({ estado: "sin-conexion", pendientes: ["a", "b"] })

    fallo = null
    await avanzar(3000)

    expect(enviados).toEqual(["a2", "b1"])
    expect(cola.leer().estado).toBe("guardado")
    expect(alRechazar).not.toHaveBeenCalled()
  })

  it("un valor nuevo que llega mientras se guarda el anterior también se manda", async () => {
    let responder = () => {}
    cola.encolar("a", () => new Promise<void>((listo) => (responder = listo)))
    cola.encolar("a", enviar("a2"))
    responder()
    await avanzar()

    expect(enviados).toEqual(["a2"])
    expect(cola.leer()).toEqual({ estado: "guardado", pendientes: [] })
  })

  it("reintenta apenas vuelve la conexión, sin esperar", async () => {
    fallo = new TypeError("Failed to fetch")
    cola.encolar("a", enviar("a1"))
    await avanzar()
    fallo = null

    window.dispatchEvent(new Event("online"))
    await avanzar()

    expect(enviados).toEqual(["a1"])
  })

  it("un error del servidor se reintenta; un rechazo vacía la cola y avisa", async () => {
    fallo = new ApiError(503, "no disponible")
    cola.encolar("a", enviar("a1"))
    await avanzar()
    expect(cola.leer().estado).toBe("sin-conexion")

    fallo = new ApiError(409, "La rúbrica cambió.")
    await avanzar(3000)

    expect(alRechazar).toHaveBeenCalledWith(fallo)
    expect(cola.leer()).toEqual({ estado: "quieto", pendientes: [] })
  })

  it("corta un pedido que no responde y lo trata como un corte de red", async () => {
    cola.encolar(
      "a",
      (signal) =>
        new Promise((_, rechazar) =>
          signal.addEventListener("abort", () => rechazar(new DOMException("", "AbortError"))),
        ),
    )
    await avanzar(10000)

    expect(cola.leer().estado).toBe("sin-conexion")
  })

  it("espera por si llega otro valor, salvo que se la apure", async () => {
    cola.encolar("a", enviar("h"), 800)
    await avanzar(700)
    cola.encolar("a", enviar("ho"), 800)
    await avanzar(700)
    expect(enviados).toEqual([])
    await avanzar(100)
    expect(enviados).toEqual(["ho"])

    cola.encolar("a", enviar("hola"), 800)
    cola.apurar()
    await avanzar()
    expect(enviados).toEqual(["ho", "hola"])
  })

  it("lo que espera no demora a lo demás", async () => {
    cola.encolar("texto", enviar("t"), 800)
    cola.encolar("a", enviar("a1"))
    await avanzar()

    expect(enviados).toEqual(["a1"])
    expect(cola.leer()).toEqual({ estado: "guardando", pendientes: ["texto"] })
  })

  it("vaciar espera a que se guarde todo", async () => {
    await expect(cola.vaciar()).resolves.toBe("guardado")
    cola.encolar("a", enviar("a1"), 800)

    await expect(cola.vaciar()).resolves.toBe("guardado")
    expect(enviados).toEqual(["a1"])
  })

  it("vaciar dice si no hay conexión o si algo se rechazó", async () => {
    fallo = new TypeError("Failed to fetch")
    cola.encolar("a", enviar("a1"))
    await expect(cola.vaciar()).resolves.toBe("sin-conexion")
    await expect(cola.vaciar()).resolves.toBe("sin-conexion")

    fallo = new ApiError(403, "No")
    await avanzar(3000)
    cola.encolar("a", enviar("a1"))
    await expect(cola.vaciar()).resolves.toBe("rechazado")
  })

  it("apagada no manda nada más", async () => {
    fallo = new TypeError("Failed to fetch")
    cola.encolar("a", enviar("a1"))
    await avanzar()
    fallo = null
    apagar()
    await avanzar(10000)

    expect(enviados).toEqual([])
  })
})
