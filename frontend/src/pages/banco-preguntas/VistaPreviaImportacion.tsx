import { Badge } from "@/components/ui/badge"
import { Card } from "@/components/ui/card"
import {
  Table,
  TableBody,
  TableCell,
  TableHeader,
  TableHeaderCell,
  TableRow,
} from "@/components/ui/table"
import type { PreguntaPrevisualizada, VistaPrevia } from "@/lib/importacion-api"

const AVISO = "rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"

/** Tabla de errores por pregunta: con errores no hay forma de confirmar (§2.9). */
export function ErroresImportacion({ errores }: { errores: VistaPrevia["errores"] }) {
  return (
    <Card className="mt-4 overflow-x-auto py-0">
      <Table>
        <TableHeader>
          <tr>
            <TableHeaderCell>N.º</TableHeaderCell>
            <TableHeaderCell>Enunciado</TableHeaderCell>
            <TableHeaderCell>Campo</TableHeaderCell>
            <TableHeaderCell>Problema</TableHeaderCell>
          </tr>
        </TableHeader>
        <TableBody>
          {errores.map((error, indice) => (
            <TableRow key={indice}>
              <TableCell>{error.posicion}</TableCell>
              <TableCell className="max-w-[240px]">{error.enunciado ?? "—"}</TableCell>
              <TableCell>
                <code className="text-xs">{error.campo}</code>
              </TableCell>
              <TableCell>{error.problema}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Card>
  )
}

/** Lista de las preguntas que se omiten, con su motivo. */
export function Duplicadas({ duplicadas }: { duplicadas: VistaPrevia["duplicadas"] }) {
  return (
    <Card className="mt-2 overflow-x-auto py-0">
      <Table>
        <TableHeader>
          <tr>
            <TableHeaderCell>N.º</TableHeaderCell>
            <TableHeaderCell>Enunciado</TableHeaderCell>
            <TableHeaderCell>Motivo</TableHeaderCell>
          </tr>
        </TableHeader>
        <TableBody>
          {duplicadas.map((duplicada) => (
            <TableRow key={duplicada.posicion}>
              <TableCell>{duplicada.posicion}</TableCell>
              <TableCell>{duplicada.enunciado}</TableCell>
              <TableCell>
                {duplicada.posicion_original === null
                  ? "Ya está en el banco"
                  : `Repite la pregunta ${duplicada.posicion_original} del archivo`}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Card>
  )
}

function Contador({ valor, etiqueta }: { valor: number; etiqueta: string }) {
  return (
    <Card className="min-w-[150px] flex-1 p-4">
      <p className="text-2xl font-bold">{valor}</p>
      <p className="text-sm text-muted-foreground">{etiqueta}</p>
    </Card>
  )
}

function Respuestas({ pregunta }: { pregunta: PreguntaPrevisualizada }) {
  const opciones = pregunta.opciones ?? [
    { texto: "Verdadero", es_correcta: pregunta.respuesta_correcta === true },
    { texto: "Falso", es_correcta: pregunta.respuesta_correcta === false },
  ]
  return (
    <ul className="px-6 pb-3 text-sm">
      {opciones.map((opcion, indice) => (
        <li key={indice} className={opcion.es_correcta ? "font-bold text-green-800" : undefined}>
          {opcion.es_correcta ? "✓" : "○"} {opcion.texto}
          {opcion.es_correcta && <span className="sr-only"> (correcta)</span>}
        </li>
      ))}
    </ul>
  )
}

/** Vista previa de un archivo sin errores y con preguntas nuevas (§2.9). */
export function VistaPreviaImportacion({
  materia,
  vista,
}: {
  materia: string
  vista: VistaPrevia
}) {
  const esNuevo = (pregunta: PreguntaPrevisualizada) =>
    vista.pares_nuevos.some(
      (par) => par.unidad_tematica === pregunta.unidad_tematica && par.tema === pregunta.tema,
    )

  return (
    <div>
      <Card className="mt-4 border-l-4 border-l-primary p-4">
        <p className="text-sm">Se van a agregar al banco de</p>
        <p className="text-xl font-bold">{materia}</p>
      </Card>

      <div className="mt-4 flex flex-wrap gap-3">
        <Contador valor={vista.a_importar.length} etiqueta="se importan" />
        <Contador valor={vista.duplicadas.length} etiqueta="duplicadas, se omiten" />
        <Contador valor={vista.errores.length} etiqueta="errores" />
      </div>

      {vista.pares_nuevos.length > 0 && (
        <div role="status" className={`mt-4 ${AVISO}`}>
          <p className="font-bold">Unidades y temas que todavía no existen en este banco</p>
          <ul>
            {vista.pares_nuevos.map((par) => (
              <li key={`${par.unidad_tematica}-${par.tema}`}>
                {par.unidad_tematica} › {par.tema}
              </li>
            ))}
          </ul>
          <p>Si es un error de tipeo, corregí el archivo antes de importar.</p>
        </div>
      )}

      <h2 className="mt-6 text-sm font-bold">Se importan ({vista.a_importar.length})</h2>
      {vista.a_importar.map((pregunta, indice) => (
        <details
          key={pregunta.posicion}
          open={indice === 0}
          className="mt-2 rounded-lg border border-border bg-card"
        >
          <summary className="cursor-pointer px-3 py-2 text-sm">
            {pregunta.posicion}. {pregunta.texto}
            <span className="mt-1 flex flex-wrap items-center gap-1.5 text-xs text-muted-foreground">
              <Badge variant={pregunta.opciones ? "tipo-om" : "tipo-vf"}>
                {pregunta.opciones ? "Opción múltiple" : "Verdadero/Falso"}
              </Badge>
              <span>
                {pregunta.unidad_tematica} · {pregunta.tema}
              </span>
              {esNuevo(pregunta) && <Badge variant="estado-en-espera">nuevo</Badge>}
              <span>
                · Dificultad {pregunta.dificultad} · Importancia {pregunta.importancia}
              </span>
            </span>
          </summary>
          <Respuestas pregunta={pregunta} />
        </details>
      ))}

      {vista.duplicadas.length > 0 && (
        <>
          <h2 className="mt-6 text-sm font-bold">
            Duplicadas, se omiten ({vista.duplicadas.length})
          </h2>
          <Duplicadas duplicadas={vista.duplicadas} />
        </>
      )}
    </div>
  )
}
