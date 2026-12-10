"""Ejecuta la entrega local con python -m src.entrega."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from src.entrega.almacen import cargar
from src.entrega.analitica import analizar
from src.entrega.datos import escribir_json, extraer, sha256
from src.entrega.pronostico import evaluar


def ejecutar(origen: Path, salida: Path) -> None:
    salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".mineria-", dir=salida) as temporal:
        work = Path(temporal)
        datos = work / "03_DATOS"
        analisis = work / "06_BUSINESS_ANALYTICS"
        modelos = work / "07_MACHINE_LEARNING"
        datos.mkdir()
        analisis.mkdir()
        modelos.mkdir()
        df = extraer(origen, work, datos)
        registros = cargar(df, datos / "mineria.sqlite", datos)
        evaluar(registros, modelos)
        analizar(registros, analisis, modelos)
        files = sorted(
            item
            for folder in (datos, analisis, modelos)
            for item in folder.rglob("*")
            if item.is_file()
        )
        manifest = {item.relative_to(work).as_posix(): sha256(item) for item in files}
        for item in files:
            final = salida / item.relative_to(work)
            final.parent.mkdir(parents=True, exist_ok=True)
            item.replace(final)
        escribir_json(salida / "Manifiesto_Ejecucion.json", manifest)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--origen",
        type=Path,
        default=Path("data/raw/DatosProduccionMinera2001-2025.xlsx"),
    )
    parser.add_argument("--salida", type=Path, default=Path("../ENTREGA_FINAL"))
    args = parser.parse_args()
    ejecutar(args.origen.resolve(strict=True), args.salida.resolve())


if __name__ == "__main__":
    main()
