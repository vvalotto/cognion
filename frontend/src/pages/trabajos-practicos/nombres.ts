/** «Ana, Bruno y Carla», o «Ana e Inés». */
export function enLista(personas: { nombre: string }[]) {
  const nombres = personas.map(({ nombre }) => nombre)
  const ultimo = nombres.pop() ?? ""
  if (nombres.length === 0) return ultimo
  return `${nombres.join(", ")} ${/^h?[ií](?![aeoáéó])/i.test(ultimo) ? "e" : "y"} ${ultimo}`
}

export const nombreDePila = (nombre: string) => nombre.split(/\s+/)[0]
