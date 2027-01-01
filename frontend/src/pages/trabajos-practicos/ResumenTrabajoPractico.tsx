import { Clock, Download, GraduationCap, Lock, RotateCcw, Table2 } from "lucide-react"
import { useCallback, type ReactNode } from "react"
import { Link, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { Button, buttonVariants } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { guardarArchivo } from "@/lib/guardar-archivo"
import {
  descargarResumen,
  obtenerResumen,
  type EstudianteDelResumen,
  type Resumen,
} from "@/lib/resumen-api"
import { useAccion } from "@/lib/use-accion"
import { useConsulta } from "@/lib/use-consulta"
import { cn } from "@/lib/utils"

import { Aviso, AvisoDeError, BOTON_DE_BLOQUE, MenuDelTrabajo, Titulo } from "./piezas"
import { rutaDeInicio } from "./rutas"
import { escribirNota, ORDEN_DE_VALORES, VALORES } from "./valores"

const TITULO = "bg-muted px-2.5 py-2 text-xs font-semibold text-muted-foreground"
const notaO = (valor: string | null) => (valor === null ? "–" : escribirNota(valor))

/** «Resumen»: todas las notas de la comisión en una pantalla, y su PDF (`RF-33`). */
export function ResumenTrabajoPractico() {
  const { trabajoId, comisionId } = useParams<{ trabajoId: string; comisionId: string }>()
  const { datos: resumen, error } = useConsulta(
    useCallback(
      (signal: AbortSignal) =>
        trabajoId && comisionId ? obtenerResumen(trabajoId, comisionId, signal) : null,
      [trabajoId, comisionId],
    ),
  )
  const descarga = useAccion()
  if (!trabajoId || !comisionId) return null

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: rutaDeInicio(comisionId) },
          { label: "Resumen" },
        ]}
      />
      <MenuDelTrabajo trabajoId={trabajoId} comisionId={comisionId} actual="resumen" />
      <h1 className="text-[21px] font-semibold">Resumen de la comisión</h1>
      {error !== null && <AvisoDeError mensaje="No se pudo cargar el resumen." />}
      {resumen === null && error === null && (
        <p className="text-sm text-muted-foreground">Cargando…</p>
      )}
      {resumen && (
        <>
          <p className="text-[13px] text-muted-foreground">
            {resumen.materia_nombre} · {resumen.horario}
          </p>
          <Totales totales={resumen.totales} />
          {resumen.grupos.length === 0 ? (
            <Aviso tono="gris">Todavía no hay grupos en la comisión.</Aviso>
          ) : (
            <>
              <EntregasPorGrupo resumen={resumen} />
              <NotasFinales estudiantes={resumen.estudiantes} />
            </>
          )}
          <AvisoDeError mensaje={descarga.error} />
          <Button
            type="button"
            className={BOTON_DE_BLOQUE}
            disabled={descarga.ocupado}
            onClick={() =>
              void descarga.ejecutar(
                (signal) => descargarResumen(trabajoId, comisionId, signal),
                ({ contenido, nombre }) =>
                  guardarArchivo(contenido, nombre ?? "resumen-trabajos-practicos.pdf"),
              )
            }
          >
            <Download aria-hidden="true" />
            {descarga.ocupado ? "Preparando el PDF…" : "Exportar a PDF"}
          </Button>
          <Link
            to={`/actividad-evaluativa/comisiones/${comisionId}`}
            className={cn(buttonVariants({ variant: "outline" }), BOTON_DE_BLOQUE)}
          >
            <Lock aria-hidden="true" />
            Ver el cierre de la comisión
          </Link>
        </>
      )}
    </div>
  )
}

function Totales({ totales }: { totales: Resumen["totales"] }) {
  const datos = [
    [`${totales.entregas_cerradas}/${totales.entregas}`, "entregas cerradas"],
    [notaO(totales.promedio), "promedio"],
    [`${totales.finales_cerradas}/${totales.grupos}`, "finales cerradas"],
  ]
  return (
    <dl className="my-3 grid grid-cols-3 gap-2">
      {datos.map(([valor, nombre]) => (
        <Card key={nombre} className="flex flex-col-reverse justify-end gap-1 px-1.5 py-3 text-center">
          <dt className="text-xs text-muted-foreground">{nombre}</dt>
          <dd className="text-[21px] font-bold text-[#145683] dark:text-foreground">{valor}</dd>
        </Card>
      ))}
    </dl>
  )
}

