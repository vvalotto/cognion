import { ArrowRightLeft, ClipboardCheck, Info, Lock, Plus, Users } from "lucide-react"
import { useCallback, useId, useState } from "react"
import { useLocation, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Select } from "@/components/ui/select"
import {
  asignarDocentes,
  cambiarDeGrupo,
  quitarCambioDeDocentes,
  sumarEstudiantes,
  type Grupo,
  type Grupos,
  type Persona,
} from "@/lib/grupos-api"
import type { Entrega } from "@/lib/trabajos-practicos-api"
import { useAccion } from "@/lib/use-accion"

import { ElegirVariosModal } from "./ElegirVariosModal"
import { enLista } from "./nombres"
import {
  Aviso,
  AvisoDeError,
  BOTON_DE_BLOQUE,
  CAMPO,
  Iniciales,
  MenuDelTrabajo,
  Titulo,
} from "./piezas"
import { rutaDeGrupos } from "./rutas"
import { useGrupos } from "./use-grupos"

interface ParteProps {
  grupo: Grupo
  grupos: Grupos
  editable: boolean
  /** Muestra lo que devolvió el servidor y dice qué pasó. */
  onCambio: (grupos: Grupos, aviso: string) => void
}

/** «Un grupo»: integrantes, docentes que lo evalúan y cambios en una sola entrega (`RF-28`, `RF-29`). */
export function GrupoTrabajoPractico() {
  const { trabajoId, comisionId, grupoId } = useParams<{
    trabajoId: string
    comisionId: string
    grupoId: string
  }>()
  const avisoInicial = (useLocation().state as { aviso?: string } | null)?.aviso ?? null
  const [aviso, setAviso] = useState(avisoInicial)
  const { trabajo, grupos, actualizar, abierta, anuladas, fallo } = useGrupos(trabajoId, comisionId)
  if (!trabajoId || !comisionId) return null
  const grupo = grupos?.grupos.find(({ id }) => id === grupoId)
  const partes = grupo &&
    grupos && {
      grupo,
      grupos,
      editable: abierta,
      onCambio: (nuevos: Grupos, mensaje: string) => {
        actualizar(nuevos)
        setAviso(mensaje)
      },
    }

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: `/trabajos-practicos?comision=${comisionId}` },
          { label: "Grupos", to: rutaDeGrupos(trabajoId, comisionId) },
          { label: grupo?.nombre ?? "Grupo" },
        ]}
      />
      <MenuDelTrabajo trabajoId={trabajoId} comisionId={comisionId} actual="grupos" />
      {fallo && <AvisoDeError mensaje="No se pudo cargar el grupo." />}
      {!fallo && !(trabajo && grupos) && <p className="text-sm text-muted-foreground">Cargando…</p>}
      {grupos && !grupo && <AvisoDeError mensaje="Ese grupo no existe en esta comisión." />}
      {trabajo && partes && (
        <>
          <h1 className="text-[21px] font-semibold">{partes.grupo.nombre}</h1>
          {aviso && (
            <Aviso tono="verde" role="status">
              {aviso}
            </Aviso>
          )}
          {!abierta && (
            <Aviso tono="gris" icono={Lock}>
              La comisión está cerrada: el grupo queda solo para consultar.
            </Aviso>
          )}
          <Integrantes {...partes} />
          <Docentes {...partes} />
          <CambiosPorEntrega
            {...partes}
            entregas={trabajo.entregas}
            vigentes={trabajo.entregas.filter(({ id }) => !anuladas.includes(id))}
          />
        </>
      )}
    </div>
  )
}

