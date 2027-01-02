import { vi } from "vitest"

import type { Evaluacion, GrupoDelTablero } from "@/lib/evaluaciones-api"
import type { Final, FinalDeEstudiante } from "@/lib/final-api"
import type { Grupo, Grupos } from "@/lib/grupos-api"
import type { EstudianteDelResumen, Resumen } from "@/lib/resumen-api"
import type { Revision } from "@/lib/revision-api"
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

const persona = (id: string, nombre: string) => ({ id, nombre })
export const ANA = persona("s1", "Ana Gómez")
export const BRUNO = persona("s2", "Bruno Díaz")
export const CARLA = persona("s3", "Carla Ruiz")
export const YO = persona("d1", "Laura Paz")
export const OTRO = persona("d2", "Martín Sosa")

/** Dos grupos, una estudiante sin grupo y dos docentes. */
export function grupos(cambios: Partial<Grupos> = {}): Grupos {
  return {
    grupos: [
      { id: "g1", nombre: "Grupo 1", integrantes: [ANA, BRUNO], docentes: [YO], cambios_por_entrega: [] },
      {
        id: "g2",
        nombre: "Grupo 2",
        integrantes: [persona("s4", "Diego Luna")],
        docentes: [],
        cambios_por_entrega: [],
      },
    ],
    sin_grupo: [CARLA],
    docentes: [YO, OTRO],
    evaluacion_empezada: false,
    ...cambios,
  }
}

/** `grupos()` con algunos cambios en el primero. */
export function conGrupo1(cambios: Partial<Grupo>, otros: Partial<Grupos> = {}): Grupos {
  const todos = grupos(otros)
  return { ...todos, grupos: [{ ...todos.grupos[0], ...cambios }, ...todos.grupos.slice(1)] }
}

/** La evaluación de `YO` al Grupo 1 en la primera entrega, sin nada marcado. */
export function evaluacion(cambios: Partial<Evaluacion> = {}): Evaluacion {
  return {
    grupo_id: "g1",
    grupo_nombre: "Grupo 1",
    integrantes: [ANA, BRUNO],
    entrega_id: "e1",
    entrega_nombre: "Acta de constitución",
    criterios: [
      { id: "k1", texto: "Objetivos claros", valor: null },
      { id: "k2", texto: "Interesados", valor: null },
    ],
    observacion: "",
    confirmada: false,
    otros_docentes: [{ ...OTRO, confirmo: false }],
    ...cambios,
  }
}

const ALCANZADO = { valor: "7.00", nivel: "alcanzado" } as const
const SUPERADO = { valor: "8.50", nivel: "superado" } as const

/** El Grupo 1 en la primera entrega: confirmó `YO`, con 8,50, y falta `OTRO`. */
export function revision(cambios: Partial<Revision> = {}): Revision {
  return {
    grupo_id: "g1",
    grupo_nombre: "Grupo 1",
    integrantes: [ANA, BRUNO],
    entrega_id: "e1",
    entrega_nombre: "Acta de constitución",
    estado: "en_curso",
    me_toca: true,
    docentes: [
      { ...YO, confirmo: true },
      { ...OTRO, confirmo: false },
    ],
    cerrada_por: null,
    notas: {
      nota: SUPERADO,
      criterios: [
        {
          id: "k1",
          texto: "Objetivos claros",
          nota: ALCANZADO,
          valores: [{ docente_id: "d1", valor: "alcanzado" }],
        },
        {
          id: "k2",
          texto: "Interesados",
          nota: { valor: "10.00", nivel: "superado" },
          valores: [{ docente_id: "d1", valor: "superado" }],
        },
      ],
      docentes: [{ docente_id: "d1", nombre: YO.nombre, nota: SUPERADO, observacion: "Buen trabajo" }],
      historial: [
        {
          hecho: "evaluacion_confirmada",
          docente: YO.nombre,
          en: "2026-09-10T18:20:00Z",
          criterio: null,
          anterior: "",
          nuevo: "",
          nota: "8.50",
        },
      ],
    },
    ...cambios,
  }
}

/** Un grupo del tablero: le toca a `YO`, sin empezar. */
export function enTablero(
  numero: number,
  cambios: Partial<GrupoDelTablero> = {},
): GrupoDelTablero {
  return {
    id: `g${numero}`,
    nombre: `Grupo ${numero}`,
    integrantes: [persona(`s${numero}`, `Estudiante ${numero}`)],
    docentes: [
      { ...YO, confirmo: false },
      { ...OTRO, confirmo: false },
    ],
    me_toca: true,
    estado: "sin_empezar",
    confirme: false,
    criterios_marcados: 0,
    nota: null,
    ...cambios,
  }
}

/** Ana con todo cargado: 5,43 + 1,60 + 1,00 = 8,03. */
export function finalDe(cambios: Partial<FinalDeEstudiante> = {}): FinalDeEstudiante {
  return {
    ...ANA,
    ausente: false,
    mi_oral: 8,
    otros_orales: [],
    falta: [],
    nota: {
      valor: 8,
      nivel: "alcanzado",
      calculo: { entregas: "5.43", oral: "1.60", material: "1.00", total: "8.03" },
    },
    nota_oculta: false,
    ...cambios,
  }
}

/** La entrega final del Grupo 1, que le toca a `YO`: Ana y Bruno, con todo cargado. */
export function final(cambios: Partial<Final> = {}): Final {
  return {
    grupo_id: "g1",
    grupo_nombre: "Grupo 1",
    estado: "lista_para_cerrar",
    me_toca: true,
    material: "superado",
    cerrada_por: null,
    estudiantes: [finalDe(), finalDe(BRUNO)],
    historial: [],
    ...cambios,
  }
}

export const delResumen = (cambios: Partial<EstudianteDelResumen> = {}): EstudianteDelResumen => ({
  ...ANA,
  grupo_nombre: "Grupo 1",
  entregas: "7.75",
  oral: "8.00",
  oral_oculto: false,
  ausente: false,
  material: "superado",
  nota: 8,
  nivel: "alcanzado",
  cerrada: true,
  ...cambios,
})

/** Tres entregas, la última anulada; el Grupo 1 con una cerrada y el Grupo 2 en revisión. */
export function resumen(cambios: Partial<Resumen> = {}): Resumen {
  const anulada = { estado: "anulada", nota: null } as const
  const sinCerrar = { estado: "sin_cerrar", nota: null } as const
  return {
    materia_nombre: "Gestión de Proyectos",
    horario: "Jueves 16:00",
    trabajo_nombre: "TP integrador",
    emitido_por: "Yo",
    emitido_en: "2026-11-10T18:20:00Z",
    totales: { entregas_cerradas: 1, entregas: 4, promedio: "7.75", finales_cerradas: 1, grupos: 2 },
    entregas: [
      { id: "e1", nombre: "Acta", anulada: false },
      { id: "e2", nombre: "Cronograma", anulada: false },
      { id: "e3", nombre: "Riesgos", anulada: true },
    ],
    grupos: [
      {
        id: "g1",
        nombre: "Grupo 1",
        casilleros: [
          { estado: "cerrada", nota: { valor: "7.75", nivel: "alcanzado" } },
          sinCerrar,
          anulada,
        ],
        promedio: "7.75",
      },
      {
        id: "g2",
        nombre: "Grupo 2",
        casilleros: [{ estado: "en_revision", nota: null }, sinCerrar, anulada],
        promedio: null,
      },
    ],
    estudiantes: [delResumen()],
    ...cambios,
  }
}
