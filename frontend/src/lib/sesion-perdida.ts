import { clearSession, getSession, obtenerUsuarioId } from "@/lib/session"

/**
 * Qué pasó cuando el servidor rechazó la sesión (`FE-03`). `vencida` es `false` si el pedido se hizo sin
 * sesión (por ejemplo, se cerró desde otra pestaña): ahí no hay nada que avisar.
 */
export type SesionPerdida = { vencida: true; usuarioId: string | null } | { vencida: false }

/** Estado de navegación con el que `/login` muestra el aviso y sabe a dónde volver. */
export interface EstadoSesionVencida {
  sesionVencida: { usuarioId: string | null; origen: string }
}

type Manejador = (perdida: SesionPerdida) => void

let manejador: Manejador = () => {}

/** La capa que conoce las rutas dice qué hacer; los clientes de red no importan el router. */
export function registrarManejadorDeSesionPerdida(nuevo: Manejador): void {
  manejador = nuevo
}

/**
 * La llaman los clientes de red cuando el servidor rechaza un pedido, con el token que usaron. Si la sesión
 * guardada ya no es esa, el rechazo es viejo (otro pedido en paralelo ya lo trató, o alguien volvió a
 * ingresar) y se ignora.
 */
export function avisarSesionRechazada(tokenUsado: string | null): void {
  if (!tokenUsado) {
    clearSession()
    manejador({ vencida: false })
    return
  }
  if (getSession()?.token !== tokenUsado) return

  const usuarioId = obtenerUsuarioId()
  clearSession()
  manejador({ vencida: true, usuarioId })
}

interface Navegador {
  state: { location: { pathname: string; search: string; hash: string } }
  navigate: (to: string, opciones?: { state: EstadoSesionVencida }) => unknown
}

/** Manejador de la aplicación: lleva a `/login`, con el aviso y la pantalla de origen si la sesión venció. */
export function manejadorDeSesionPerdida(router: Navegador): Manejador {
  return (perdida) => {
    const { pathname, search, hash } = router.state.location
    if (!perdida.vencida) {
      if (pathname !== "/login") void router.navigate("/login")
      return
    }
    void router.navigate("/login", {
      state: { sesionVencida: { usuarioId: perdida.usuarioId, origen: `${pathname}${search}${hash}` } },
    })
  }
}