function Integrantes({ grupo, grupos, editable, onCambio }: ParteProps) {
  const [dialogo, setDialogo] = useState<"sumar" | Persona | null>(null)
  const { ejecutar, ocupado, error, limpiarError } = useAccion()
  const cerrar = useCallback(() => {
    setDialogo(null)
    limpiarError()
  }, [limpiarError])
  const puedeSumar = editable && !grupos.evaluacion_empezada && grupos.sin_grupo.length > 0

  function sumar(ids: string[]) {
    const nuevos = enLista(grupos.sin_grupo.filter(({ id }) => ids.includes(id)))
    void ejecutar(
      (signal) => sumarEstudiantes(grupo.id, ids, signal),
      (resultado) => {
        onCambio(resultado, `${nuevos} ${ids.length > 1 ? "se sumaron" : "se sumó"} a ${grupo.nombre}.`)
        cerrar()
      },
    )
  }

  function cambiar(persona: Persona, destino: Grupo) {
    void ejecutar(
      (signal) => cambiarDeGrupo(grupo.id, persona.id, destino.id, signal),
      (resultado) => {
        onCambio(resultado, `${persona.nombre} pasó a ${destino.nombre}.`)
        cerrar()
      },
    )
  }

  return (
    <>
      <Titulo>
        <Users aria-hidden="true" className="size-4" />
        Integrantes
      </Titulo>
      {grupo.integrantes.length === 0 && (
        <Aviso tono="gris" icono={Info}>
          Ninguno de sus integrantes sigue en la comisión.
        </Aviso>
      )}
      <ul className="flex flex-col gap-2.5">
        {grupo.integrantes.map((persona) => (
          <li key={persona.id}>
            <Card className="flex items-center gap-2.5 p-3.5">
              <Iniciales nombre={persona.nombre} />
              <b className="min-w-0 flex-1 font-semibold">{persona.nombre}</b>
              {editable && (
                <Button
                  type="button"
                  variant="outline"
                  className="h-11 px-3.5"
                  aria-label={`Cambiar a ${persona.nombre} de grupo`}
                  onClick={() => setDialogo(persona)}
                >
                  <ArrowRightLeft aria-hidden="true" />
                  Cambiar
                </Button>
              )}
            </Card>
          </li>
        ))}
      </ul>
      {puedeSumar && (
        <Button
          type="button"
          variant="outline"
          className={BOTON_DE_BLOQUE}
          onClick={() => setDialogo("sumar")}
        >
          <Plus aria-hidden="true" />
          Sumar estudiantes
        </Button>
      )}
      {dialogo === "sumar" && (
        <ElegirVariosModal
          titulo={`Sumar estudiantes a ${grupo.nombre}`}
          explicacion="Aparecen los estudiantes de la comisión que no tienen grupo."
          personas={grupos.sin_grupo}
          etiquetaConfirmar="Sumar"
          ocupado={ocupado}
          error={error}
          onElegir={sumar}
          onCancelar={cerrar}
        />
      )}
      {dialogo !== null && dialogo !== "sumar" && (
        <CambiarDeGrupo
          persona={dialogo}
          unico={grupo.integrantes.length === 1}
          destinos={grupos.grupos.filter(({ id }) => id !== grupo.id)}
          ocupado={ocupado}
          error={error}
          onCambiar={(destino) => cambiar(dialogo, destino)}
          onCancelar={cerrar}
        />
      )}
    </>
  )
}

function CambiarDeGrupo({
  persona,
  unico,
  destinos,
  ocupado,
  error,
  onCambiar,
  onCancelar,
}: {
  persona: Persona
  unico: boolean
  destinos: Grupo[]
  ocupado: boolean
  error: string | null
  onCambiar: (destino: Grupo) => void
  onCancelar: () => void
}) {
  const campo = useId()
  const [elegido, setElegido] = useState("")
  const destino = destinos.find(({ id }) => id === elegido)
  const impedimento = unico
    ? "Un grupo tiene que tener al menos un estudiante."
    : destinos.length === 0
      ? "Todavía no hay otro grupo al que pasarlo."
      : null

  return (
    <ConfirmarModal
      titulo={unico ? "Es el único integrante" : `Cambiar a ${persona.nombre} de grupo`}
      etiquetaConfirmar="Cambiar de grupo"
      soloAviso={impedimento !== null}
      ocupado={ocupado}
      confirmarDeshabilitado={!destino}
      botonesGrandes
      onConfirmar={() => destino && onCambiar(destino)}
      onCancelar={onCancelar}
    >
      {impedimento ? (
        <p>{impedimento}</p>
      ) : (
        <>
          <label htmlFor={campo} className="mb-1.5 block">
            Grupo nuevo
          </label>
          <Select
            id={campo}
            className={CAMPO}
            value={elegido}
            onChange={(e) => setElegido(e.target.value)}
          >
            <option value="">Elegí un grupo</option>
            {destinos.map(({ id, nombre }) => (
              <option key={id} value={id}>
                {nombre}
              </option>
            ))}
          </Select>
          <p className="mt-2.5">
            Conserva las notas que ya tuvo. Las próximas entregas las hace con el grupo nuevo.
          </p>
        </>
      )}
      <AvisoDeError mensaje={error} />
    </ConfirmarModal>
  )
}

