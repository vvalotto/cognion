import { cleanup, render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { afterEach, describe, expect, it, vi } from "vitest"

import { ConfirmarModal } from "@/components/ConfirmarModal"

function armar(props: Partial<Parameters<typeof ConfirmarModal>[0]> = {}) {
  const onConfirmar = vi.fn()
  const onCancelar = vi.fn()
  render(
    <ConfirmarModal
      titulo="¿Cerrar la comisión?"
      etiquetaConfirmar="Cerrar comisión"
      onConfirmar={onConfirmar}
      onCancelar={onCancelar}
      {...props}
    >
      <p>Detalle</p>
    </ConfirmarModal>,
  )
  return { onConfirmar, onCancelar }
}

describe("ConfirmarModal", () => {
  afterEach(() => cleanup())

  it("es un diálogo con título y deja el foco en Cancelar", () => {
    armar()

    expect(screen.getByRole("dialog", { name: "¿Cerrar la comisión?" })).toBeInTheDocument()
    expect(screen.getByText("Detalle")).toBeInTheDocument()
    expect(screen.getByRole("button", { name: "Cancelar" })).toHaveFocus()
  })

  it("confirma y cancela con los botones", async () => {
    const { onConfirmar, onCancelar } = armar()
    const user = userEvent.setup()

    await user.click(screen.getByRole("button", { name: "Cerrar comisión" }))
    await user.click(screen.getByRole("button", { name: "Cancelar" }))

    expect(onConfirmar).toHaveBeenCalledTimes(1)
    expect(onCancelar).toHaveBeenCalledTimes(1)
  })

  it("Esc cancela", async () => {
    const { onCancelar } = armar()

    await userEvent.setup().keyboard("{Escape}")

    expect(onCancelar).toHaveBeenCalledTimes(1)
  })

  it("ocupado deshabilita los botones y Esc no cancela", async () => {
    const { onCancelar } = armar({ ocupado: true })

    await userEvent.setup().keyboard("{Escape}")

    expect(onCancelar).not.toHaveBeenCalled()
    expect(screen.getByRole("button", { name: "Cancelar" })).toBeDisabled()
  })

  it("no deja confirmar mientras falta elegir algo", async () => {
    const { onConfirmar } = armar({ confirmarDeshabilitado: true })

    await userEvent.setup().click(screen.getByRole("button", { name: "Cerrar comisión" }))

    expect(onConfirmar).not.toHaveBeenCalled()
  })
})