function EntregasPorGrupo({ resumen: { entregas, grupos } }: { resumen: Resumen }) {
  return (
    <>
      <Titulo>
        <Table2 aria-hidden="true" className="size-4" />
        Entregas por grupo
      </Titulo>
      <Tabla nombre="Entregas por grupo">
        <thead>
          <tr>
            <th scope="col" className={cn(TITULO, "sticky left-0 text-left")}>
              Grupo
            </th>
            {entregas.map(({ id, nombre, anulada }, i) => (
              <th key={id} scope="col" className={TITULO} aria-label={nombre}>
                E{i + 1}
                {anulada && "*"}
              </th>
            ))}
            <th scope="col" className={TITULO}>
              Prom.
            </th>
          </tr>
        </thead>
        <tbody>
          {grupos.map(({ id, nombre, casilleros, promedio }) => (
            <tr key={id}>
              <th
                scope="row"
                className="sticky left-0 bg-card py-1 pr-1 pl-3 text-left font-medium whitespace-nowrap"
              >
                {nombre}
              </th>
              {casilleros.map((casillero, i) => (
                <td key={entregas[i].id} className="min-w-14 p-1">
                  <Casillero {...casillero} />
                </td>
              ))}
              <td className="px-2 text-center font-bold">{notaO(promedio)}</td>
            </tr>
          ))}
        </tbody>
      </Tabla>
      <p className="mt-2 text-[13px] text-muted-foreground">
        {ORDEN_DE_VALORES.map((valor) => (
          <span key={valor} className="mr-3 inline-flex items-center gap-1">
            <span className={cn("size-3 rounded-sm", VALORES[valor].suave)} />
            {VALORES[valor].nombre}
          </span>
        ))}
        <span className="mr-3 inline-flex items-center gap-1">
          <Clock aria-hidden="true" className="size-3.5" /> sin cerrar
        </span>
        <span className="inline-flex items-center gap-1">
          <RotateCcw aria-hidden="true" className="size-3.5" /> en revisión
        </span>
      </p>
      <p className="mt-1 text-[13px] text-muted-foreground">
        {entregas
          .map(({ nombre, anulada }, i) => `E${i + 1}: ${nombre}${anulada ? " (*anulada)" : ""}`)
          .join(" · ")}
        . El promedio cuenta solo las entregas cerradas.
      </p>
    </>
  )
}

/** Una tabla que se desliza de costado dentro de su recuadro si no entra en el ancho. */
function Tabla({ nombre, children }: { nombre: string; children: ReactNode }) {
  return (
    <Card className="overflow-x-auto p-0">
      <table aria-label={nombre} className="w-full border-collapse text-sm">
        {children}
      </table>
    </Card>
  )
}

const CELDA = "flex min-h-9 items-center justify-center rounded-[7px] px-1 font-semibold"
const SIN_NOTA = {
  sin_cerrar: { nombre: "Sin cerrar", dibujo: <Clock aria-hidden="true" className="size-4" /> },
  en_revision: {
    nombre: "En revisión",
    dibujo: <RotateCcw aria-hidden="true" className="size-4" />,
  },
  anulada: { nombre: "Anulada", dibujo: <span aria-hidden="true">–</span> },
  cerrada: { nombre: "Cerrada", dibujo: null },
}

function Casillero({ estado, nota }: Resumen["grupos"][number]["casilleros"][number]) {
  if (nota)
    return (
      <span className={cn(CELDA, VALORES[nota.nivel].suave)}>
        {escribirNota(nota.valor)}
        <span className="sr-only">, {VALORES[nota.nivel].nombre}</span>
      </span>
    )
  return (
    <span className={cn(CELDA, "bg-muted text-muted-foreground")}>
      {SIN_NOTA[estado].dibujo}
      <span className="sr-only">{SIN_NOTA[estado].nombre}</span>
    </span>
  )
}

function NotasFinales({ estudiantes }: { estudiantes: EstudianteDelResumen[] }) {
  return (
    <>
      <Titulo>
        <GraduationCap aria-hidden="true" className="size-4" />
        Nota final por estudiante
      </Titulo>
      <Tabla nombre="Nota final por estudiante">
        <thead>
          <tr>
            <th scope="col" className={cn(TITULO, "text-left")}>
              Estudiante
            </th>
            {[
              ["Entr.", "Entregas"],
              ["Oral", "Oral"],
              ["Mat.", "Material"],
              ["Final", "Final"],
            ].map(([corto, nombre]) => (
              <th key={corto} scope="col" aria-label={nombre} className={TITULO}>
                {corto}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {estudiantes.map((estudiante) => (
            <tr key={estudiante.id} className="border-t border-border">
              <th scope="row" className="px-2.5 py-2 text-left font-normal">
                {estudiante.nombre}
                <span className="block text-[13px] text-muted-foreground">
                  {estudiante.grupo_nombre}
                </span>
              </th>
              <td className="px-1.5 text-center">{notaO(estudiante.entregas)}</td>
              <td className="px-1.5 text-center">{describirOral(estudiante)}</td>
              <td className="px-1.5 text-center">
                <Material valor={estudiante.material} />
              </td>
              <td className="px-1.5 py-1 text-center">
                <NotaFinal estudiante={estudiante} />
              </td>
            </tr>
          ))}
        </tbody>
      </Tabla>
      {estudiantes.some(({ oral_oculto }) => oral_oculto) && (
        <p className="mt-2 text-[13px] text-muted-foreground">
          «Cargado»: lo ves cuando pongas tu nota o se cierre la nota final.
        </p>
      )}
    </>
  )
}

function describirOral({ ausente, oral, oral_oculto }: EstudianteDelResumen) {
  if (ausente) return <abbr title="Ausente" className="no-underline">Aus.</abbr>
  return oral_oculto ? "Cargado" : notaO(oral)
}

function Material({ valor }: { valor: EstudianteDelResumen["material"] }) {
  if (valor === null) return "–"
  const { nombre, icono: Icono, suave } = VALORES[valor]
  return (
    <span className={cn("inline-flex rounded-md p-1.5", suave)}>
      <Icono aria-hidden="true" className="size-4" />
      <span className="sr-only">{nombre}</span>
    </span>
  )
}

function NotaFinal({ estudiante: { nota, nivel, cerrada } }: { estudiante: EstudianteDelResumen }) {
  if (nota === null || nivel === null)
    return <abbr title="Pendiente" className="no-underline">Pend.</abbr>
  return (
    <>
      <span className={cn(CELDA, VALORES[nivel].suave)}>
        {nota}
        <span className="sr-only">, {VALORES[nivel].nombre}</span>
      </span>
      {!cerrada && <span className="block text-xs text-muted-foreground">sin cerrar</span>}
    </>
  )
}
