/**
 * Aviso de sesión vencida en login — pantalla `#login-sesion-vencida` del prototipo
 * `identidad-registro-login.html` (`wireframes-identidad.md` §2.2c, `FE-03`). Informa, no es un error.
 */
export function LoginSesionVencida() {
  return (
    <div
      role="status"
      className="mb-4 flex gap-2 rounded-lg border border-primary/30 bg-primary/10 px-3 py-2 text-sm text-primary"
    >
      <span aria-hidden="true">ⓘ</span>
      <div>
        <p className="font-medium">Tu sesión venció</p>
        <p>Ingresá de nuevo para volver a la pantalla donde estabas.</p>
      </div>
    </div>
  )
}
