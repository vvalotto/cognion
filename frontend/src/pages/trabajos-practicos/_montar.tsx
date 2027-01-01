import { render } from "@testing-library/react"
import { createMemoryRouter, RouterProvider } from "react-router"

import { EntregaTrabajoPractico } from "./EntregaTrabajoPractico"
import { GrupoTrabajoPractico } from "./GrupoTrabajoPractico"
import { GruposTrabajoPractico } from "./GruposTrabajoPractico"
import { InicioTrabajoPractico } from "./InicioTrabajoPractico"
import { RubricasTrabajoPractico } from "./RubricasTrabajoPractico"

/** Monta las pantallas de trabajos prácticos con sus rutas; devuelve el router para ver dónde quedó. */
export function montarEn(ruta: string) {
  const base = "/trabajos-practicos/:trabajoId/comisiones/:comisionId"
  const router = createMemoryRouter(
    [
      { path: "/trabajos-practicos", element: <InicioTrabajoPractico /> },
      { path: `${base}/grupos`, element: <GruposTrabajoPractico /> },
      { path: `${base}/grupos/:grupoId`, element: <GrupoTrabajoPractico /> },
      { path: `${base}/rubricas`, element: <RubricasTrabajoPractico /> },
      { path: `${base}/entregas/nueva`, element: <EntregaTrabajoPractico /> },
      { path: `${base}/entregas/:entregaId`, element: <EntregaTrabajoPractico /> },
    ],
    { initialEntries: [ruta] },
  )
  render(<RouterProvider router={router} />)
  return router
}
