import { Ban, Check, ListChecks, Lock, Plus, Trash2 } from "lucide-react"
import { useCallback, useRef, useState } from "react"
import { useNavigate, useParams } from "react-router"

import { Breadcrumb } from "@/components/Breadcrumb"
import { ConfirmarModal } from "@/components/ConfirmarModal"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  anularEntrega,
  guardarEntrega,
  obtenerTrabajo,
  type Entrega,
  type TrabajoPractico,
} from "@/lib/trabajos-practicos-api"
import { useAccion } from "@/lib/use-accion"
import { useConsulta } from "@/lib/use-consulta"
import { cn } from "@/lib/utils"

import {
  AreaDeTexto,
  Aviso,
  AvisoDeError,
  BOTON_DE_BLOQUE,
  CAMPO,
  MenuDelTrabajo,
  PELIGRO,
  Redondel,
} from "./piezas"
import { rutaDeRubricas } from "./rutas"

/** Una entrega del trabajo práctico, nueva o existente: nombre, consigna y rúbrica (`RF-27`). */
export function EntregaTrabajoPractico() {
  const { trabajoId, comisionId, entregaId } = useParams<{
    trabajoId: string
    comisionId: string
    entregaId: string
  }>()
  const { datos: trabajo, error } = useConsulta(
    useCallback(
      (signal: AbortSignal) => (trabajoId ? obtenerTrabajo(trabajoId, signal) : null),
      [trabajoId],
    ),
  )
  if (!trabajoId || !comisionId) return null
  const nueva = entregaId === undefined
  const entrega = trabajo?.entregas.find((una) => una.id === entregaId) ?? null
  const titulo = nueva ? "Nueva entrega" : (entrega?.nombre ?? "…")

  return (
    <div>
      <Breadcrumb
        grande
        items={[
          { label: "Trabajos prácticos", to: `/trabajos-practicos?comision=${comisionId}` },
          { label: "Rúbricas", to: rutaDeRubricas(trabajoId, comisionId) },
          { label: titulo },
        ]}
      />
      <MenuDelTrabajo trabajoId={trabajoId} comisionId={comisionId} actual="rubricas" />
      <h1 className="text-[21px] font-semibold">{titulo}</h1>
      {error !== null && <AvisoDeError mensaje="No se pudo cargar el trabajo práctico." />}
      {trabajo === null && error === null && (
        <p className="text-sm text-muted-foreground">Cargando…</p>
      )}
      {trabajo && !nueva && !entrega && <AvisoDeError mensaje="Esta entrega no existe." />}
      {trabajo && (nueva || entrega) && (
        <>
          <Formulario
            key={entregaId ?? "nueva"}
            trabajo={trabajo}
            comisionId={comisionId}
            entrega={entrega}
          />
          {entrega && <Anulacion trabajo={trabajo} comisionId={comisionId} entrega={entrega} />}
        </>
      )}
    </div>
  )
}

interface CriterioEnEdicion {
  clave: number
  texto: string
}

