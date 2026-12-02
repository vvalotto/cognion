import { ApiError, apiFetch } from "@/lib/api-client"
import type { Rol } from "@/lib/session"
import type { Esquema, Refinar } from "@/lib/api-contract"

export type Estado = "activa" | "bloqueada" | "inactiva"

export type CuentaResponse = Refinar<Esquema<"CuentaResponse">, { perfil: Rol }>

export interface FiltrosCuentas {
  rol?: Rol
  estado?: Estado
  busqueda?: string
}

export interface PaginacionCuentas {
  pagina: number
  tamanioPagina: number
}

export interface CuentasPaginadas {
  cuentas: CuentaResponse[]
  total: number
}

type CuentasPaginadasApiResponse = Refinar<Esquema<"CuentasPaginadasResponse">, { cuentas: CuentaResponse[] }>

export interface CuentaDetalleResponse extends CuentaResponse {
  creadoEn: string
  comisionId: string | null
  deshabilitada: boolean
}

type CuentaDetalleApiResponse = Refinar<Esquema<"CuentaDetalleResponse">, { perfil: Rol }>

/**
 * Lista cuentas habilitadas filtradas por rol/estado/búsqueda; con `incluirInactivas: true`
 * también trae las deshabilitadas — lo usa la pantalla de gestión de Cuentas, que permite
 * reactivarlas.
 */
export async function listarCuentas(
  filtros: FiltrosCuentas = {},
  paginacion: PaginacionCuentas = { pagina: 1, tamanioPagina: 20 },
  signal?: AbortSignal,
  incluirInactivas = false,
): Promise<CuentasPaginadas> {
  const params = new URLSearchParams()
  if (filtros.rol) params.set("rol", filtros.rol)
  if (filtros.estado) params.set("estado", filtros.estado)
  if (filtros.busqueda) params.set("busqueda", filtros.busqueda)
  params.set("pagina", String(paginacion.pagina))
  params.set("tamanio_pagina", String(paginacion.tamanioPagina))
  if (incluirInactivas) params.set("incluir_inactivas", "true")

  const query = params.toString()
  return apiFetch<CuentasPaginadasApiResponse>(`/usuarios${query ? `?${query}` : ""}`, { signal })
}

function aCuentaDetalleResponse(datos: CuentaDetalleApiResponse): CuentaDetalleResponse {
  return {
    id: datos.id,
    nombre: datos.nombre,
    email: datos.email,
    perfil: datos.perfil,
    bloqueada: datos.bloqueada,
    creadoEn: datos.creado_en,
    comisionId: datos.comision_id,
    deshabilitada: datos.deshabilitada,
  }
}

export async function obtenerCuenta(
  id: string,
  signal?: AbortSignal,
): Promise<CuentaDetalleResponse> {
  const datos = await apiFetch<CuentaDetalleApiResponse>(`/usuarios/${id}`, { signal })
  return aCuentaDetalleResponse(datos)
}

export async function editarCuenta(
  id: string,
  nombre: string,
  email: string,
  signal?: AbortSignal,
): Promise<CuentaDetalleResponse> {
  const datos = await apiFetch<CuentaDetalleApiResponse>(`/usuarios/${id}`, {
    method: "PATCH",
    body: { nombre, email } satisfies Esquema<"EditarCuentaRequest">,
    signal,
  })
  return aCuentaDetalleResponse(datos)
}

/**
 * Elimina una cuenta, o la deshabilita si tiene datos asociados (Comisiones asignadas o
 * creadas, evaluaciones rendidas) — 200 en ese caso, 204 sin cuerpo si se borró físicamente.
 * De cualquier forma, deja de aparecer en el listado.
 */
export async function eliminarCuenta(id: string, signal?: AbortSignal): Promise<void> {
  await apiFetch<void>(`/usuarios/${id}`, { method: "DELETE", signal })
}

/** Reactiva una cuenta deshabilitada. No toca `bloqueada` — son conceptos separados. */
export async function activarCuenta(
  id: string,
  signal?: AbortSignal,
): Promise<CuentaDetalleResponse> {
  const datos = await apiFetch<CuentaDetalleApiResponse>(`/usuarios/${id}/activar`, {
    method: "POST",
    signal,
  })
  return aCuentaDetalleResponse(datos)
}

