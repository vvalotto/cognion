import { useEffect, useRef, useState, type FormEvent } from "react"
import { useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select } from "@/components/ui/select"
import {
  derivarSugerencias,
  editarPregunta,
  filtrarBanco,
  listarMaterias,
  type Dificultad,
  type Importancia,
  type MateriaListItemResponse,
  type Opcion,
  PreguntaEnUsoError,
  PreguntaYaModificadaError,
  type PreguntaResponse,
} from "@/lib/banco-preguntas-api"
import { sugerenciasDeTema } from "@/lib/unidad-tema"

const NIVELES: Array<Dificultad | Importancia> = ["alto", "medio", "bajo"]
const ETIQUETA_NIVEL: Record<Dificultad | Importancia, string> = {
  alto: "Alto",
  medio: "Medio",
  bajo: "Bajo",
}

function esOpcionMultiple(pregunta: PreguntaResponse): boolean {
  return "opciones" in pregunta
}

function opcionVacia(): Opcion {
  return { texto: "", esCorrecta: false }
}

/** Pantalla de edición de una pregunta existente (§2.7 `wireframes-banco-preguntas.md`). */
export function EditarPregunta() {
  const { materiaId, preguntaId } = useParams<{ materiaId: string; preguntaId: string }>()
  const navigate = useNavigate()

  const [materia, setMateria] = useState<MateriaListItemResponse | null>(null)
  const [pregunta, setPregunta] = useState<PreguntaResponse | null | undefined>(undefined)
  const [texto, setTexto] = useState("")
  const [opciones, setOpciones] = useState<Opcion[]>([opcionVacia(), opcionVacia()])
  const [respuestaCorrecta, setRespuestaCorrecta] = useState<boolean | null>(null)
  const [unidadTematica, setUnidadTematica] = useState("")
  const [tema, setTema] = useState("")
  const [dificultad, setDificultad] = useState<Dificultad>("medio")
  const [importancia, setImportancia] = useState<Importancia>("medio")
  const [error, setError] = useState<string | null>(null)
  const [motivoDeRechazo, setMotivoDeRechazo] = useState<string | null>(null)
  const [yaModificada, setYaModificada] = useState(false)
  const [sugerenciasUnidad, setSugerenciasUnidad] = useState<string[]>([])
  const [preguntasBanco, setPreguntasBanco] = useState<PreguntaResponse[]>([])

  const controladorSubmitRef = useRef<AbortController | null>(null)
  if (!controladorSubmitRef.current) controladorSubmitRef.current = new AbortController()

  useEffect(() => {
    const controller = new AbortController()
    listarMaterias(controller.signal)
      .then((materias) => setMateria(materias.find((m) => m.id === materiaId) ?? null))
      .catch(() => {})
    return () => controller.abort()
  }, [materiaId])

  useEffect(() => {
    if (!materia) return undefined
    const controller = new AbortController()
    filtrarBanco(materia.bancoId, {}, undefined, controller.signal)
      .then((resultado) => {
        const { unidades } = derivarSugerencias(resultado.preguntas)
        setSugerenciasUnidad(unidades)
        setPreguntasBanco(resultado.preguntas)
        const encontrada = resultado.preguntas.find((p) => p.id === preguntaId) ?? null
        setPregunta(encontrada)
        if (encontrada) {
          setTexto(encontrada.texto)
          setUnidadTematica(encontrada.unidadTematica)
          setTema(encontrada.tema)
          setDificultad(encontrada.dificultad)
          setImportancia(encontrada.importancia)
          if (esOpcionMultiple(encontrada) && "opciones" in encontrada) {
            setOpciones(encontrada.opciones)
          } else if ("respuestaCorrecta" in encontrada) {
            setRespuestaCorrecta(encontrada.respuestaCorrecta)
          }
        }
      })
      .catch(() => {})
    return () => controller.abort()
  }, [materia, preguntaId])

  useEffect(() => {
    // Crea un controller nuevo en cada montaje real — en StrictMode (dev), React monta,
    // desmonta y vuelve a montar el efecto para detectar cleanups faltantes; si el cleanup
    // abortara el mismo controller creado en el render (arriba), el segundo montaje quedaría
    // con la señal ya abortada y todo submit posterior se descartaría en silencio.
    const controller = new AbortController()
    controladorSubmitRef.current = controller
    return () => controller.abort()
  }, [])

  function actualizarOpcionTexto(indice: number, texto: string) {
    setOpciones((prev) => prev.map((o, i) => (i === indice ? { ...o, texto } : o)))
  }

  function marcarCorrecta(indice: number) {
    setOpciones((prev) => prev.map((o, i) => ({ ...o, esCorrecta: i === indice })))
  }

  function agregarOpcion() {
    setOpciones((prev) => [...prev, opcionVacia()])
  }

  function quitarOpcion(indice: number) {
    setOpciones((prev) => prev.filter((_, i) => i !== indice))
  }

  const sugerenciasTema = sugerenciasDeTema(preguntasBanco, unidadTematica)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)

    if (!pregunta || !preguntaId) return
    const esOM = esOpcionMultiple(pregunta)

    if (esOM) {
      if (opciones.length < 2) {
        setError("Se necesitan al menos 2 opciones.")
        return
      }
      if (!opciones.some((o) => o.esCorrecta)) {
        setError("Marcá exactamente una opción como correcta.")
        return
      }
    } else if (respuestaCorrecta === null) {
      setError("Elegí si la respuesta correcta es Verdadero o Falso.")
      return
    }

    try {
      await editarPregunta(
        preguntaId,
        {
          texto,
          unidadTematica,
          tema,
          dificultad,
          importancia,
          opciones: esOM ? opciones : undefined,
          respuestaCorrecta: esOM ? undefined : (respuestaCorrecta ?? undefined),
        },
        controladorSubmitRef.current?.signal,
      )
      void navigate(`/materias/${materiaId}/banco`)
    } catch (err) {
      if (controladorSubmitRef.current?.signal.aborted) return
      if (err instanceof PreguntaEnUsoError) {
        setMotivoDeRechazo(err.message)
        return
      }
      if (err instanceof PreguntaYaModificadaError) {
        setYaModificada(true)
        return
      }
      throw err
    }
  }

  if (materia === null || pregunta === undefined) {
    return <p className="text-sm text-muted-foreground">Cargando…</p>
  }

  if (pregunta === null) {
    return <p className="text-sm text-muted-foreground">No se encontró la pregunta a editar.</p>
  }

  const esOM = esOpcionMultiple(pregunta)

  if (yaModificada) {
    return (
      <div>
        <Breadcrumb
          items={[
            { label: "Banco de preguntas" },
            { label: materia?.nombre ?? "…", to: `/materias/${materiaId}/banco` },
            { label: "Editar pregunta" },
          ]}
        />
        <h1 className="text-lg font-semibold">Editar pregunta</h1>
        <div
          role="alert"
          className="mt-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
        >
          <p className="font-medium">Esta pregunta ya fue modificada</p>
          <p>Otra edición o una baja se guardó antes que la tuya. No se guardaron tus cambios.</p>
          <p className="mt-1.5 text-foreground">Volvé al banco para ver la versión vigente.</p>
        </div>
        <div className="mt-4 flex gap-2">
          <Button onClick={() => navigate(`/materias/${materiaId}/banco`)}>Volver al banco</Button>
        </div>
      </div>
    )
  }

  return (
    <div>
      <Breadcrumb
        items={[
          { label: "Banco de preguntas" },
          { label: materia?.nombre ?? "…", to: `/materias/${materiaId}/banco` },
          { label: "Editar pregunta" },
        ]}
      />
      <h1 className="text-lg font-semibold">
        Editar pregunta de {esOM ? "Opción múltiple" : "Verdadero/Falso"}
      </h1>

      {motivoDeRechazo && (
        <div
          role="alert"
          className="mb-4 mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          <p className="font-medium">No se pueden guardar los cambios</p>
          <p>{motivoDeRechazo}</p>
          <p className="mt-1.5 text-foreground">
            Dejá la unidad y el tema como estaban, o agregá otra pregunta a ese tema primero.
          </p>
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="mb-4 mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          <p className="font-medium">{error}</p>
        </div>
      )}

      <Card className="mt-4">
      <CardContent>
      <form className="flex flex-col gap-5" onSubmit={handleSubmit}>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="editar-texto">Texto de la pregunta</Label>
          <textarea
            id="editar-texto"
            required
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            className="min-h-24 rounded-lg border border-input bg-primary/5 px-3 py-2 text-sm shadow-sm outline-none focus-visible:border-ring focus-visible:bg-background focus-visible:ring-3 focus-visible:ring-ring/50"
          />
        </div>

        {esOM ? (
          <div className="flex flex-col gap-2">
            <Label>Opciones</Label>
            {opciones.map((opcion, indice) => (
              <div
                key={indice}
                className={
                  "flex items-center gap-2 rounded-lg border px-2 py-1.5 " +
                  (opcion.esCorrecta ? "border-accent bg-accent/10" : "border-border")
                }
              >
                <input
                  type="radio"
                  name="opcion-correcta"
                  aria-label={`Marcar opción ${indice + 1} como correcta`}
                  checked={opcion.esCorrecta}
                  onChange={() => marcarCorrecta(indice)}
                />
                <Input
                  type="text"
                  required
                  value={opcion.texto}
                  onChange={(e) => actualizarOpcionTexto(indice, e.target.value)}
                  placeholder={`Opción ${indice + 1}`}
                />
                <button
                  type="button"
                  disabled={opciones.length <= 2}
                  aria-label={`Quitar opción ${indice + 1}`}
                  onClick={() => quitarOpcion(indice)}
                  className="rounded-md border border-border px-2 py-1 text-xs disabled:opacity-40"
                >
                  ✕
                </button>
              </div>
            ))}
            <Button type="button" variant="outline" onClick={agregarOpcion}>
              + Agregar opción
            </Button>
          </div>
        ) : (
          <div className="flex flex-col gap-2">
            <Label>Respuesta correcta</Label>
            <div className="flex gap-2">
              <button
                type="button"
                aria-pressed={respuestaCorrecta === true}
                onClick={() => setRespuestaCorrecta(true)}
                className={`flex-1 rounded-lg border px-4 py-3 text-sm font-semibold ${
                  respuestaCorrecta === true
                    ? "border-accent bg-accent/10"
                    : "border-border"
                }`}
              >
                Verdadero
              </button>
              <button
                type="button"
                aria-pressed={respuestaCorrecta === false}
                onClick={() => setRespuestaCorrecta(false)}
                className={`flex-1 rounded-lg border px-4 py-3 text-sm font-semibold ${
                  respuestaCorrecta === false
                    ? "border-accent bg-accent/10"
                    : "border-border"
                }`}
              >
                Falso
              </button>
            </div>
          </div>
        )}

        <div className="flex flex-col gap-1.5">
          <Label htmlFor="editar-unidad">Unidad temática</Label>
          <Input
            id="editar-unidad"
            type="text"
            required
            list="editar-unidad-sugerencias"
            value={unidadTematica}
            onChange={(e) => setUnidadTematica(e.target.value)}
          />
          <datalist id="editar-unidad-sugerencias">
            {sugerenciasUnidad.map((valor) => (
              <option key={valor} value={valor} />
            ))}
          </datalist>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="editar-tema">Tema</Label>
          <Input
            id="editar-tema"
            type="text"
            required
            list="editar-tema-sugerencias"
            value={tema}
            aria-invalid={motivoDeRechazo !== null}
            onChange={(e) => setTema(e.target.value)}
          />
          <datalist id="editar-tema-sugerencias">
            {sugerenciasTema.map((valor) => (
              <option key={valor} value={valor} />
            ))}
          </datalist>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="editar-dificultad">Dificultad</Label>
          <Select
            id="editar-dificultad"
            value={dificultad}
            onChange={(e) => setDificultad(e.target.value as Dificultad)}
          >
            {NIVELES.map((nivel) => (
              <option key={nivel} value={nivel}>
                {ETIQUETA_NIVEL[nivel]}
              </option>
            ))}
          </Select>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="editar-importancia">Importancia</Label>
          <Select
            id="editar-importancia"
            value={importancia}
            onChange={(e) => setImportancia(e.target.value as Importancia)}
          >
            {NIVELES.map((nivel) => (
              <option key={nivel} value={nivel}>
                {ETIQUETA_NIVEL[nivel]}
              </option>
            ))}
          </Select>
        </div>

        <div className="flex gap-2">
          <Button type="submit">Guardar cambios</Button>
          <Button
            type="button"
            variant="outline"
            onClick={() => navigate(`/materias/${materiaId}/banco`)}
          >
            Cancelar
          </Button>
        </div>
      </form>
      </CardContent>
      </Card>
    </div>
  )
}