function Formulario({
  trabajo,
  comisionId,
  entrega,
}: {
  trabajo: TrabajoPractico
  comisionId: string
  entrega: Entrega | null
}) {
  const navigate = useNavigate()
  const proximaClave = useRef(entrega?.criterios.length ?? 1)
  const [nombre, setNombre] = useState(entrega?.nombre ?? "")
  const [consigna, setConsigna] = useState(entrega?.consigna ?? "")
  const [criterios, setCriterios] = useState<CriterioEnEdicion[]>(
    () => entrega?.criterios.map(({ texto }, clave) => ({ clave, texto })) ?? [{ clave: 0, texto: "" }],
  )
  const [incompleta, setIncompleta] = useState(false)
  const { ejecutar, ocupado, error } = useAccion()
  const fija = entrega?.rubrica_fija ?? false
  const editable = !fija && trabajo.aplicaciones.some((aplicacion) => aplicacion.abierta)

  function guardar() {
    const textos = criterios.map(({ texto }) => texto.trim()).filter(Boolean)
    const falta = !nombre.trim() || textos.length === 0
    setIncompleta(falta)
    if (falta) return
    void ejecutar(
      (signal) =>
        guardarEntrega(trabajo.id, entrega?.id ?? null, { nombre, consigna, criterios: textos }, signal),
      () =>
        navigate(rutaDeRubricas(trabajo.id, comisionId), { state: { aviso: "Entrega guardada." } }),
    )
  }

  return (
    <form
      onSubmit={(evento) => {
        evento.preventDefault()
        guardar()
      }}
    >
      {fija && (
        <Aviso icono={Lock}>
          La rúbrica quedó fija: un docente ya confirmó una evaluación con ella. Es la misma para todas
          las comisiones.
        </Aviso>
      )}
      {!fija && !editable && (
        <Aviso tono="gris" icono={Lock}>
          Sus comisiones están cerradas: el trabajo práctico queda solo para consultar.
        </Aviso>
      )}
      <div className="mt-3 flex flex-col gap-1.5">
        <Label htmlFor="entrega-nombre">Nombre</Label>
        <Input
          id="entrega-nombre"
          className={CAMPO}
          maxLength={200}
          disabled={!editable}
          value={nombre}
          onChange={(e) => setNombre(e.target.value)}
        />
      </div>
      <div className="mt-3 flex flex-col gap-1.5">
        <Label htmlFor="entrega-consigna">Consigna</Label>
        <AreaDeTexto
          id="entrega-consigna"
          maxLength={2000}
          disabled={!editable}
          value={consigna}
          onChange={(e) => setConsigna(e.target.value)}
        />
      </div>

      <h2 className="mt-6 flex items-center gap-1.5 text-[15px] font-semibold">
        <ListChecks aria-hidden="true" className="size-5" />
        Criterios de la rúbrica
      </h2>
      <p className="mt-1 mb-2.5 text-[13px] text-muted-foreground">
        Todos pesan lo mismo. Cada uno se evalúa Insuficiente, Alcanzado o Superado.
      </p>
      <ol className="flex flex-col gap-2.5">
        {criterios.map(({ clave, texto }, indice) => (
          <li key={clave}>
            <Card className="flex items-center gap-3 p-3.5">
              <Redondel className="size-[26px] text-[13px]">{indice + 1}</Redondel>
              {editable ? (
                <AreaDeTexto
                  className="flex-1"
                  aria-label={`Criterio ${indice + 1}`}
                  placeholder={`Criterio ${indice + 1}`}
                  maxLength={500}
                  value={texto}
                  onChange={(e) =>
                    setCriterios((previos) =>
                      previos.map((c) => (c.clave === clave ? { clave, texto: e.target.value } : c)),
                    )
                  }
                />
              ) : (
                <span className="min-w-0 flex-1">{texto}</span>
              )}
              {editable && criterios.length > 1 && (
                <Button
                  type="button"
                  variant="outline"
                  className="size-11"
                  aria-label={`Quitar el criterio ${indice + 1}`}
                  onClick={() => setCriterios((previos) => previos.filter((c) => c.clave !== clave))}
                >
                  <Trash2 aria-hidden="true" />
                </Button>
              )}
            </Card>
          </li>
        ))}
      </ol>
      {editable && (
        <>
          <Button
            type="button"
            variant="outline"
            className={BOTON_DE_BLOQUE}
            onClick={() =>
              setCriterios((previos) => [...previos, { clave: proximaClave.current++, texto: "" }])
            }
          >
            <Plus aria-hidden="true" />
            Agregar un criterio
          </Button>
          <AvisoDeError
            mensaje={
              incompleta
                ? "Falta completar: La entrega necesita un nombre y al menos un criterio."
                : error
            }
          />
          <Button type="submit" className={BOTON_DE_BLOQUE} disabled={ocupado}>
            <Check aria-hidden="true" />
            Guardar
          </Button>
        </>
      )}
    </form>
  )
}

/** Anular la entrega en la comisión desde la que se mira; en las demás sigue vigente. */
function Anulacion({
  trabajo,
  comisionId,
  entrega,
}: {
  trabajo: TrabajoPractico
  comisionId: string
  entrega: Entrega
}) {
  const navigate = useNavigate()
  const [confirmando, setConfirmando] = useState(false)
  const { ejecutar, ocupado, error, limpiarError } = useAccion()
  const cerrar = useCallback(() => {
    setConfirmando(false)
    limpiarError()
  }, [limpiarError])
  const aplicacion = trabajo.aplicaciones.find((una) => una.comision_id === comisionId)
  if (!aplicacion) return null
  if (aplicacion.entregas_anuladas.includes(entrega.id)) {
    return (
      <Aviso tono="gris" icono={Ban}>
        Anulada en {aplicacion.horario}.
      </Aviso>
    )
  }
  if (!aplicacion.abierta) return null

  return (
    <>
      <h2 className="mt-6 text-[15px] font-semibold">Si no se va a hacer</h2>
      <Button
        type="button"
        variant="outline"
        className={cn(BOTON_DE_BLOQUE, PELIGRO)}
        onClick={() => setConfirmando(true)}
      >
        <Ban aria-hidden="true" />
        Anular en esta comisión
      </Button>
      {confirmando && (
        <ConfirmarModal
          titulo={`¿Anular «${entrega.nombre}» en ${aplicacion.horario}?`}
          etiquetaConfirmar="Anular entrega"
          variante="peligro"
          ocupado={ocupado}
          botonesGrandes
          onConfirmar={() =>
            void ejecutar(
              (signal) => anularEntrega(trabajo.id, comisionId, entrega.id, signal),
              () =>
                navigate(rutaDeRubricas(trabajo.id, comisionId), {
                  state: { aviso: `«${entrega.nombre}» quedó anulada en ${aplicacion.horario}.` },
                }),
            )
          }
          onCancelar={cerrar}
        >
          <p>
            Deja de contar para la nota de esta comisión.{" "}
            <strong>Lo que ya se evaluó no se borra</strong>, y en las demás comisiones no cambia nada.
          </p>
          <Aviso>
            <strong>No se puede deshacer.</strong>
          </Aviso>
          <AvisoDeError mensaje={error} />
        </ConfirmarModal>
      )}
    </>
  )
}
