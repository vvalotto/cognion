import { render } from "@testing-library/react"
import { createMemoryRouter, RouterProvider } from "react-router"

import { ComisionesTrabajosPracticos } from "./ComisionesTrabajosPracticos"
import { EntregaTrabajoPractico } from "./EntregaTrabajoPractico"
import { EvaluarTrabajoPractico } from "./EvaluarTrabajoPractico"
import { FinalTrabajoPractico } from "./FinalTrabajoPractico"
import { GrupoTrabajoPractico } from "./GrupoTrabajoPractico"
import { GruposTrabajoPractico } from "./GruposTrabajoPractico"
import { InicioTrabajoPractico } from "./InicioTrabajoPractico"
import { ResumenTrabajoPractico } from "./ResumenTrabajoPractico"
import { RevisarTrabajoPractico } from "./RevisarTrabajoPractico"
import { RubricasTrabajoPractico } from "./RubricasTrabajoPractico"
import { PATRON_DE_EVALUAR } from "./rutas"

/** Monta las pantallas de trabajos prácticos con sus rutas; devuelve el router para ver dónde quedó. */
export function montarEn(ruta: string) {
  const base = "/trabajos-practicos/:trabajoId/comisiones/:comisionId"
  const router = createMemoryRouter(
    [
      { path: "/trabajos-practicos", element: <InicioTrabajoPractico /> },
      { path: "/trabajos-practicos/materias/:materiaId", element: <ComisionesTrabajosPracticos /> },
      { path: `${base}/grupos`, element: <GruposTrabajoPractico /> },
      { path: `${base}/grupos/:grupoId`, element: <GrupoTrabajoPractico /> },
      { path: `${base}/grupos/:grupoId/final`, element: <FinalTrabajoPractico /> },
      { path: PATRON_DE_EVALUAR, element: <EvaluarTrabajoPractico /> },
      {
        path: `${base}/grupos/:grupoId/entregas/:entregaId/revision`,
        element: <RevisarTrabajoPractico />,
      },
      { path: `${base}/resumen`, element: <ResumenTrabajoPractico /> },
      { path: `${base}/rubricas`, element: <RubricasTrabajoPractico /> },
      { path: `${base}/entregas/nueva`, element: <EntregaTrabajoPractico /> },
      { path: `${base}/entregas/:entregaId`, element: <EntregaTrabajoPractico /> },
    ],
    { initialEntries: [ruta] },
  )
  render(<RouterProvider router={router} />)
  return router
}
