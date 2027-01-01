/** «Ana, Bruno y Carla». */
export function enLista(personas: { nombre: string }[]) {
  const nombres = personas.map(({ nombre }) => nombre)
  return nombres.length < 2
    ? nombres.join("")
    : `${nombres.slice(0, -1).join(", ")} y ${nombres[nombres.length - 1]}`
}

export const nombreDePila = (nombre: string) => nombre.split(/\s+/)[0]
