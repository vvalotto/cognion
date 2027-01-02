import { useCallback, useState } from "react"
import { useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { AvisoEstudiantesEnOtra } from "@/components/AvisoEstudiantesEnOtra"
import { EstudiantesInscriptos } from "@/components/EstudiantesInscriptos"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { ApiError } from "@/lib/api-client"
import {
  cerrarComision,
  listarEstudiantesDeComision,
  obtenerComision,
  reabrirComision,
  EstudiantesEnOtraComisionError,
  type EstudianteEnOtraComision,
  TrabajoEnCursoError,
} from "@/lib/identidad-comisiones-api"
import {
  listarSesionesEnVivo,
  type EstadoSesionEnVivo,
} from "@/lib/sesion-en-vivo-api"
import { useConsulta } from "@/lib/use-consulta"
import { useSenalDeEnvio } from "@/lib/use-senal-de-envio"

import { AvisoDePendientes } from "./AvisoDePendientes"
import { ParametrosDeCalculoComision } from "./ParametrosDeCalculoComision"
import { ResultadoFinalComision } from "./ResultadoFinalComision"

const ETIQUETA_ESTADO_SESION: Record<EstadoSesionEnVivo, string> = {
  en_espera: "En espera",
  en_curso: "En curso",
  finalizada: "Finalizada",
  cancelada: "Cancelada",
}

const VARIANTE_ESTADO_SESION: Record<EstadoSesionEnVivo, "estado-en-espera" | "estado-en-curso" | "estado-cerrada"> = {
  en_espera: "estado-en-espera",
  en_curso: "estado-en-curso",
  finalizada: "estado-cerrada",
  cancelada: "estado-cerrada",
}

/**
 * Detalle de Comisión — vista Docente (§3.4 `wireframes-portal-entrada.md`). Consume
 * `GET /comisiones/{id}` (`US-ADJ-25`): sesiones en vivo, estudiantes inscriptos y cierre o reapertura.
 * Desde `US-13.3.4` ya no hay link de invitación: el estudiante se anota desde «Mis materias».
 */
export function ComisionDetalleDocente() {
  const { comisionId } = useParams<{ comisionId: string }>()
  const navigate = useNavigate()

  const { datos: comision, actualizar: actualizarComision } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (comisionId ? obtenerComision(comisionId, signal) : null),
      [comisionId],
    ),
  )
  const { datos: estudiantes, recargar: recargarEstudiantes } = useConsulta(
    useCallback(
      (signal: AbortSignal) =>
        comisionId ? listarEstudiantesDeComision(comisionId, signal) : null,
      [comisionId],
    ),
  )
  const { datos: sesiones } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (comisionId ? listarSesionesEnVivo(comisionId, signal) : null),
      [comisionId],
    ),
  )
  const sesionesActivas = sesiones?.filter((s) => s.estado !== "finalizada") ?? null
  const [confirmando, setConfirmando] = useState<"cerrar" | "reabrir" | null>(null)
  const [cambiandoEstado, setCambiandoEstado] = useState(false)
  const [errorEstado, setErrorEstado] = useState<string | null>(null)
  const [trabajoEnCurso, setTrabajoEnCurso] = useState<TrabajoEnCursoError | null>(null)
  const [aviso, setAviso] = useState<string | null>(null)
  const [enOtra, setEnOtra] = useState<EstudianteEnOtraComision[] | null>(null)

  const senalDeEnvio = useSenalDeEnvio(comisionId)

  async function handleCambiarEstado() {
    if (!comisionId || !confirmando || cambiandoEstado) return
    const accion = confirmando
    setErrorEstado(null)
    setTrabajoEnCurso(null)
    setEnOtra(null)
    setAviso(null)
    setCambiandoEstado(true)
    const senal = senalDeEnvio()
    try {
      actualizarComision(
        accion === "cerrar"
          ? await cerrarComision(comisionId, senal)
          : await reabrirComision(comisionId, senal),
      )
      setAviso(
        accion === "cerrar"
          ? "La comisión se cerró."
          : "La comisión se reabrió. Los estudiantes pueden iniciar actividades otra vez.",
      )
    } catch (err) {
      if (senal?.aborted) return
      if (err instanceof TrabajoEnCursoError) {
        setTrabajoEnCurso(err)
      } else if (err instanceof EstudiantesEnOtraComisionError) {
        setEnOtra(err.estudiantes)
      } else if (err instanceof ApiError && err.status === 403) {
        setErrorEstado("No estás asignado a esta comisión: no podés cerrarla ni reabrirla.")
      } else if (err instanceof ApiError && (err.status === 409 || err.status === 422)) {
        setErrorEstado(err.message)
      } else {
        throw err
      }
    } finally {
      setCambiandoEstado(false)
      setConfirmando(null)
    }
  }

  return (
    <div>
      <Breadcrumb
        items={[
          { label: "Mis materias", to: "/actividad-evaluativa/materias" },
          { label: "Comisiones" },
          { label: comision?.horario ?? "…" },
        ]}
      />
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <h1 className="text-lg font-semibold">{comision?.horario ?? "Cargando…"}</h1>
          {comision?.cerrada && <Badge variant="estado-cerrada">Cerrada</Badge>}
        </div>
        <div className="flex gap-2">
          <Button
            type="button"
            disabled={comision?.cerrada}
            title={comision?.cerrada ? "La comisión está cerrada" : undefined}
            onClick={() => navigate(`/sesiones-en-vivo/comisiones/${comisionId}/nueva`)}
          >
            + Nueva sesión en vivo
          </Button>
          <Button variant="outline" onClick={() => navigate(-1)}>
            ‹ Volver
          </Button>
        </div>
      </div>

      {aviso && (
        <div
          role="status"
          className="mt-4 rounded-lg border border-border bg-muted px-3 py-2 text-sm"
        >
          {aviso}
        </div>
      )}
      {errorEstado && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          {errorEstado}
        </div>
      )}
      {enOtra && (
        <AvisoEstudiantesEnOtra titulo="No se puede reabrir la comisión." estudiantes={enOtra} />
      )}
      {trabajoEnCurso && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          <strong>No se puede cerrar la comisión todavía.</strong> Hay trabajo en curso:
          <ul className="mt-1 list-disc pl-5">
            {trabajoEnCurso.evaluaciones > 0 && (
              <li>
                <strong>{trabajoEnCurso.evaluaciones}</strong>{" "}
                {trabajoEnCurso.evaluaciones === 1 ? "evaluación" : "evaluaciones"} en curso o
                suspendidas (terminan cuando el estudiante las finaliza o vence su actividad).
              </li>
            )}
            {trabajoEnCurso.sesiones > 0 && (
              <li>
                <strong>{trabajoEnCurso.sesiones}</strong>{" "}
                {trabajoEnCurso.sesiones === 1 ? "sesión en vivo" : "sesiones en vivo"} en espera
                o en curso: finalizala o cancelala desde la sección de sesiones.
              </li>
            )}
            {trabajoEnCurso.actividades > 0 && (
              <li>
                <strong>{trabajoEnCurso.actividades}</strong>{" "}
                {trabajoEnCurso.actividades === 1 ? "actividad" : "actividades"} abiertas o
                programadas: esperá a que terminen, cerralas o eliminalas (si nadie las inició)
                desde la lista de actividades.
              </li>
            )}
          </ul>
        </div>
      )}

      {comision && (
        <Card className="mt-4 p-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-sm font-semibold">
                {comision.cerrada ? "Comisión cerrada" : "Estado de la comisión"}{" "}
                <Badge
                  variant={
                    !comision.activa || comision.cerrada ? "estado-cerrada" : "estado-en-curso"
                  }
                >
                  {!comision.activa ? "Deshabilitada" : comision.cerrada ? "Cerrada" : "Abierta"}
                </Badge>
              </h2>
              <p className="mt-1 text-xs text-muted-foreground">
                {!comision.activa
                  ? "La deshabilitó el administrador: no admite actividades ni bajas de estudiantes."
                  : comision.cerrada
                  ? `Cerrada por ${comision.cerradaPorNombre ?? "un docente"} el ${
                      comision.cerradaEn ? new Date(comision.cerradaEn).toLocaleString() : "—"
                    }. Los estudiantes siguen viendo sus resultados.`
                  : comision.reabiertaEn
                    ? `Reabierta por ${comision.reabiertaPorNombre ?? "un docente"} el ${new Date(
                        comision.reabiertaEn,
                      ).toLocaleString()}.`
                    : "Cerrala cuando tus estudiantes terminaron de cursar. Después no se podrán crear ni iniciar actividades."}
              </p>
            </div>
            {comision.activa &&
              (comision.cerrada ? (
                <Button type="button" variant="outline" onClick={() => setConfirmando("reabrir")}>
                  Reabrir comisión
                </Button>
              ) : (
                <Button
                  type="button"
                  variant="outline"
                  className="border-destructive text-destructive hover:bg-destructive/10 hover:text-destructive"
                  onClick={() => setConfirmando("cerrar")}
                >
                  Cerrar comisión
                </Button>
              ))}
          </div>
        </Card>
      )}

      {comision && comision.activa && !comision.cerrada && comisionId && (
        <ParametrosDeCalculoComision comisionId={comisionId} />
      )}

      {comision?.cerrada && comisionId && (
        <ResultadoFinalComision key={comision.cerradaEn ?? "cerrada"} comisionId={comisionId} />
      )}

      {confirmando === "cerrar" && comision && (
        <ConfirmarModal
          titulo={`¿Cerrar la comisión ${comision.horario}?`}
          etiquetaConfirmar="Cerrar comisión"
          variante="peligro"
          ocupado={cambiandoEstado}
          onConfirmar={() => void handleCambiarEstado()}
          onCancelar={() => setConfirmando(null)}
        >
          {comisionId && <AvisoDePendientes comisionId={comisionId} />}
          <p>Al cerrarla:</p>
          <ul className="my-2 list-disc pl-5">
            <li>no se podrán crear actividades ni sesiones en vivo para ella;</li>
            <li>sus estudiantes no podrán iniciar evaluaciones ni unirse a sesiones;</li>
            <li>no recibirán avisos de actividades nuevas.</li>
          </ul>
          <p className="text-xs text-muted-foreground">
            Los estudiantes siguen viendo sus resultados. Podés reabrirla después.
          </p>
        </ConfirmarModal>
      )}
      {confirmando === "reabrir" && comision && (
        <ConfirmarModal
          titulo={`¿Reabrir la comisión ${comision.horario}?`}
          etiquetaConfirmar="Reabrir comisión"
          ocupado={cambiandoEstado}
          onConfirmar={() => void handleCambiarEstado()}
          onCancelar={() => setConfirmando(null)}
        >
          <p>
            Los estudiantes podrán iniciar actividades y unirse a sesiones otra vez. Queda
            registrado quién la reabrió y cuándo.
          </p>
        </ConfirmarModal>
      )}

      {sesionesActivas !== null && sesionesActivas.length > 0 && (
        <Card className="mt-4 p-4">
          <h2 className="text-sm font-semibold">Sesiones en vivo</h2>
          <div className="mt-2 flex flex-col gap-2">
            {sesionesActivas.map((sesion) => (
              <div
                key={sesion.id}
                className="flex items-center justify-between rounded-lg border border-border px-3 py-2"
              >
                <div className="flex items-center gap-3">
                  <Badge variant={VARIANTE_ESTADO_SESION[sesion.estado]}>
                    {ETIQUETA_ESTADO_SESION[sesion.estado]}
                  </Badge>
                  <span className="text-sm">
                    {sesion.cantidadPreguntas} preguntas —{" "}
                    {new Date(sesion.creadaEn).toLocaleString()}
                  </span>
                </div>
                <div className="flex gap-2">
                  {sesion.estado !== "cancelada" && (
                    <Button
                      type="button"
                      variant="outline"
                      onClick={() =>
                        navigate(
                          sesion.estado === "en_curso"
                            ? `/sesiones-en-vivo/${sesion.id}/proyeccion`
                            : `/sesiones-en-vivo/${sesion.id}/sala`,
                        )
                      }
                    >
                      Continuar
                    </Button>
                  )}
                  {sesion.estado !== "en_curso" && (
                    <Button
                      type="button"
                      variant="outline"
                      className="border-destructive text-destructive hover:bg-destructive/10 hover:text-destructive"
                      onClick={() => navigate(`/sesiones-en-vivo/${sesion.id}/eliminar`)}
                    >
                      Eliminar
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {comisionId && (
        <EstudiantesInscriptos
          key={comisionId}
          comisionId={comisionId}
          estudiantes={estudiantes}
          admiteBajas={comision !== null && comision.activa && !comision.cerrada}
          onCambio={recargarEstudiantes}
        />
      )}
    </div>
  )
}
