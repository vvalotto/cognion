# Plan de Implementación: US-ADJ-70 - El servidor no publica páginas rotas y una opción fuera de rango se rechaza

**Patrón:** clean-architecture (perfil `clean-architecture-bc`)
**Producto:** cognion · Contextos: Banco de Preguntas y servidor de despliegue

## Diseño

- **Cota (D2):** constante `INDICE_DE_OPCION_MAXIMO = 999` en la regla de opción múltiple; `validar` la usa y
  levanta el mismo `FormaDeRespuestaInvalida`. El mensaje pasa a nombrar el rango. Vale para los dos modos porque
  ambos validan por esta regla (`US-12.3.3`).
- **Documentación (D1):** en `crear_servidor`, las tres rutas responden `404` y se registran antes del `mount` de
  la API, que así no las alcanza. `src/app.py` no cambia: en desarrollo la documentación sigue.
- Sin puertos, casos de uso, esquema de API ni migración.

## Componentes a Implementar

### 0. Reproducir (antes de tocar src/)
- [x] T0. Ejecutar el escenario en vivo con 51 cifras sobre el código actual y anotar la respuesta real.

### 1. Entities (Banco de Preguntas)
- [x] T1. `src/banco_preguntas/entities/regla_de_respuesta.py`: constante, validación, mensaje y docstring.

### 2. Frameworks (servidor)
- [x] T2. `src/servidor.py`: `404` en `/api/docs`, `/api/redoc` y `/api/docs/oauth2-redirect`.

## Resultado (2026-12-04)

- Suite completa: 3076 pasan, 1 omitido; cobertura 97,18 %. Quality gates en `quality/reports/inc12/US-ADJ-70-quality.json`.
- Antes del cambio fallaban 5 de los 8 casos BDD.
- Después de la suite se acortaron líneas largas en los dos archivos de `src/` y se repitieron ruff, mypy, `lint-imports` y los tests unitarios y BDD afectados (1823 pasan).
- Tiempos: el tracker incluye una noche con la sesión cerrada, así que sus duraciones no sirven para medir.

## Lecciones

- En `FE-04` se dio por desactivada la documentación mirando solo la aplicación exterior; la API montada la publicaba. Al afirmar algo de una ruta, pedirla.

## Riesgos

- Algún test fije el texto actual del mensaje de la regla.
- Las rutas con barra final (`/api/docs/`) las redirige la API montada hacia la ruta bloqueada: se comprueba.

**Estado:** 3/3 tareas completadas (2026-12-03). T0: el código anterior fallaba con StringDataRightTruncationError al guardar el histograma; nada quedaba guardado a medias porque la proyección y el evento se confirman juntos.
