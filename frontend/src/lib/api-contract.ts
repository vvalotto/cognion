/**
 * El contrato con el backend, tomado de `api-schema.d.ts` (`FE-01`). Ese archivo se genera desde la
 * instantánea de OpenAPI con `npm run tipos` y no se edita a mano.
 */
import type { components } from "@/lib/api-schema"

export type Esquema<Nombre extends keyof components["schemas"]> = components["schemas"][Nombre]

/**
 * Marca como omisibles campos de un pedido que el backend completa con un valor por defecto: el generador
 * los da por obligatorios. Como `Pick` exige que existan, un renombre sigue rompiendo la compilación.
 */
export type Omisible<Base, Campos extends keyof Base> = Omit<Base, Campos> & Partial<Pick<Base, Campos>>

/**
 * Estrecha campos de un esquema que el backend publica más amplios (p. ej. un `string` que solo toma
 * ciertos valores). No deja agregar campos que el esquema no tiene ni cambiarles el tipo por otro: si el
 * backend renombra uno, esto deja de compilar.
 */
export type Refinar<
  Base,
  Cambios extends { [K in keyof Cambios]: K extends keyof Base ? Base[K] : never },
> = Omit<Base, keyof Cambios> & Cambios
