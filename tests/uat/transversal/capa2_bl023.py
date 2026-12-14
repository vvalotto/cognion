"""UAT Capa 2 de `BL-023`: las tres correcciones de la iteración correctiva 3 contra un servidor real.

Cubre H2 a H4 de `quality/reports/uat/correctiva-v1.2.3/design.md` (`US-RT-08`, `US-RT-10`).

Uso:  UAT_URL=http://localhost:8011 UAT_ADMIN_EMAIL=... UAT_ADMIN_PASSWORD=... \
      .venv/bin/python tests/uat/transversal/capa2_bl023.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capa2_bl020 as base  # noqa: E402
import capa2_bl021 as previa  # noqa: E402

base.SALIDA = os.environ.get("UAT_SALIDA", "quality/reports/uat/correctiva-v1.2.3/capa2-bl023.json")
SUF, verificar, exigir, codigo = base.SUF, base.verificar, base.exigir, base.codigo


def informes(e: base.Escenario) -> None:
    """H3 (`US-RT-10`): lo no respondido cuenta como incorrecto en los informes."""
    previa.preguntas(e, 4)
    actividad = exigir(e.actividad("Casi en blanco"))["id"]
    quien = e.estudiantes[0]
    ev = exigir(e.c.post("/evaluaciones", json={"actividad_id": actividad}, headers=quien))
    exigir(
        e.c.post(
            f"/evaluaciones/{ev['id']}/respuestas",
            json={
                "pregunta_id": ev["preguntas_asignadas"][0]["pregunta_id"],
                "contenido": {"opcion_indice": 0},
            },
            headers=quien,
        )
    )
    exigir(e.c.post(f"/evaluaciones/{ev['id']}/finalizar", headers=quien))
    filas = exigir(
        e.c.get(
            f"/analytics/materias/{e.materia['id']}/comisiones/{e.comision}/desempeno",
            headers=e.doc,
        )
    )
    porcentajes = [f["porcentaje_aciertos_acumulado"] for f in filas if f["nombre"]]
    con_dato = [p for p in porcentajes if p is not None]
    verificar(
        "H3 la comisión muestra un 25 % como máximo para quien dejó 3 de 4 en blanco",
        len(con_dato) == 1 and con_dato[0] <= 25.0,
        str(porcentajes),
    )
    resumen = exigir(e.c.get(f"/analytics/materias/{e.materia['id']}/mi-desempeno", headers=quien))
    r = resumen["resumen"]
    verificar(
        "H3 «Mi desempeño» cuenta 4 respuestas y al menos 3 incorrectas",
        r["total_correctas"] + r["total_incorrectas"] == 4 and r["total_incorrectas"] >= 3,
        str(r),
    )
    tasa = exigir(
        e.c.get(f"/analytics/materias/{e.materia['id']}/tasa-error-por-tema", headers=e.doc)
    )
    verificar(
        "H3 la tasa de error por tema suma 4 respuestas",
        sum(f["cantidad_respuestas"] for f in tasa) == 4,
        str(tasa),
    )
    ranking = exigir(
        e.c.get(f"/analytics/materias/{e.materia['id']}/ranking-preguntas-falladas", headers=e.doc)
    )
    verificar(
        "H3 el ranking cuenta al menos 3 fallos",
        sum(f["cantidad_fallos"] for f in ranking) >= 3,
        str(ranking)[:200],
    )


def alcance(e: base.Escenario) -> None:
    """H4 (`US-RT-10`, `US-RT-08`): un docente ajeno no ve la comisión; el administrador sí."""
    codigo(
        "H4 un docente ajeno no ve la comisión",
        e.c.get(f"/comisiones/{e.comision}", headers=e.ajeno),
        403,
    )
    codigo(
        "H4 un docente ajeno no lista sus estudiantes",
        e.c.get(f"/comisiones/{e.comision}/estudiantes", headers=e.ajeno),
        403,
    )
    codigo(
        "H4 el administrador ve la comisión",
        e.c.get(f"/comisiones/{e.comision}", headers=e.admin),
        200,
    )
    codigo(
        "H4 el administrador lista sus estudiantes",
        e.c.get(f"/comisiones/{e.comision}/estudiantes", headers=e.admin),
        200,
    )
    codigo(
        "H4 el docente asignado ve su comisión",
        e.c.get(f"/comisiones/{e.comision}", headers=e.doc),
        200,
    )
    banco = e.materia["banco_id"]
    codigo(
        "H4 un docente ajeno no consulta el banco",
        e.c.get(f"/bancos/{banco}/preguntas", headers=e.ajeno),
        403,
    )


def sesion_de_baja(e: base.Escenario) -> None:
    """H2 (`US-RT-08`): dar de baja una cuenta corta su sesión en el siguiente pedido."""
    email, password = f"baja.{SUF}@example.com", base.clave()
    cuerpo = {"nombre": "Docente de baja", "email": email, "password": password}
    docente = exigir(e.c.post("/usuarios", json={**cuerpo, "perfil": "docente"}, headers=e.admin))
    token = e.entrar(email, password)
    codigo("H2 antes de la baja el token sirve", e.c.get("/materias", headers=token), 200)
    codigo(
        "H2 dar de baja la cuenta responde",
        e.c.delete(f"/usuarios/{docente['id']}", headers=e.admin),
        200,
        204,
    )
    codigo(
        "H2 con el mismo token, el siguiente pedido responde 401",
        e.c.get("/materias", headers=token),
        401,
    )


def materia_de_baja(e: base.Escenario) -> None:
    """H5 (`US-RT-10`): una materia dada de baja se consulta y no admite crear."""
    materia, banco = e.materia["id"], e.materia["banco_id"]
    r = e.c.delete(f"/materias/{materia}", headers=e.admin)
    verificar(
        "H5 la materia con datos se da de baja (200)", r.status_code == 200, str(r.status_code)
    )
    vf = {
        "banco_id": banco,
        "texto": f"V/F en materia de baja {SUF}",
        "unidad_tematica": "U1",
        "tema": "T1",
        "dificultad": "medio",
        "importancia": "alto",
        "respuesta_correcta": True,
    }
    codigo(
        "H5 no se carga un V/F", e.c.post("/preguntas/verdadero-falso", json=vf, headers=e.doc), 422
    )
    om = {k: v for k, v in vf.items() if k != "respuesta_correcta"}
    om["opciones"] = [{"texto": "A", "es_correcta": True}, {"texto": "B", "es_correcta": False}]
    codigo(
        "H5 no se carga una opción múltiple",
        e.c.post("/preguntas/opcion-multiple", json=om, headers=e.doc),
        422,
    )
    archivo = {"version": 1, "preguntas": [base.pregunta(99)]}
    codigo(
        "H5 no se importan preguntas",
        e.c.post(
            "/preguntas/importacion", json={"banco_id": banco, "archivo": archivo}, headers=e.doc
        ),
        422,
    )
    codigo(
        "H5 no se crea una comisión",
        e.c.post(
            "/comisiones",
            json={"materia_id": materia, "horario": "Ma 8-10", "administrador_id": e.admin_id},
            headers=e.admin,
        ),
        422,
    )
    codigo("H5 no se crea una actividad", e.actividad("En materia de baja"), 422)
    codigo("H5 no se crea una sesión en vivo", e.sesion(), 422)
    codigo(
        "H5 el banco se sigue consultando",
        e.c.get(f"/bancos/{banco}/preguntas", headers=e.doc),
        200,
    )
    codigo(
        "H5 la comisión se sigue consultando",
        e.c.get(f"/comisiones/{e.comision}", headers=e.doc),
        200,
    )
    codigo(
        "H5 reactivar la materia responde 200",
        e.c.post(f"/materias/{materia}/activar", headers=e.admin),
        200,
    )
    codigo(
        "H5 reactivada, se vuelve a cargar",
        e.c.post("/preguntas/verdadero-falso", json=vf, headers=e.doc),
        201,
    )
    codigo("H5 reactivada, se vuelve a crear una actividad", e.actividad("Reactivada"), 201)


def main() -> int:
    """Corre todo y escribe el resultado."""
    e = base.Escenario()
    e.admin_email = os.environ["UAT_ADMIN_EMAIL"]
    for paso in (informes, alcance, sesion_de_baja, materia_de_baja):
        try:
            paso(e)
        except Exception as error:  # noqa: BLE001 - se informa y se sigue con el resto
            verificar(f"{paso.__name__} terminó sin excepciones", False, repr(error)[:300])
    Path(base.SALIDA).parent.mkdir(parents=True, exist_ok=True)
    Path(base.SALIDA).write_text(json.dumps(base.resultados, ensure_ascii=False, indent=1))
    fallas = [r for r in base.resultados if not r["ok"]]
    print(f"\n{len(base.resultados) - len(fallas)}/{len(base.resultados)} verificaciones OK")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
