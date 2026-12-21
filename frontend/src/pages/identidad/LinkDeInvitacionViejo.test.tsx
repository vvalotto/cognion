import { render, screen } from "@testing-library/react"
import { MemoryRouter } from "react-router"
import { afterEach, describe, expect, it, vi } from "vitest"

import { LinkDeInvitacionViejo } from "./LinkDeInvitacionViejo"

afterEach(() => vi.unstubAllGlobals())

describe("LinkDeInvitacionViejo", () => {
  it("avisa que los links ya no se usan y ofrece crear cuenta o ingresar, sin pedir nada a la API", () => {
    const fetchMock = vi.fn()
    vi.stubGlobal("fetch", fetchMock)

    render(
      <MemoryRouter initialEntries={["/registro?token=abc"]}>
        <LinkDeInvitacionViejo />
      </MemoryRouter>,
    )

    expect(
      screen.getByRole("heading", { name: "Los links de invitación ya no se usan" }),
    ).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Crear cuenta" })).toHaveAttribute("href", "/autoregistro")
    expect(screen.getByRole("link", { name: "Ingresar" })).toHaveAttribute("href", "/login")
    expect(fetchMock).not.toHaveBeenCalled()
  })
})
