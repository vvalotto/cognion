import { cleanup, render, screen } from "@testing-library/react"
import { MemoryRouter } from "react-router"
import { afterEach, describe, expect, it } from "vitest"

import { NoEsDeTuComision } from "./NoEsDeTuComision"

describe("NoEsDeTuComision (US-RT-02)", () => {
  afterEach(cleanup)

  it("explica sin revelar comisiones y ofrece volver", () => {
    render(
      <MemoryRouter>
        <NoEsDeTuComision />
      </MemoryRouter>,
    )

    expect(screen.getByText("Esta actividad no es de tu comisión")).toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Volver a mis actividades" })).toHaveAttribute(
      "href",
      "/mis-actividades/materias",
    )
  })
})
