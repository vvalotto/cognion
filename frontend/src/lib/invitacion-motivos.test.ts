import { describe, expect, it } from "vitest"

import { motivoDeInvitacion } from "./invitacion-motivos"

describe("motivoDeInvitacion", () => {
  it.each([
    ["invitacion_vencida", "vencida"],
    ["invitacion_usada", "usada"],
    ["comision_cerrada", "comision_cerrada"],
    ["comision_deshabilitada", "comision_deshabilitada"],
  ])("el código %s lleva al motivo %s", (codigo, motivo) => {
    expect(motivoDeInvitacion({ codigo, mensaje: "x" })).toBe(motivo)
  })

  it("un código desconocido o un detalle de texto caen en 'invalida'", () => {
    expect(motivoDeInvitacion({ codigo: "otro", mensaje: "x" })).toBe("invalida")
    expect(motivoDeInvitacion("texto")).toBe("invalida")
  })
})
