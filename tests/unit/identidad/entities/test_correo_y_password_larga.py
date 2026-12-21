"""`US-RT-04`: el correo se normaliza y valida, y la contraseña tiene un máximo de 72 bytes."""

import pytest

from src.identidad.entities.email import normalizar_email
from src.identidad.entities.errors import EmailInvalido, PasswordDemasiadoLarga
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en

pytestmark = pytest.mark.historia("US-RT-04")


class TestNormalizarEmail:
    def test_pasa_a_minusculas_y_recorta(self):
        assert normalizar_email("  Ana@FIUNER.edu.ar ") == "ana@fiuner.edu.ar"

    @pytest.mark.parametrize(
        "invalido",
        ["ana.x.com", "ana@", "@x.com", "ana@x", "a na@x.com", "ana@x.", "", "a@b@c.com"],
    )
    def test_rechaza_lo_que_no_tiene_formato_de_correo(self, invalido):
        with pytest.raises(EmailInvalido):
            normalizar_email(invalido)

    def test_rechaza_mas_de_255_caracteres(self):
        with pytest.raises(EmailInvalido):
            normalizar_email("a" * 250 + "@x.com")


class TestUsuarioNormalizaElCorreo:
    def test_crear_guarda_el_correo_en_minusculas(self):
        usuario = Usuario.crear("Ana", "Ana@X.com", "hash", TipoPerfil.DOCENTE)

        assert usuario.email == "ana@x.com"

    def test_crear_estudiante_guarda_el_correo_en_minusculas(self):
        from uuid import uuid4

        usuario = estudiante_en("Ana", "ANA@X.COM", "hash", uuid4())

        assert usuario.email == "ana@x.com"

    def test_editar_datos_normaliza_y_valida(self):
        usuario = Usuario.crear("Ana", "ana@x.com", "hash", TipoPerfil.DOCENTE)

        usuario.editar_datos("Ana María", "Ana.Maria@X.com")
        assert usuario.email == "ana.maria@x.com"
        with pytest.raises(EmailInvalido):
            usuario.editar_datos("Ana", "sin-arroba")

    def test_crear_con_correo_invalido(self):
        with pytest.raises(EmailInvalido):
            Usuario.crear("Ana", "ana.x.com", "hash", TipoPerfil.DOCENTE)


class TestPasswordMaxima:
    def test_72_bytes_pasan(self):
        Usuario.validar_password_nueva("Aa1!" + "x" * 68)

    def test_mas_de_72_bytes_se_rechazan(self):
        with pytest.raises(PasswordDemasiadoLarga) as error:
            Usuario.validar_password_nueva("Aa1!" + "x" * 69)

        assert "72" in str(error.value)

    def test_cuenta_bytes_y_no_caracteres(self):
        # 40 letras «ñ» son 40 caracteres pero 80 bytes en UTF-8.
        with pytest.raises(PasswordDemasiadoLarga):
            Usuario.validar_password_nueva("Aa1!" + "ñ" * 40)

    def test_una_clave_demasiado_corta_sigue_dando_el_error_de_largo_minimo(self):
        from src.identidad.entities.errors import PasswordDemasiadoCorta

        with pytest.raises(PasswordDemasiadoCorta):
            Usuario.validar_password_nueva("Aa1!")


class TestHasherConClaveLarga:
    def test_verificar_una_clave_de_mas_de_72_bytes_es_falso_y_no_falla(self):
        hasher = BcryptPasswordHasher()
        hash_valido = hasher.hash("Clave-Correcta-123")

        assert hasher.verificar("x" * 84, hash_valido) is False
