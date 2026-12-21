# BC Identidad — Wireframes: Mis materias (estudiante en varias materias)

> Estado documental: **vigente — aprobado por Víctor el 2026-12-16** (prototipo y esta spec,
> incluida la decisión de §8).
>
> Alcance: lo que ve el Estudiante en el Incremento 13 — registro sin materia
> ([#809](https://github.com/vvalotto/cognion/issues/809)), anotarse en una comisión
> ([#810](https://github.com/vvalotto/cognion/issues/810)), dejar la materia y cambiar de
> comisión ([#811](https://github.com/vvalotto/cognion/issues/811)) y portal con varias
> comisiones ([#812](https://github.com/vvalotto/cognion/issues/812)). Las pantallas de Docente y
> Administrador (#813 a #816) están en
> [`wireframes-identidad-inscripciones-docente-admin.md`](wireframes-identidad-inscripciones-docente-admin.md).
>
> Prototipo: `docs/design/ux/prototipos/identidad-mis-materias.html` — navegable, 6 pantallas y
> 3 casos (recién registrado, cursa dos materias, recursa una materia). Ante una contradicción
> entre este texto y el prototipo, manda el prototipo.

---

## 1. Reglas de producto que la UI refleja

- Un Estudiante tiene una sola cuenta y cursa varias materias, con **una comisión abierta por
  materia**. Si recursa, lo hace en otra comisión una vez cerrada la anterior.
- La inscripción es **libre**: sin código ni aprobación. Solo se ofrecen **comisiones abiertas**.
- Dejar la materia o cambiar de comisión **no borra** lo rendido.
- Una cursada anterior (comisión cerrada o materia que dejó) es **solo de consulta**.

## 2. Identidad visual y navegación

Misma paleta, tipografía y primitivas que `wireframes-portal-entrada.md`. El menú del
Estudiante pasa a tener cuatro entradas, en este orden:

**Inicio · Mis materias · Mis actividades · Mi desempeño**

En ancho de celular el menú hace salto de línea; no hay scroll horizontal.

## 3. Registro

### 3.1 Creá tu cuenta de Estudiante (`#registro`)

Reemplaza a `wireframes-identidad-autoservicio.md` §5.3.

| Elemento | Detalle |
|---|---|
| Subtítulo | "Después de ingresar vas a elegir las materias que cursás." |
| Campos | Nombre completo, Email, Repetir email, Contraseña, Confirmar contraseña. **Sin Materia ni Comisión** |
| Validaciones | Sin cambios (emails coincidentes, contraseñas coincidentes, reglas de `INV-ID-11`) |
| Acción primaria | "Crear cuenta" |

### 3.2 Cuenta creada (`#cuenta-creada`)

| Elemento | Detalle |
|---|---|
| Confirmación | "Tu cuenta fue creada." |
| Título y texto | "Falta un paso" — "Ingresá y andá a **Mis materias** para anotarte en las comisiones que cursás. Hasta entonces no vas a ver actividades." |
| Acción primaria | "Iniciar sesión" |

## 4. Inicio (`#inicio`)

| Estado | Contenido |
|---|---|
| Sin comisiones abiertas | "Hola, {nombre}" + "Tu cuenta está lista." + estado vacío: "Todavía no cursás ninguna materia" / "Anotate en tus comisiones para ver las actividades y rendirlas." + botón "Ir a Mis materias" |
| Con una o más | "Estás cursando {N} materia(s)." + tres accesos: Mis materias ("Anotarme, cambiar de comisión o dejar una materia"), Mis actividades ("Ver y rendir las actividades disponibles"), Mi desempeño ("Mis resultados, por materia") |

## 5. Mis materias (`#materias`)

Subtítulo: "Anotate en la comisión que cursás. Podés cursar varias materias, con una comisión
por materia." Tres secciones, en este orden. Una comisión se identifica por **materia, horario
y docente**.

### 5.1 Cursando

Una tarjeta por inscripción en comisión abierta: materia + etiqueta "Cursando", horario,
"Docente: {nombre}" y botón **"Dejar la materia"** (estilo destructivo, sin relleno). Sin
inscripciones: "Todavía no te anotaste en ninguna comisión."

### 5.2 Comisiones abiertas

Comisiones abiertas en las que no está anotado, agrupadas por materia.

| Situación | Botón de cada comisión |
|---|---|
| No cursa la materia | **"Anotarme"** (primario) |
| Ya cursa la materia en otra comisión | **"Cambiarme a esta"** (secundario), con la aclaración "Ya cursás esta materia. Podés pasarte a otra comisión." |

Sin ninguna para ofrecer: "No hay otras comisiones abiertas por ahora."

### 5.3 Cursadas anteriores

Solo aparece si hay alguna. Por cada una: materia, etiqueta **"Cerrada"** o **"La dejaste"**,
horario, docente, cuándo se cerró o la dejó, "Solo consulta: no se puede rendir." y botón
"Ver mi desempeño", que abre §7 con esa comisión elegida.

## 6. Confirmaciones

Las tres acciones piden confirmación en un diálogo, con "Cancelar" como salida.

| Acción | Título | Texto | Botón | Aviso al terminar |
|---|---|---|---|---|
| Anotarse | "Anotarme en {materia}" | Horario, docente y "Vas a ver las actividades de esta comisión, y su docente va a ver tu nombre y tus resultados en ella." | "Anotarme" | "Listo, ya estás cursando {materia}." |
| Dejar | "Dejar {materia}" | Horario, docente y "Dejás de ver sus actividades y de recibir sus avisos. **Lo que ya rendiste no se borra**: lo vas a encontrar en Cursadas anteriores." | "Dejar la materia" (destructivo) | "Dejaste {materia}." |
| Cambiar | "Cambiar de comisión en {materia}" | "Dejás: {horario · docente}" / "Pasás a: {horario · docente}" / "Se hace en un solo paso. Lo que ya rendiste en la comisión anterior no se borra y queda en Cursadas anteriores." | "Cambiarme" | "Listo, cambiaste de comisión." |

El cambio es atómico: nunca queda anotado en las dos comisiones ni en ninguna.

## 7. Portal con varias comisiones

### 7.1 Mis actividades (`#actividades`)

Las actividades de **todas** las comisiones abiertas en las que está anotado, en una sola
pantalla, agrupadas por materia. Sin comisiones: estado vacío con "Las actividades aparecen
cuando te anotás en una comisión." y botón "Ir a Mis materias".

### 7.2 Mi desempeño (`#desempeno`)

Selector **"Materia y comisión"** con las comisiones en curso y las cursadas anteriores, cada
opción como "{materia} · {horario} ({cursando | cerrada | la dejaste})". Los resultados se
muestran **por comisión, sin mezclar**. En una cursada anterior se agrega el aviso "Estás viendo
una cursada anterior. Es solo de consulta." Sin ninguna: estado vacío con "Todavía no hay
resultados para mostrar." y botón "Ir a Mis materias".

Las métricas de la pantalla son las actuales de `wireframes-analytics.md`; los números del
prototipo son de ejemplo y no redefinen esa pantalla.

## 8. Cambio de comisión y actividades ya rendidas

Decidido por Víctor el 2026-12-16: **cambiar de comisión no da otro intento.** Los intentos se
cuentan por actividad, esté en la comisión que esté; si la comisión nueva tiene una actividad que
el Estudiante ya rindió en la anterior, la ve como rendida.
