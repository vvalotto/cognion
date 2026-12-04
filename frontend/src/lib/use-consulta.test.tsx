import { act, renderHook, waitFor } from "@testing-library/react"
import { StrictMode, useCallback } from "react"
import { describe, expect, it, vi } from "vitest"

import { useConsulta, type Consultar } from "./use-consulta"

function pendiente<T>() {
  let resolver!: (valor: T) => void
  let rechazar!: (error: unknown) => void
  const promesa = new Promise<T>((ok, mal) => {
    resolver = ok
    rechazar = mal
  })
  return { promesa, resolver, rechazar }
}

/** Una consulta que se resuelve a mano, pedido por pedido. */
function consultaManual() {
  const pedidos: { signal: AbortSignal; ok: (v: string) => void; mal: (e: unknown) => void }[] = []
  const consultar = vi.fn((signal: AbortSignal) => {
    const { promesa, resolver, rechazar } = pendiente<string>()
    pedidos.push({ signal, ok: resolver, mal: rechazar })
    return promesa
  })
  return { consultar, pedidos }
}

describe("useConsulta", () => {
  it("carga al montar y entrega los datos", async () => {
    const { consultar, pedidos } = consultaManual()
    const { result } = renderHook(() => useConsulta(consultar))

    expect(result.current).toMatchObject({ datos: null, error: null, cargando: true })
    await act(async () => pedidos[0].ok("uno"))

    expect(result.current).toMatchObject({ datos: "uno", error: null, cargando: false })
    expect(consultar).toHaveBeenCalledTimes(1)
  })

  it("informa el fallo en vez de tragarlo", async () => {
    const { consultar, pedidos } = consultaManual()
    const { result } = renderHook(() => useConsulta(consultar))
    const fallo = new Error("sin red")

    await act(async () => pedidos[0].mal(fallo))

    expect(result.current).toMatchObject({ datos: null, error: fallo, cargando: false })
  })

  it("cancela el pedido al desmontar", () => {
    const { consultar, pedidos } = consultaManual()
    const { unmount } = renderHook(() => useConsulta(consultar))

    unmount()

    expect(pedidos[0].signal.aborted).toBe(true)
  })

  it("al cambiar la consulta no muestra datos de la anterior, ni su respuesta tardía", async () => {
    const pedidos = new Map<string, ReturnType<typeof pendiente<string>>>()
    const { result, rerender } = renderHook(
      ({ id }) => {
        const consultar = useCallback(() => {
          const pedido = pendiente<string>()
          pedidos.set(id, pedido)
          return pedido.promesa
        }, [id])
        return useConsulta(consultar)
      },
      { initialProps: { id: "a" } },
    )
    await act(async () => pedidos.get("a")!.resolver("datos de a"))
    const deA = pedidos.get("a")!

    rerender({ id: "b" })
    expect(result.current).toMatchObject({ datos: null, cargando: true })

    await act(async () => deA.resolver("tarde"))
    expect(result.current.datos).toBeNull()
  })

  it("recarga sin borrar lo que se muestra, y conserva los datos si la recarga falla", async () => {
    const { consultar, pedidos } = consultaManual()
    const { result } = renderHook(() => useConsulta(consultar))
    await act(async () => pedidos[0].ok("uno"))

    act(() => result.current.recargar())
    expect(result.current).toMatchObject({ datos: "uno", cargando: false })
    await act(async () => pedidos[1].mal("caído"))
    expect(result.current).toMatchObject({ datos: "uno", error: "caído" })

    act(() => result.current.recargar())
    await act(async () => pedidos[2].ok("dos"))
    expect(result.current).toMatchObject({ datos: "dos", error: null })
  })

  it("actualizar reemplaza los datos y descarta la respuesta que venía en camino", async () => {
    const { consultar, pedidos } = consultaManual()
    const { result } = renderHook(() => useConsulta(consultar))

    act(() => result.current.actualizar("de la operación"))
    await act(async () => pedidos[0].ok("vieja"))

    expect(pedidos[0].signal.aborted).toBe(true)
    expect(result.current).toMatchObject({ datos: "de la operación", cargando: false })
  })

  it("no pide nada mientras la consulta devuelve null", () => {
    const sinParametro: Consultar<string> = () => null
    const { result } = renderHook(() => useConsulta(sinParametro))

    expect(result.current.datos).toBeNull()
  })

  it("con el doble montaje de StrictMode queda vigente el segundo pedido", async () => {
    const { consultar, pedidos } = consultaManual()
    const { result } = renderHook(() => useConsulta(consultar), { wrapper: StrictMode })

    expect(pedidos).toHaveLength(2)
    expect(pedidos[0].signal.aborted).toBe(true)
    await act(async () => pedidos[1].ok("uno"))
    await waitFor(() => expect(result.current.datos).toBe("uno"))
  })
})
