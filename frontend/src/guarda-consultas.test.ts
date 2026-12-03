import ts from "typescript"
import { describe, expect, it } from "vitest"

/**
 * `FE-02`: cargar datos es tarea de `useConsulta`. Estas pantallas todavía lo hacen con su propio
 * `useEffect`; la lista solo puede achicarse. Al migrar una, sacarla de acá.
 */
const CARGAN_A_MANO: string[] = [
  "./pages/actividad-evaluativa/ActividadDetalle.tsx",
  "./pages/actividad-evaluativa/Actividades.tsx",
  "./pages/actividad-evaluativa/CancelarSesionEnVivo.tsx",
  "./pages/actividad-evaluativa/CerrarActividad.tsx",
  "./pages/actividad-evaluativa/ComisionesDeMateria.tsx",
  "./pages/actividad-evaluativa/EditarTituloActividad.tsx",
  "./pages/actividad-evaluativa/EvaluacionSuspendida.tsx",
  "./pages/actividad-evaluativa/ExtenderPlazo.tsx",
  "./pages/actividad-evaluativa/MateriasActividades.tsx",
  "./pages/actividad-evaluativa/MisActividades.tsx",
  "./pages/actividad-evaluativa/MisMaterias.tsx",
  "./pages/actividad-evaluativa/NuevaActividad.tsx",
  "./pages/actividad-evaluativa/NuevaSesionEnVivo.tsx",
  "./pages/actividad-evaluativa/RendirEvaluacion.tsx",
  "./pages/actividad-evaluativa/RevisionEvaluacion.tsx",
  "./pages/actividad-evaluativa/SalaEsperaDocente.tsx",
  "./pages/actividad-evaluativa/SesionEnVivoEstudiante.tsx",
  "./pages/analytics/CompletitudActividad.tsx",
  "./pages/analytics/DesempenoPorAlumno.tsx",
  "./pages/analytics/DesempenoPorComision.tsx",
  "./pages/analytics/DesempenoPorComisionDetalleEstudiante.tsx",
  "./pages/analytics/DesempenoPorTema.tsx",
  "./pages/analytics/EvolucionTemporal.tsx",
  "./pages/analytics/MiDesempeno.tsx",
  "./pages/analytics/RankingPreguntasFalladas.tsx",
  "./pages/analytics/RevisionEvaluacionDocente.tsx",
  "./pages/banco-preguntas/Banco.tsx",
  "./pages/banco-preguntas/EditarMateria.tsx",
  "./pages/banco-preguntas/EditarPregunta.tsx",
  "./pages/banco-preguntas/EliminarMateria.tsx",
  "./pages/banco-preguntas/EliminarPregunta.tsx",
  "./pages/banco-preguntas/Materias.tsx",
  "./pages/banco-preguntas/NuevaPreguntaOpcionMultiple.tsx",
  "./pages/banco-preguntas/NuevaPreguntaTipo.tsx",
  "./pages/banco-preguntas/NuevaPreguntaVerdaderoFalso.tsx",
  "./pages/banco-preguntas/VerMateria.tsx",
  "./pages/cuentas/CuentaDetalle.tsx",
  "./pages/cuentas/Cuentas.tsx",
  "./pages/cuentas/EditarCuenta.tsx",
  "./pages/cuentas/EliminarCuenta.tsx",
  "./pages/cuentas/ResetearPassword.tsx",
  "./pages/identidad/AutoregistroEstudiante.tsx",
  "./pages/identidad/EditarComision.tsx",
  "./pages/identidad/EliminarComision.tsx",
  "./pages/identidad/Registro.tsx",
  "./pages/identidad/useNombreMateria.ts",
]

const fuentes = import.meta.glob<string>(
  ["./{pages,layouts,components}/**/*.{ts,tsx}", "!./**/*.test.{ts,tsx}"],
  { query: "?raw", import: "default", eager: true },
)