export async function resetearPassword(
  id: string,
  passwordNueva: string,
  signal?: AbortSignal,
): Promise<CuentaDetalleResponse> {
  const datos = await apiFetch<CuentaDetalleApiResponse>(`/usuarios/${id}/resetear-password`, {
    method: "POST",
    body: { password_nueva: passwordNueva } satisfies Esquema<"ResetearPasswordRequest">,
    signal,
  })
  return aCuentaDetalleResponse(datos)
}

interface CambiarPasswordErrorDetail {
  mensaje: string
  intentos_restantes?: number
  bloqueada?: boolean
}

/** Error de `cambiarPassword` con los datos que la UI necesita para el mensaje (`US-2.2.8`). */
export class CambiarPasswordError extends Error {
  intentosRestantes?: number
  bloqueada: boolean

  constructor(mensaje: string, intentosRestantes: number | undefined, bloqueada: boolean) {
    super(mensaje)
    this.name = "CambiarPasswordError"
    this.intentosRestantes = intentosRestantes
    this.bloqueada = bloqueada
  }
}

function esDetalleCambiarPassword(detail: unknown): detail is CambiarPasswordErrorDetail {
  return typeof detail === "object" && detail !== null && "mensaje" in detail
}

/**
 * Solicita el link de recuperación de contraseña (`POST /identidad/recuperar-password/solicitar`,
 * `US-ADJ-38`). Endpoint público — sin sesión, `apiFetch` no adjunta `Authorization`. Responde
 * siempre 202 con el mismo mensaje genérico, exista o no una cuenta con ese email (INV-ID-17).
 */
export async function solicitarRecuperacionPassword(
  email: string,
  signal?: AbortSignal,
): Promise<void> {
  await apiFetch<void>("/identidad/recuperar-password/solicitar", {
    method: "POST",
    body: { email } satisfies Esquema<"SolicitarRecuperacionPasswordRequest">,
    signal,
  })
}

/**
 * Canjea un token de recuperación por una contraseña nueva
 * (`POST /identidad/recuperar-password/confirmar`, `US-ADJ-39`). Endpoint público — sin sesión.
 *
 * Propaga `ApiError` tal cual, sin envolver: el 422 trae `detail` como string plano (no un
 * objeto estructurado como `CambiarPasswordError`), así que `ApiError.message` ya queda con el
 * texto exacto de la excepción de dominio — el caller distingue "política de contraseña" de
 * "token inválido/vencido/ya usado" por el prefijo del mensaje.
 */
export async function confirmarNuevaPassword(
  token: string,
  passwordNueva: string,
  signal?: AbortSignal,
): Promise<void> {
  await apiFetch<void>("/identidad/recuperar-password/confirmar", {
    method: "POST",
    body: { token, password_nueva: passwordNueva } satisfies Esquema<"ConfirmarRecuperacionPasswordRequest">,
    signal,
  })
}

/**
 * Cambia la contraseña del Usuario autenticado (`PUT /usuarios/me/password`, `US-2.2.5`).
 *
 * Usa `handleUnauthorized: false` porque un 401 acá es un rechazo puntual de la acción
 * (contraseña actual incorrecta), no una sesión inválida — el interceptor global de
 * `apiFetch` no debe desloguear al usuario en este flujo.
 */
export async function cambiarPassword(
  passwordActual: string,
  passwordNueva: string,
  signal?: AbortSignal,
): Promise<void> {
  try {
    await apiFetch<void>("/usuarios/me/password", {
      method: "PUT",
      body: { password_actual: passwordActual, password_nueva: passwordNueva } satisfies Esquema<"CambiarPasswordRequest">,
      handleUnauthorized: false,
      signal,
    })
  } catch (err) {
    if (err instanceof ApiError && esDetalleCambiarPassword(err.detail)) {
      throw new CambiarPasswordError(
        err.detail.mensaje,
        err.detail.intentos_restantes,
        err.detail.bloqueada ?? false,
      )
    }
    throw err
  }
}
