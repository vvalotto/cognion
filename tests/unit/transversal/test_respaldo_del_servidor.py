"""Copias mensuales y copia fuera del servidor en `deploy/servidor/` (`ADR-035`)."""

from __future__ import annotations

import os
import shutil
import stat
import time
from pathlib import Path

import pytest

from tests.unit.inc10._servidor import correr, preparar

MARCA = "ultima-copia-externa"


def _viejos(carpeta: Path, *fechas: str) -> None:
    destino = carpeta / "respaldos"
    destino.mkdir(exist_ok=True)
    for fecha in fechas:
        (destino / f"cognion-{fecha}.dump").write_bytes(b"PGDMP-viejo")
        (destino / f"cognion-{fecha}.dump.sha256").write_text("x")


def _anteriores(carpeta: Path) -> list[str]:
    """Fechas de los respaldos sembrados que sobrevivieron (sin el que se acaba de hacer)."""
    nombres = sorted(p.name for p in (carpeta / "respaldos").glob("cognion-*.dump"))
    return [n.removeprefix("cognion-")[:8] for n in nombres[:-1]]


def _rsync_falso(tmp_path: Path, codigo: int = 0) -> Path:
    """Un `rsync` que anota sus argumentos y el `ssh` que usaría."""
    anotado = tmp_path / "rsync.txt"
    falso = tmp_path / "bin" / "rsync"
    falso.write_text(
        f'#!/bin/sh\necho "$@" >> "{anotado}"\necho "RSH=$RSYNC_RSH" >> "{anotado}"\n'
        f"exit {codigo}\n"
    )
    falso.chmod(falso.stat().st_mode | stat.S_IXUSR)
    return anotado


class TestRotacionMensual:
    def test_conserva_la_primera_copia_de_cada_mes_ademas_de_las_ultimas(
        self, tmp_path: Path
    ) -> None:
        carpeta = preparar(tmp_path)
        _viejos(
            carpeta,
            "20200105-030000",
            "20200120-030000",
            "20200201-030000",
            "20200215-030000",
            "20200301-030000",
        )

        r = correr(tmp_path, carpeta, "respaldar.sh", COGNION_RESPALDOS_N=1)

        assert r.returncode == 0, r.stderr
        assert _anteriores(carpeta) == ["20200105", "20200201", "20200301"]
        assert not (carpeta / "respaldos" / "cognion-20200120-030000.dump.sha256").exists()

    def test_las_copias_mensuales_se_limitan_a_los_ultimos_doce_meses(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)
        _viejos(carpeta, *(f"2020{mes:02d}01-030000" for mes in range(1, 13)), "20210101-030000")

        correr(tmp_path, carpeta, "respaldar.sh", COGNION_RESPALDOS_N=1)

        # Los 12 meses más recientes con copias: el actual y los 11 anteriores sembrados.
        assert _anteriores(carpeta) == [f"2020{mes:02d}01" for mes in range(3, 13)] + ["20210101"]

    def test_rechaza_una_cantidad_de_meses_invalida(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)

        r = correr(tmp_path, carpeta, "respaldar.sh", COGNION_RESPALDOS_MESES="doce")

        assert r.returncode != 0 and "COGNION_RESPALDOS_MESES" in r.stderr