function recorrer(nodo: ts.Node, ver: (n: ts.Node) => void): void {
  ver(nodo)
  ts.forEachChild(nodo, (hijo) => recorrer(hijo, ver))
}

function analizar(ruta: string, texto: string) {
  const archivo = ts.createSourceFile(ruta, texto, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX)
  const deRed = new Set<string>()
  const funciones = new Map<string, ts.Node>()
  const efectos: ts.Node[] = []
  let consultaEscritaEnLaLlamada = false

  recorrer(archivo, (nodo) => {
    if (ts.isImportDeclaration(nodo) && /(-api|api-client)"$/.test(nodo.moduleSpecifier.getText())) {
      const nombrados = nodo.importClause?.namedBindings
      if (nodo.importClause?.phaseModifier !== ts.SyntaxKind.TypeKeyword && nombrados && ts.isNamedImports(nombrados)) {
        for (const item of nombrados.elements) if (!item.isTypeOnly) deRed.add(item.name.text)
      }
    }
    if (ts.isFunctionDeclaration(nodo) && nodo.name) funciones.set(nodo.name.text, nodo)
    if (ts.isVariableDeclaration(nodo) && nodo.initializer && ts.isIdentifier(nodo.name)) {
      if (ts.isArrowFunction(nodo.initializer)) funciones.set(nodo.name.text, nodo.initializer)
    }
    if (ts.isCallExpression(nodo)) {
      const llamado = nodo.expression.getText()
      const [primero] = nodo.arguments
      if (llamado === "useEffect" && primero) efectos.push(primero)
      if (llamado === "useConsulta" && primero && !ts.isIdentifier(primero)) {
        // Solo se admite un `useCallback`; una función suelta cambiaría en cada render.
        const esCallback = ts.isCallExpression(primero) && primero.expression.getText() === "useCallback"
        consultaEscritaEnLaLlamada ||= !esCallback
      }
    }
  })

  /** ¿Se llega desde acá a la red, directo o por una función del mismo archivo? */
  const vistas = new Set<string>()
  function pideALaRed(desde: ts.Node): boolean {
    let pide = false
    recorrer(desde, (nodo) => {
      if (!ts.isIdentifier(nodo)) return
      if (deRed.has(nodo.text)) pide = true
      const funcion = funciones.get(nodo.text)
      if (funcion && !vistas.has(nodo.text)) {
        vistas.add(nodo.text)
        pide = pideALaRed(funcion) || pide
      }
    })
    return pide
  }

  return {
    cargaAMano: efectos.some((efecto) => (vistas.clear(), pideALaRed(efecto))),
    consultaEscritaEnLaLlamada,
  }
}

const analisis = Object.entries(fuentes).map(([ruta, texto]) => ({ ruta, ...analizar(ruta, texto) }))

describe("guarda de la carga de datos (FE-02)", () => {
  it("revisa las pantallas", () => {
    expect(analisis.length).toBeGreaterThan(50)
  })

  it("no aparecen pantallas nuevas que carguen a mano, y las migradas salen de la lista", () => {
    const hoy = analisis.filter((a) => a.cargaAMano).map((a) => a.ruta).sort()
    expect(hoy).toEqual(CARGAN_A_MANO)
  })

  it("useConsulta recibe una función estable", () => {
    expect(analisis.filter((a) => a.consultaEscritaEnLaLlamada).map((a) => a.ruta)).toEqual([])
  })

  it("detecta la carga a mano, también a través de una función del archivo", () => {
    const sembrado = `
      import { listarMaterias } from "@/lib/banco-preguntas-api"
      function P() {
        function cargar() { void listarMaterias() }
        useEffect(() => { cargar() }, [])
        useConsulta((signal) => listarMaterias(signal))
      }`
    expect(analizar("sembrado.tsx", sembrado)).toEqual({
      cargaAMano: true,
      consultaEscritaEnLaLlamada: true,
    })
  })
})
