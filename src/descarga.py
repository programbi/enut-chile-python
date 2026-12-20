"""Descarga atómica con caché local de la base pública de la II ENUT 2023 (INE Chile)."""

from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
INPUT_DIR = ROOT / "input"

URLS_ENUT: dict[str, str] = {
    "2023": (
        "https://www.ine.gob.cl/docs/default-source/uso-del-tiempo-tiempo-libre/"
        "bbdd/ii-enut/250403-ii-enut-bdd-r-v2.zip"
    ),
    "2015": (
        "https://www.ine.gob.cl/docs/default-source/uso-del-tiempo-tiempo-libre/"
        "bbdd/documentos/base_datos_enut_csv.zip"
    ),
}

DATA_EXTENSIONS = (".rds", ".rdata", ".csv", ".dta")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_extracted_data(dest_dir: Path) -> Path | None:
    if not dest_dir.exists():
        return None
    for ext in DATA_EXTENSIONS:
        matches = sorted(
            p for p in dest_dir.rglob("*") if p.is_file() and p.suffix.lower() == ext
        )
        if matches:
            return max(matches, key=lambda p: p.stat().st_size)
    return None


def descargar_enut(
    periodo: str = "2023",
    forzar: bool = False,
    input_dir: Path | None = None,
    timeout: int = 120,
) -> Path:
    """Descarga y extrae la base de datos ENUT usando caché local.

    Si ya existe el archivo extraído y ``forzar`` es ``False``, reutiliza la
    copia local sin volver a descargar. Usa escritura atómica ``.part`` para
    evitar dejar archivos incompletos.
    """
    if periodo not in URLS_ENUT:
        raise ValueError(
            f"Periodo no soportado: {periodo!r}. Opciones válidas: {list(URLS_ENUT)}."
        )

    base_dir = (input_dir or INPUT_DIR) / periodo
    base_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = base_dir / "manifest.json"
    zip_path = base_dir / f"enut_{periodo}.zip"

    cached = _find_extracted_data(base_dir)
    if cached and not forzar and manifest_path.exists():
        print(f"[cache] Usando base local existente: {cached.name}")
        return cached

    url = URLS_ENUT[periodo]
    part_path = zip_path.with_suffix(".zip.part")
    print(f"[descarga] Descargando ENUT {periodo} desde {url} ...")

    try:
        with requests.get(url, stream=True, timeout=timeout) as resp:
            resp.raise_for_status()
            with part_path.open("wb") as fh:
                for chunk in resp.iter_content(chunk_size=1024 * 256):
                    if chunk:
                        fh.write(chunk)
        part_path.replace(zip_path)
    except Exception:
        if part_path.exists():
            part_path.unlink(missing_ok=True)
        raise

    print(f"[descarga] Extrayendo {zip_path.name} ...")
    extract_dir = base_dir / "raw"
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_dir)

    data_file = _find_extracted_data(extract_dir)
    if data_file is None:
        raise FileNotFoundError(
            f"No se encontró un archivo de datos ({DATA_EXTENSIONS}) dentro de {zip_path.name}."
        )

    manifest = {
        "periodo": periodo,
        "url": url,
        "zip_file": zip_path.name,
        "zip_bytes": zip_path.stat().st_size,
        "zip_sha256": _sha256_file(zip_path),
        "data_file": str(data_file.relative_to(base_dir)),
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[descarga] Listo: {data_file.name} ({data_file.stat().st_size / 1e6:.1f} MB)")
    return data_file