function Docentes({ grupo, grupos, editable, onCambio }: ParteProps) {
  const { ejecutar, ocupado, error } = useAccion()
  const asignados = grupo.docentes.map(({ id }) => id)

  function marcar(docenteId: string, si: boolean) {
    const nuevos = si ? [...asignados, docenteId] : asignados.filter((id) => id !== docenteId)
    void ejecutar(
      (signal) => asignarDocentes(grupo.id, nuevos, null, signal),
      (resultado) => onCambio(resultado, "Docentes actualizados."),
    )
  }

  return (
    <>
      <Titulo>
        <ClipboardCheck aria-hidden="true" className="size-4" />
        Docentes que lo evalúan
      </Titulo>
      <Card className="p-3.5">
        <fieldset disabled={!editable || ocupado}>
          <legend className="sr-only">Docentes que lo evalúan</legend>
          {grupos.docentes.map(({ id, nombre }) => (
            <label key={id} className="flex min-h-11 cursor-pointer items-center gap-2.5 text-[15px]">
              <input
                type="checkbox"
                className="size-[22px] flex-none accent-primary"
                checked={asignados.includes(id)}
                onChange={(e) => marcar(id, e.target.checked)}
              />
              <Iniciales nombre={nombre} docente />
              {nombre}
            </label>
          ))}
        </fieldset>
      </Card>
      <p className="mt-2 text-[13px] text-muted-foreground">
        {asignados.length === 0 ? "Todavía no tiene docentes asignados." : "Vale para todas las entregas."}
      </p>
      <AvisoDeError mensaje={error} />
    </>
  )
}

function CambiosPorEntrega({
  grupo,
  grupos,
  editable,
  onCambio,
  entregas,
  vigentes,
}: ParteProps & { entregas: Entrega[]; vigentes: Entrega[] }) {
  const campo = useId()
  const [abierto, setAbierto] = useState(false)
  const [entregaId, setEntregaId] = useState("")
  const { ejecutar, ocupado, error, limpiarError } = useAccion()
  const cerrar = useCallback(() => {
    setAbierto(false)
    setEntregaId("")
    limpiarError()
  }, [limpiarError])
  const nombreDe = (id: string) => entregas.find((entrega) => entrega.id === id)?.nombre ?? ""
  const puedeCambiar = editable && vigentes.length > 0
  if (grupo.cambios_por_entrega.length === 0 && !puedeCambiar) return null

  return (
    <>
      <Titulo>Cambio en una sola entrega</Titulo>
      <ul className="flex flex-col gap-2.5">
        {grupo.cambios_por_entrega.map(({ entrega_id, docentes }) => (
          <li key={entrega_id}>
            <Card className="flex items-center justify-between gap-2.5 p-3.5">
              <span className="min-w-0">
                <b className="font-semibold">{nombreDe(entrega_id)}</b>
                <span className="block text-[13px] text-muted-foreground">
                  Evalúan: {enLista(docentes) || "nadie que siga en la comisión"}
                </span>
              </span>
              {editable && (
                <Button
                  type="button"
                  variant="outline"
                  className="h-11 px-3.5"
                  disabled={ocupado}
                  aria-label={`Quitar el cambio de ${nombreDe(entrega_id)}`}
                  onClick={() =>
                    void ejecutar(
                      (signal) => quitarCambioDeDocentes(grupo.id, entrega_id, signal),
                      (resultado) =>
                        onCambio(
                          resultado,
                          `«${nombreDe(entrega_id)}» la evalúan otra vez los docentes del grupo.`,
                        ),
                    )
                  }
                >
                  Quitar
                </Button>
              )}
            </Card>
          </li>
        ))}
      </ul>
      {puedeCambiar && (
        <Button
          type="button"
          variant="outline"
          className={BOTON_DE_BLOQUE}
          onClick={() => {
            limpiarError()
            setAbierto(true)
          }}
        >
          <ArrowRightLeft aria-hidden="true" />
          Cambiar docentes en una entrega
        </Button>
      )}
      {!abierto && <AvisoDeError mensaje={error} />}
      {abierto && (
        <ElegirVariosModal
          titulo="Docentes en una entrega"
          explicacion="Quiénes la evalúan:"
          antes={
            <div className="mb-3">
              <label htmlFor={campo} className="mb-1.5 block">
                Entrega
              </label>
              <Select
                id={campo}
                className={CAMPO}
                value={entregaId}
                onChange={(e) => setEntregaId(e.target.value)}
              >
                <option value="">Elegí una entrega</option>
                {vigentes.map(({ id, nombre }) => (
                  <option key={id} value={id}>
                    {nombre}
                  </option>
                ))}
              </Select>
            </div>
          }
          falta={entregaId === ""}
          personas={grupos.docentes}
          elegidasAlAbrir={grupo.docentes.map(({ id }) => id)}
          etiquetaConfirmar="Guardar"
          ocupado={ocupado}
          error={error}
          onElegir={(ids) =>
            void ejecutar(
              (signal) => asignarDocentes(grupo.id, ids, entregaId, signal),
              (resultado) => {
                onCambio(resultado, `Docentes de «${nombreDe(entregaId)}» actualizados.`)
                cerrar()
              },
            )
          }
          onCancelar={cerrar}
        />
      )}
    </>
  )
}
