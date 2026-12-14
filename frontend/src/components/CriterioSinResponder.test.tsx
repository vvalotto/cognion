import { cleanup, render, screen } from "@testing-library/react"
import { afterEach, describe, expect, it } from "vitest"

import { CriterioSinResponder } from "@/components/CriterioSinResponder"

describe("CriterioSinResponder", () => {
  afterEach(cleanup)

  it("dice que lo no respondido cuenta como incorrecto", () => {
    render(<CriterioSinResponder />)

    expect(screen.getByText("Las preguntas sin responder cuentan como incorrectas.")).toBeTruthy()
  })
})
