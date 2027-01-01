import { vi } from "vitest"

import type { TrabajoPractico } from "@/lib/trabajos-practicos-api"

type Respuesta = { status: number; body: unknown }
type Manejador = (pedido: { ruta: string; body: unknown }) => unknown

export const error = (status: number, detail: unknown): Respuesta => ({ status, body: { detail } })
const esRespuesta = (valor: unknown): valor is Respuesta =>
  typeof valor === "object" && valor !== null && "status" in valor && "body" in valor

/**
 * `fetch` de prueba que responde por método y ruta («GET /materias»), sin depender del orden de los pedidos.
 * Un pedido sin manejador rompe el test. Devuelve los pedidos que no son de lectura.
 */
export function servidorDePrueba(manejadores: Record<string, unknown>) {
  const escrituras: { clave: string; body: unknown }[] = []
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: string, init?: RequestInit) => {
      const ruta = new URL(input, "http://prueba").pathname + new URL(input, "http://prueba").search
      const clave = `${init?.method ?? "GET"} ${ruta.replace(/^\/api(?=\/)/, "")}`
      const body: unknown = typeof init?.body === "string" ? JSON.parse(init.body) : undefined
      if (!(clave in manejadores)) throw new Error(`Pedido inesperado: ${clave}`)
      if (!clave.startsWith("GET")) escrituras.push({ clave, body })
      const manejador = manejadores[clave]
      const valor =
        typeof manejador === "function" ? (manejador as Manejador)({ ruta, body }) : manejador
      const { status, body: cuerpo } = esRespuesta(valor) ? valor : { status: 200, body: valor }
      return new Response(JSON.stringify(cuerpo), {
        status,
        headers: { "Content-Type": "application/json" },
      })
    }),
  )
  return escrituras
}

export const MATERIAS = [
  { id: "m1", nombre: "Gestión de Proyectos", banco_id: "b1", cantidad_preguntas_activas: 0, activa: true },
]

export const comision = (id: string, horario: string, cerrada = false) => ({
  id,
  horario,
  docentes_asignados: ["d1"],
  activa: true,
  cerrada,
})

export const COMISIONES = [comision("c1", "Jueves 16:00"), comision("c2", "Lunes 18:00")]

export function trabajo(cambios: Partial<TrabajoPractico> = {}): TrabajoPractico {
  return {
    id: "t1",
    materia_id: "m1",
    materia_nombre: "Gestión de Proyectos",
    nombre: "TP integrador",
    pesos: { entregas: 70, oral: 20, material: 10 },
    entregas: [
      {
        id: "e1",
        nombre: "Acta de constitución",
        consigna: "Redactar el acta",
        rubrica_fija: true,
        criterios: [
          { id: "k1", texto: "Objetivos claros" },
          { id: "k2", texto: "Interesados" },
        ],
      },
      {
        id: "e2",
        nombre: "Cronograma",
        consigna: "",
        rubrica_fija: false,
        criterios: [{ id: "k3", texto: "Camino crítico" }],
      },
      {
        id: "e3",
        nombre: "Riesgos",
        consigna: "",
        rubrica_fija: false,
        criterios: [{ id: "k4", texto: "Matriz" }],
      },
    ],
    aplicaciones: [
      { comision_id: "c1", horario: "Jueves 16:00", abierta: true, entregas_anuladas: ["e3"] },
    ],
    ...cambios,
  }
}
