import { useCallback, useRef, useState, type ChangeEvent, type ReactNode } from "react"
import { useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { ApiError } from "@/lib/api-client"
import { listarMaterias } from "@/lib/banco-preguntas-api"
import {
  importarPreguntas,
  interpretarArchivo,
  previsualizarImportacion,
  type ContenidoDeArchivo,
  type ResultadoImportacion,
  type VistaPrevia,
} from "@/lib/importacion-api"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"
import {
  Duplicadas,
  ErroresImportacion,
  VistaPreviaImportacion,
} from "@/pages/banco-preguntas/VistaPreviaImportacion"

interface Archivo {
  nombre: string
  contenido: ContenidoDeArchivo
}

type Paso =
  | { tipo: "elegir" }
  | { tipo: "esperando"; mensaje: string }
  | { tipo: "rechazado"; nombre: string; motivo: string }
  | { tipo: "analizado"; archivo: Archivo; vista: VistaPrevia }
  | { tipo: "listo"; resultado: ResultadoImportacion }
  | { tipo: "falla"; mensaje: string; reintentar: () => void }

const ERROR = "mt-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800"
const AVISO = "mt-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
const EXITO = "mt-4 rounded-lg border border-green-200 bg-green-50 px-3 py-2 text-sm text-green-800"

function mensajeDe(error: unknown): string {
  return error instanceof ApiError ? error.message : "No se pudo conectar con el servidor."
}

/** Cantidad con su sustantivo, concordado en número. */
function contar(cantidad: number, uno: string, varios: string): string {
  return `${cantidad} ${cantidad === 1 ? uno : varios}`
}

function preguntas(cantidad: number): string {
  return contar(cantidad, "pregunta", "preguntas")
}

function Acciones({ children }: { children: ReactNode }) {
  return <div className="mt-5 flex flex-wrap justify-end gap-2">{children}</div>
}

/** Importación de preguntas desde un archivo JSON (§2.9 `wireframes-banco-preguntas.md`). */
export function ImportarPreguntas() {
  const { materiaId } = useParams<{ materiaId: string }>()
  const navigate = useNavigate()
  const senal = useSenalDeEnvio(materiaId)
  const selector = useRef<HTMLInputElement>(null)
  const [paso, setPaso] = useState<Paso>({ tipo: "elegir" })

  const consultarMateria = useCallback(
    (signal: AbortSignal) =>
      listarMaterias(signal).then((todas) => todas.find((m) => m.id === materiaId) ?? null),
    [materiaId],
  )
  const { datos: materia, cargando, error } = useConsulta(consultarMateria)

  if (cargando) return <p className="text-sm text-muted-foreground">Cargando…</p>
  if (error || !materia) {
    return <p className="text-sm text-muted-foreground">No se pudo cargar la materia.</p>
  }
  const { bancoId, nombre: nombreMateria } = materia

  const volver = () => void navigate(`/materias/${materiaId}/banco`)
  const elegirOtro = () => setPaso({ tipo: "elegir" })

  async function analizar(archivo: Archivo) {
    setPaso({ tipo: "esperando", mensaje: "Validando el archivo…" })
    try {
      const vista = await previsualizarImportacion(bancoId, archivo.contenido, senal())
      setPaso(
        vista.rechazo
          ? { tipo: "rechazado", nombre: archivo.nombre, motivo: vista.rechazo.mensaje }
          : { tipo: "analizado", archivo, vista },
      )
    } catch (fallo) {
      if (senal()?.aborted) return
      setPaso({ tipo: "falla", mensaje: mensajeDe(fallo), reintentar: () => void analizar(archivo) })
    }
  }

  async function confirmar(archivo: Archivo) {
    setPaso({ tipo: "esperando", mensaje: "Importando…" })
    try {
      const resultado = await importarPreguntas(bancoId, archivo.contenido, senal())
      setPaso({ tipo: "listo", resultado })
    } catch (fallo) {
      if (senal()?.aborted) return
      setPaso({
        tipo: "falla",
        mensaje: mensajeDe(fallo),
        reintentar: () => void confirmar(archivo),
      })
    }
  }

  async function alElegir(evento: ChangeEvent<HTMLInputElement>) {
    const elegido = evento.target.files?.[0]
    evento.target.value = "" // permite volver a elegir el mismo archivo ya corregido
    if (!elegido) return
    const contenido = interpretarArchivo(await elegido.text())
    if (contenido === null) {
      setPaso({ tipo: "rechazado", nombre: elegido.name, motivo: "No es un archivo JSON válido." })
      return
    }
    await analizar({ nombre: elegido.name, contenido })
  }

  return (
    <div>
      <Breadcrumb
        items={[
          { label: "Banco de preguntas" },
          { label: nombreMateria, to: `/materias/${materiaId}/banco` },
          { label: "Importar" },
        ]}
      />
      <input
        ref={selector}
        type="file"
        accept=".json,application/json"
        aria-label="Archivo JSON"
        className="hidden"
        onChange={(evento) => void alElegir(evento)}
      />
      {contenidoDelPaso()}
    </div>
  )

  function contenidoDelPaso(): ReactNode {
    switch (paso.tipo) {
      case "elegir":
        return (
          <>
            <h1 className="text-lg font-semibold">Importar preguntas</h1>
            <p className="text-sm text-muted-foreground">
              Se agregan al banco de <b>{nombreMateria}</b>. Nada se guarda hasta que confirmes.
            </p>
            <div className="mt-4 rounded-xl border-2 border-dashed border-border bg-card px-4 py-8 text-center">
              <p className="mb-3 text-sm">
                Elegí un archivo <code>.json</code> de hasta 200 preguntas
              </p>
              <Button onClick={() => selector.current?.click()}>Elegir archivo…</Button>
            </div>
            <p className="mt-3 text-sm text-muted-foreground">
              ¿No tenés el archivo? Lo genera el skill <code>generar-preguntas</code> incluido en el
              repositorio.{" "}
              <a href="/ejemplo-preguntas.json" download className="text-primary underline">
                Ver el formato
              </a>
            </p>
            <Acciones>
              <Button variant="outline" onClick={volver}>
                Cancelar
              </Button>
            </Acciones>
          </>
        )
      case "esperando":
        return (
          <p role="status" className="text-sm text-muted-foreground">
            {paso.mensaje}
          </p>
        )
      case "rechazado":
        return (
          <>
            <h1 className="text-lg font-semibold">Importar preguntas</h1>
            <div role="alert" className={ERROR}>
              <p className="font-bold">No se pudo leer {paso.nombre}</p>
              <p>{paso.motivo}</p>
            </div>
            <Acciones>
              <Button variant="outline" onClick={volver}>
                Cancelar
              </Button>
              <Button onClick={elegirOtro}>Subir otro archivo</Button>
            </Acciones>
          </>
        )
      case "analizado":
        return analisis(paso.archivo, paso.vista)
      case "listo":
        return (
          <>
            <h1 className="text-lg font-semibold">Importación terminada</h1>
            <div role="status" className={EXITO}>
              {paso.resultado.agregadas === 1 ? "Se agregó" : "Se agregaron"}{" "}
              {preguntas(paso.resultado.agregadas)} al banco de {nombreMateria}.{" "}
              {paso.resultado.omitidas === 1 ? "Se omitió" : "Se omitieron"}{" "}
              {contar(paso.resultado.omitidas, "duplicada", "duplicadas")}.
            </div>
            <p className="mt-3 text-sm text-muted-foreground">
              El banco tiene ahora {preguntas(paso.resultado.total_activas)} activas.
            </p>
            <Acciones>
              <Button variant="outline" onClick={elegirOtro}>
                Importar otro archivo
              </Button>
              <Button onClick={volver}>Volver al banco</Button>
            </Acciones>
          </>
        )
      case "falla":
        return (
          <>
            <h1 className="text-lg font-semibold">Importar preguntas</h1>
            <div role="alert" className={ERROR}>
              {paso.mensaje} No se importó nada.
            </div>
            <Acciones>
              <Button variant="outline" onClick={volver}>
                Cancelar
              </Button>
              <Button onClick={paso.reintentar}>Reintentar</Button>
            </Acciones>
          </>
        )
    }
  }

  function analisis(archivo: Archivo, vista: VistaPrevia): ReactNode {
    if (vista.errores.length > 0) {
      const conError = new Set(vista.errores.map((e) => e.posicion)).size
      return (
        <>
          <h1 className="text-lg font-semibold">Hay que corregir el archivo</h1>
          <p className="text-sm text-muted-foreground">
            {archivo.nombre} · {preguntas(vista.total)} · {contar(vista.errores.length, "error", "errores")}{" "}
            en {preguntas(conError)}
          </p>
          <div role="alert" className={ERROR}>
            No se importa ninguna pregunta mientras haya errores. Corregí el archivo y volvé a
            subirlo.
          </div>
          <ErroresImportacion errores={vista.errores} />
          <Acciones>
            <Button variant="outline" onClick={volver}>
              Cancelar
            </Button>
            <Button onClick={elegirOtro}>Subir otro archivo</Button>
          </Acciones>
        </>
      )
    }
    if (vista.a_importar.length === 0) {
      return (
        <>
          <h1 className="text-lg font-semibold">No hay preguntas nuevas</h1>
          <div role="status" className={AVISO}>
            Todas las preguntas de {archivo.nombre} ya están en el banco de {nombreMateria} o se
            repiten. No hay nada para importar.
          </div>
          <details className="mt-3">
            <summary className="cursor-pointer text-sm">
              {vista.duplicadas.length === 1
                ? "Ver la duplicada"
                : `Ver las ${vista.duplicadas.length} duplicadas`}
            </summary>
            <Duplicadas duplicadas={vista.duplicadas} />
          </details>
          <Acciones>
            <Button variant="outline" onClick={elegirOtro}>
              Subir otro archivo
            </Button>
            <Button onClick={volver}>Volver al banco</Button>
          </Acciones>
        </>
      )
    }
    return (
      <>
        <h1 className="text-lg font-semibold">Vista previa</h1>
        <p className="text-sm text-muted-foreground">{archivo.nombre} · todavía no se guardó nada</p>
        <VistaPreviaImportacion materia={nombreMateria} vista={vista} />
        <Acciones>
          <Button variant="outline" onClick={volver}>
            Descartar
          </Button>
          <Button onClick={() => void confirmar(archivo)}>
            Importar {preguntas(vista.a_importar.length)}
          </Button>
        </Acciones>
      </>
    )
  }
}