class TestCopiaExterna:
    @pytest.mark.skipif(shutil.which("rsync") is None, reason="sin rsync en esta máquina")
    def test_copia_el_dump_y_su_hash_a_una_carpeta_sin_borrar_nada(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)
        (tmp_path / "bin" / "rsync").symlink_to(shutil.which("rsync"))
        externo = tmp_path / "externo"
        externo.mkdir()
        (externo / "cognion-20190101-000000.dump").write_bytes(b"de-antes")

        # El destino de la prueba está en el mismo disco: se permite a propósito.
        r = correr(
            tmp_path,
            carpeta,
            "respaldar.sh",
            COGNION_COPIA_DESTINO=externo,
            COGNION_COPIA_MISMO_DISCO="si",
        )

        assert r.returncode == 0, r.stderr
        (local,) = (carpeta / "respaldos").glob("cognion-*.dump")
        assert (externo / local.name).read_bytes() == local.read_bytes()
        assert (externo / f"{local.name}.sha256").exists()
        assert (externo / "cognion-20190101-000000.dump").exists()
        assert (carpeta / "respaldos" / MARCA).read_text().strip() == local.name

    def test_toma_el_destino_del_env_y_usa_ssh_sin_preguntas(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path, env="COGNION_COPIA_DESTINO=yo@otro:/srv/copias\n")
        anotado = _rsync_falso(tmp_path)

        r = correr(tmp_path, carpeta, "respaldar.sh")

        assert r.returncode == 0, r.stderr
        texto = anotado.read_text()
        assert "yo@otro:/srv/copias/" in texto and ".sha256" in texto
        assert "BatchMode=yes" in texto
        assert "--delete" not in texto

    def test_si_la_copia_falla_queda_el_respaldo_local_y_se_avisa(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)
        _rsync_falso(tmp_path, codigo=12)

        r = correr(tmp_path, carpeta, "respaldar.sh", COGNION_COPIA_DESTINO="yo@otro:/srv")

        assert r.returncode == 0  # no frena el despliegue, que respalda antes de migrar
        assert "la copia externa falló" in r.stderr
        assert list((carpeta / "respaldos").glob("cognion-*.dump"))
        assert not (carpeta / "respaldos" / MARCA).exists()

    def test_una_carpeta_que_no_existe_no_se_crea(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)
        anotado = _rsync_falso(tmp_path)
        disco = tmp_path / "disco-sin-montar"

        r = correr(tmp_path, carpeta, "respaldar.sh", COGNION_COPIA_DESTINO=disco)

        assert r.returncode == 0
        assert "la copia externa falló" in r.stderr
        assert not disco.exists() and not anotado.exists()

    def test_una_carpeta_en_el_mismo_disco_no_cuenta_como_copia_externa(
        self, tmp_path: Path
    ) -> None:
        """Con el disco externo desmontado, su punto de montaje sigue existiendo en el disco local."""
        carpeta = preparar(tmp_path)
        anotado = _rsync_falso(tmp_path)
        punto_de_montaje = tmp_path / "respaldo-montado"
        punto_de_montaje.mkdir()

        r = correr(tmp_path, carpeta, "respaldar.sh", COGNION_COPIA_DESTINO=punto_de_montaje)

        assert r.returncode == 0
        assert "mismo disco" in r.stderr and "la copia externa falló" in r.stderr
        assert not anotado.exists() and not (carpeta / "respaldos" / MARCA).exists()

    def test_copia_tambien_los_respaldos_anteriores_que_hayan_faltado(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)
        _viejos(carpeta, "20260101-030000")
        anotado = _rsync_falso(tmp_path)

        correr(tmp_path, carpeta, "respaldar.sh", COGNION_COPIA_DESTINO="yo@otro:/srv")

        texto = anotado.read_text()
        assert "cognion-20260101-030000.dump " in texto
        assert "cognion-20260101-030000.dump.sha256" in texto
        assert "--timeout=" in texto

    def test_sin_destino_no_intenta_copiar(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)
        anotado = _rsync_falso(tmp_path)

        r = correr(tmp_path, carpeta, "respaldar.sh")

        assert r.returncode == 0, r.stderr
        assert not anotado.exists()


class TestEstadoInformaLaCopiaExterna:
    def test_sin_destino_configurado_avisa(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path)

        r = correr(tmp_path, carpeta, "cognion.sh", "estado")

        assert "AVISO: no hay destino para la copia externa" in r.stdout

    def test_con_destino_pero_sin_ninguna_copia_avisa(self, tmp_path: Path) -> None:
        carpeta = preparar(tmp_path, env="COGNION_COPIA_DESTINO=yo@otro:/srv\n")

        r = correr(tmp_path, carpeta, "cognion.sh", "estado")

        assert "AVISO: todavía no se hizo ninguna copia externa" in r.stdout

    @pytest.mark.parametrize(("horas", "vencida"), [(2, False), (50, True)])
    def test_informa_la_antiguedad_de_la_ultima_copia(
        self, tmp_path: Path, horas: int, vencida: bool
    ) -> None:
        carpeta = preparar(tmp_path, env="COGNION_COPIA_DESTINO=yo@otro:/srv\n")
        (carpeta / "respaldos").mkdir()
        marca = carpeta / "respaldos" / MARCA
        marca.write_text("cognion-x.dump\n")
        antes = time.time() - horas * 3600
        os.utime(marca, (antes, antes))

        r = correr(tmp_path, carpeta, "cognion.sh", "estado")

        assert f"Copia externa:    hace {horas} h" in r.stdout
        assert ("AVISO: la última copia externa" in r.stdout) is vencida
