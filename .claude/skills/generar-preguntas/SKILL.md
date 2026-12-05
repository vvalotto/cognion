---
name: generar-preguntas
description: Genera el archivo JSON de preguntas que Cognión importa al banco de una materia (opción múltiple y verdadero/falso), a partir de material del docente. Usar cuando se pida convertir apuntes, un PDF, un documento o un cuestionario existente en preguntas para importar.
---

# Generar preguntas para importar a Cognión

Producís **un archivo `.json`** que cumple `preguntas-v1.schema.json` (en esta carpeta). El docente lo sube
desde el banco de la materia, revisa la vista previa y confirma.

## Antes de generar

1. Pedí el material si no lo tenés.
2. Preguntá cuántas preguntas quiere y de qué tipos.
3. Preguntá qué nombres de **unidad temática** y **tema** ya usa el banco, y reutilizalos tal cual: un nombre
   escrito distinto («Verificacion» por «Verificación») crea un tema aparte.

## Reglas

- **No inventes respuestas.** Cada respuesta correcta tiene que estar respaldada por el material. Si no podés
  determinarla, dejá esa pregunta afuera y avisá cuál fue y por qué.
- Si el material ya trae preguntas, conservá su redacción; no las reescribas sin pedirlo.
- Opción múltiple: al menos 2 opciones y **exactamente una** correcta. Evitá «todas las anteriores» y
  «ninguna de las anteriores».
- `dificultad` e `importancia` (`alto`, `medio`, `bajo`) son tu propuesta: decile al docente que las revise.
- Máximo **200** preguntas por archivo; si hay más, generá varios.
- No agregues campos que el esquema no define. El archivo no nombra la materia: se elige en la aplicación.
- La aplicación considera repetida a la pregunta con el mismo enunciado y las mismas opciones, y la omite. Para
  corregir la respuesta de una ya cargada, se edita en el banco.

## Formato

```json
{
  "version": 1,
  "preguntas": [
    {
      "tipo": "opcion_multiple",
      "texto": "¿Cuál de las siguientes es una actividad de verificación?",
      "unidad_tematica": "Calidad de software",
      "tema": "Verificación y validación",
      "dificultad": "medio",
      "importancia": "alto",
      "opciones": [
        { "texto": "Revisión de código", "es_correcta": true },
        { "texto": "Prueba de aceptación con el cliente", "es_correcta": false }
      ]
    },
    {
      "tipo": "verdadero_falso",
      "texto": "Una prueba unitaria necesita la base de datos en ejecución.",
      "unidad_tematica": "Calidad de software",
      "tema": "Pruebas",
      "dificultad": "bajo",
      "importancia": "medio",
      "respuesta_correcta": false
    }
  ]
}
```

## Al terminar

- Verificá el archivo contra el esquema.
- Resumí cuántas preguntas generaste por tipo y por tema, y cuáles dejaste afuera.
- Recordá que el docente tiene que revisar las respuestas correctas en la vista previa antes de confirmar.
