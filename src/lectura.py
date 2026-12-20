"""Lectura y etiquetado de la base pública de la II ENUT 2023 (INE Chile)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

SEXO_LABELS: dict[int, str] = {
    1: "Hombre",
    2: "Mujer",
}

REGION_ORD_LABELS: dict[int, str] = {
    1: "Arica y Parinacota",
    2: "Tarapacá",
    3: "Antofagasta",
    4: "Atacama",
    5: "Coquimbo",
    6: "Valparaíso",
    7: "Metropolitana",
    8: "O'Higgins",
    9: "Maule",
    10: "Ñuble",
    11: "Biobío",
    12: "La Araucanía",
    13: "Los Ríos",
    14: "Los Lagos",
    15: "Aysén",
    16: "Magallanes",
}

TR_EDAD_LABELS: dict[int, str] = {
    1: "12-24",
    2: "25-45",
    3: "46-65",
    4: "66+",
}

CAE_LABELS: dict[int, str] = {
    1: "Menor de 15 años",
    2: "Ocupado",
    3: "Desocupado",
    4: "Fuera de la Fuerza de Trabajo",
}


def leer_enut(data_path: Path) -> pd.DataFrame:
    """Lee un archivo ``.rds``, ``.RData``, ``.csv`` o ``.dta`` como DataFrame."""
    suffix = data_path.suffix.lower()
    if suffix in (".rds", ".rdata"):
        import pyreadr

        result = pyreadr.read_r(str(data_path))
        if not result:
            raise ValueError(f"El archivo {data_path.name} no contiene tablas legibles.")
        df = next(iter(result.values()))
        return df.copy()
    if suffix == ".csv":
        return pd.read_csv(data_path, low_memory=False)
    if suffix == ".dta":
        return pd.read_stata(data_path, convert_categoricals=False)
    raise ValueError(f"Formato no soportado: {data_path.name}")


def etiqueta_codigo(serie: pd.Series, mapa: dict[int, str]) -> pd.Series:
    """Convierte códigos numéricos a etiquetas en español preservando nulos."""
    return serie.map(lambda v: mapa.get(int(v)) if pd.notna(v) and int(v) in mapa else None)
