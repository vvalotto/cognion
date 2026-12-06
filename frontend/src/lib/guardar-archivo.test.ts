import { afterEach, describe, expect, it, vi } from "vitest"

import { guardarArchivo } from "@/lib/guardar-archivo"

describe("guardarArchivo", () => {
  afterEach(() => {
    vi.restoreAllMocks()
  })

  it("descarga el contenido con el nombre indicado y libera el enlace temporal", () => {
    const crear = vi.fn(() => "blob:falso")
    const revocar = vi.fn()
    vi.stubGlobal("URL", { createObjectURL: crear, revokeObjectURL: revocar })
    const click = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(function (this: HTMLAnchorElement) {
      expect(this.download).toBe("evaluacion-x.pdf")
      expect(this.href).toBe("blob:falso")
    })

    guardarArchivo(new Blob(["%PDF"]), "evaluacion-x.pdf")

    expect(click).toHaveBeenCalledOnce()
    expect(revocar).toHaveBeenCalledWith("blob:falso")
    expect(document.querySelector("a[download]")).toBeNull()
    vi.unstubAllGlobals()
  })
})
