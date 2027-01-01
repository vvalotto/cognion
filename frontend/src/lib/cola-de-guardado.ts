import { ApiError } from "@/lib/api-client"

type Enviar = (signal: AbortSignal) => Promise<unknown>

/** `guardado` aparece solo cuando el servidor respondió a todo. */
export type EstadoDeGuardado = "quieto" | "guardando" | "guardado" | "sin-conexion"

export interface FotoDeGuardado {
  estado: EstadoDeGuardado
  /** Lo que todavía no confirmó el servidor. */
  pendientes: readonly string[]
}

/** Cómo terminó de vaciarse la cola: todo guardado, sin conexión o con algo que el servidor rechazó. */
export type Resultado = "guardado" | "sin-conexion" | "rechazado"

const REINTENTO_MS = 3000
const LIMITE_MS = 10000

/**
 * Guarda de a un pedido y en orden (`US-14.2.1` §C). De cada clave envía solo el último valor. Un corte de red,
 * una demora de más de 10 segundos o un error del servidor se reintentan; un rechazo (4xx) vacía la cola y se
 * avisa por `alRechazar`.
 */
export class ColaDeGuardado {
  private cola = new Map<string, { enviar: Enviar; desde: number }>()
  private enCurso: AbortController | null = null
  private reloj: ReturnType<typeof setTimeout> | undefined
  private foto: FotoDeGuardado = { estado: "quieto", pendientes: [] }
  private oyentes = new Set<() => void>()
  private esperando: ((resultado: Resultado) => void)[] = []
  private readonly alRechazar: (error: ApiError) => void

  constructor(alRechazar: (error: ApiError) => void) {
    this.alRechazar = alRechazar
  }

  /** Para `useSyncExternalStore`. */
  suscribir = (oyente: () => void) => {
    this.oyentes.add(oyente)
    return () => this.oyentes.delete(oyente)
  }

  leer = () => this.foto

  /** Empieza a escuchar el regreso de la conexión; devuelve cómo apagarla. */
  encender = () => {
    window.addEventListener("online", this.reintentar)
    return () => {
      window.removeEventListener("online", this.reintentar)
      clearTimeout(this.reloj)
      this.enCurso?.abort()
      this.enCurso = null
      this.cola.clear()
      this.terminar("rechazado")
    }
  }

  /** Reemplaza lo pendiente de esa clave. Con `esperaMs`, aguarda por si llega otro valor. */
  encolar(clave: string, enviar: Enviar, esperaMs = 0) {
    this.cola.set(clave, { enviar, desde: Date.now() + esperaMs })
    this.publicar(this.foto.estado === "sin-conexion" ? "sin-conexion" : "guardando")
    if (this.foto.estado !== "sin-conexion") this.seguir()
  }

  /** Manda ya lo que estaba esperando. */
  apurar = () => {
    for (const envio of this.cola.values()) envio.desde = 0
    if (this.foto.estado !== "sin-conexion") this.seguir()
  }

  /** Guarda todo y dice cómo terminó. Sin conexión no espera a que vuelva. */
  vaciar(): Promise<Resultado> {
    if (this.cola.size === 0) return Promise.resolve("guardado")
    if (this.foto.estado === "sin-conexion") return Promise.resolve("sin-conexion")
    return new Promise((resolver) => {
      this.esperando.push(resolver)
      this.apurar()
    })
  }

  private reintentar = () => {
    clearTimeout(this.reloj)
    this.seguir()
  }

  private seguir() {
    if (this.enCurso) return
    clearTimeout(this.reloj)
    const ahora = Date.now()
    const envios = [...this.cola]
    const proximo = envios.find(([, { desde }]) => desde <= ahora)
    if (proximo) {
      void this.mandar(proximo[0], proximo[1].enviar)
    } else if (envios.length > 0) {
      const faltan = Math.min(...envios.map(([, { desde }]) => desde)) - ahora
      this.reloj = setTimeout(() => this.seguir(), faltan)
    }
  }

  private async mandar(clave: string, enviar: Enviar) {
    const pedido = new AbortController()
    this.enCurso = pedido
    const limite = setTimeout(() => pedido.abort(), LIMITE_MS)
    let fallo: unknown = null
    try {
      await enviar(pedido.signal)
    } catch (error) {
      fallo = error ?? new Error()
    } finally {
      clearTimeout(limite)
    }
    if (this.enCurso !== pedido) return // se apagó mientras tanto
    this.enCurso = null

    if (fallo instanceof ApiError && fallo.status < 500) {
      this.cola.clear()
      this.publicar("quieto")
      this.terminar("rechazado")
      this.alRechazar(fallo)
    } else if (fallo !== null) {
      this.publicar("sin-conexion")
      this.terminar("sin-conexion")
      this.reloj = setTimeout(this.reintentar, REINTENTO_MS)
    } else {
      if (this.cola.get(clave)?.enviar === enviar) this.cola.delete(clave)
      this.publicar(this.cola.size === 0 ? "guardado" : "guardando")
      if (this.cola.size === 0) this.terminar("guardado")
      else this.seguir()
    }
  }

  private terminar(resultado: Resultado) {
    for (const resolver of this.esperando.splice(0)) resolver(resultado)
  }

  private publicar(estado: EstadoDeGuardado) {
    this.foto = { estado, pendientes: [...this.cola.keys()] }
    for (const oyente of this.oyentes) oyente()
  }
}
