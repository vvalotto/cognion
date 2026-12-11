import uuid
from datetime import UTC, datetime, timedelta

import pytest

from src.identidad.entities.errors import (
    PasswordDemasiadoCorta,
    PasswordSinComplejidadSuficiente,
)
from src.identidad.entities.usuario import Administrador, Docente, Estudiante, Usuario
from src.shared.entities.tipo_perfil import TipoPerfil


class TestUsuarioCrear:
    def test_crea_docente_con_perfil_atomico(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        assert isinstance(usuario.perfil, Docente)
        assert usuario.perfil.id == usuario.id
        assert usuario.tipo_perfil == TipoPerfil.DOCENTE

    def test_crea_administrador(self):
        usuario = Usuario.crear("Vic", "vic@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)

        assert isinstance(usuario.perfil, Administrador)
        assert usuario.tipo_perfil == TipoPerfil.ADMINISTRADOR

    def test_rechaza_estudiante_por_via_generica(self):
        with pytest.raises(ValueError):
            Usuario.crear("Est", "est@fiuner.edu.ar", "hash", TipoPerfil.ESTUDIANTE)

    def test_cada_usuario_tiene_id_propio(self):
        u1 = Usuario.crear("A", "a@x.com", "h", TipoPerfil.DOCENTE)
        u2 = Usuario.crear("B", "b@x.com", "h", TipoPerfil.DOCENTE)

        assert u1.id != u2.id


class TestUsuarioCrearEstudiante:
    def test_crea_estudiante_con_comision_asignada(self):
        comision_id = uuid.uuid4()
        usuario = Usuario.crear_estudiante("Est", "est@fiuner.edu.ar", "hash", comision_id)

        assert isinstance(usuario.perfil, Estudiante)
        assert usuario.perfil.comision_id == comision_id
        assert usuario.tipo_perfil == TipoPerfil.ESTUDIANTE


class TestUsuarioValidarPasswordNueva:
    """INV-ID-11 ampliada (`US-ADJ-36`): mínimo 12 caracteres + mayúscula + número + símbolo."""

    def test_acepta_password_que_cumple_las_4_reglas(self):
        Usuario.validar_password_nueva("Segura#2026x")

    def test_acepta_password_larga_con_las_4_reglas(self):
        Usuario.validar_password_nueva("UnaContraseñaBienLarga#123")

    def test_rechaza_password_de_menos_de_12_caracteres(self):
        with pytest.raises(PasswordDemasiadoCorta):
            Usuario.validar_password_nueva("Ab1#567")

    def test_rechaza_password_vacia(self):
        with pytest.raises(PasswordDemasiadoCorta):
            Usuario.validar_password_nueva("")

    def test_longitud_se_valida_antes_que_complejidad(self):
        """Una contraseña corta y sin complejidad rechaza por longitud, no por complejidad."""
        with pytest.raises(PasswordDemasiadoCorta):
            Usuario.validar_password_nueva("corta")

    def test_rechaza_password_larga_sin_mayuscula(self):
        with pytest.raises(PasswordSinComplejidadSuficiente):
            Usuario.validar_password_nueva("segura#2026x")

    def test_rechaza_password_larga_sin_numero(self):
        with pytest.raises(PasswordSinComplejidadSuficiente):
            Usuario.validar_password_nueva("Segura#abcdx")

    def test_rechaza_password_larga_sin_simbolo(self):
        with pytest.raises(PasswordSinComplejidadSuficiente):
            Usuario.validar_password_nueva("Segura2026xx")


class TestUsuarioResetearPassword:
    def test_actualiza_el_hash(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash-viejo", TipoPerfil.DOCENTE)

        usuario.resetear_password("hash-nuevo")

        assert usuario.password_hash == "hash-nuevo"

    def test_resetea_bloqueada_y_contadores_de_una_cuenta_bloqueada(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.bloqueada = True
        usuario.intentos_fallidos_login = 3
        usuario.intentos_fallidos_password = 2

        usuario.resetear_password("hash-nuevo")

        assert usuario.bloqueada is False
        assert usuario.intentos_fallidos_login == 0
        assert usuario.intentos_fallidos_password == 0

    def test_devuelve_true_si_estaba_bloqueada(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.bloqueada = True

        resultado = usuario.resetear_password("hash-nuevo")

        assert resultado is True

    def test_devuelve_false_si_no_estaba_bloqueada(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        resultado = usuario.resetear_password("hash-nuevo")

        assert resultado is False

    def test_resetea_contadores_de_una_cuenta_activa_tambien(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.intentos_fallidos_login = 2

        usuario.resetear_password("hash-nuevo")

        assert usuario.bloqueada is False
        assert usuario.intentos_fallidos_login == 0


class TestUsuarioCambiarPassword:
    def test_actualiza_el_hash(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash-viejo", TipoPerfil.DOCENTE)

        usuario.cambiar_password("hash-nuevo")

        assert usuario.password_hash == "hash-nuevo"

    def test_resetea_intentos_fallidos_password(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.intentos_fallidos_password = 2

        usuario.cambiar_password("hash-nuevo")

        assert usuario.intentos_fallidos_password == 0

    def test_no_toca_intentos_fallidos_login_ni_bloqueada(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.intentos_fallidos_login = 1

        usuario.cambiar_password("hash-nuevo")

        assert usuario.intentos_fallidos_login == 1
        assert usuario.bloqueada is False


class TestUsuarioRecuperarPassword:
    def test_actualiza_el_hash(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash-viejo", TipoPerfil.DOCENTE)

        usuario.recuperar_password("hash-nuevo")

        assert usuario.password_hash == "hash-nuevo"

    def test_desbloquea_una_cuenta_bloqueada_y_devuelve_true(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.bloqueada = True

        estaba_bloqueada = usuario.recuperar_password("hash-nuevo")

        assert estaba_bloqueada is True
        assert usuario.bloqueada is False

    def test_devuelve_false_si_la_cuenta_no_estaba_bloqueada(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        assert usuario.recuperar_password("hash-nuevo") is False

    def test_resetea_los_contadores_y_el_bloqueo_temporal(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.intentos_fallidos_login = 2
        usuario.intentos_fallidos_password = 1
        usuario.bloqueada_hasta = datetime.now(UTC) + timedelta(minutes=5)

        usuario.recuperar_password("hash-nuevo")

        assert usuario.intentos_fallidos_login == 0
        assert usuario.intentos_fallidos_password == 0
        assert usuario.bloqueada_hasta is None

    def test_no_reactiva_una_cuenta_deshabilitada(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.deshabilitada = True

        usuario.recuperar_password("hash-nuevo")

        assert usuario.deshabilitada is True


class TestUsuarioRegistrarFalloCambioPassword:
    def test_fija_el_total_que_devuelve_el_almacenamiento(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        usuario.registrar_fallo_cambio_password(1)

        assert usuario.intentos_fallidos_password == 1
        assert usuario.bloqueada is False

    def test_no_bloquea_antes_del_tercer_fallo(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        resultado = usuario.registrar_fallo_cambio_password(2)

        assert resultado is False
        assert usuario.bloqueada is False

    def test_tercer_fallo_devuelve_true_y_deja_el_bloqueo_al_llamador(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        resultado = usuario.registrar_fallo_cambio_password(3)

        assert resultado is True
        assert usuario.bloqueada is False
        assert usuario.intentos_fallidos_password == 3

    def test_una_rafaga_puede_devolver_mas_del_umbral(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        assert usuario.registrar_fallo_cambio_password(30) is True


class TestRegistrarFalloLogin:
    def test_devuelve_si_alcanzo_el_umbral(self):
        from src.identidad.entities.bloqueo_cuenta import (
            intentos_restantes_login,
            registrar_fallo_login,
        )

        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        assert registrar_fallo_login(usuario, 2) is False
        assert intentos_restantes_login(usuario) == 1
        assert registrar_fallo_login(usuario, 3) is True
        assert intentos_restantes_login(usuario) == 0
        assert usuario.intentos_fallidos_login == 3


class TestUsuarioIntentosRestantesCambioPassword:
    def test_sin_fallos_devuelve_el_maximo(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)

        assert usuario.intentos_restantes_cambio_password() == 3

    def test_descuenta_por_cada_fallo_registrado(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.intentos_fallidos_password = 2

        assert usuario.intentos_restantes_cambio_password() == 1

    def test_nunca_es_negativo_tras_el_bloqueo(self):
        usuario = Usuario.crear("Ana", "ana@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        usuario.intentos_fallidos_password = 3

        assert usuario.intentos_restantes_cambio_password() == 0
