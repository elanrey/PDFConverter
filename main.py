#!/usr/bin/env python3
"""Punto de entrada único para PDF Converter.

Uso:
    python main.py documento.pdf                    # convierte página 1
    python main.py documento.pdf -p 3               # página 3
    python main.py documento.pdf -p all             # todas las páginas
    python main.py batch                            # convierte TODOS los PDFs de pdf/ a img/
    python main.py batch -f jpg -d 300              # JPG, 300 DPI

Con uv:
    uv run main.py documento.pdf
    uv run main.py batch
"""

import sys
from pathlib import Path

# Añadir src al path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from src.cli import run_cli
from src.batch import convert_all_pdfs


def batch_main(argv: list[str] | None = None) -> int:
    """Punto de entrada para conversión por lotes."""
    import argparse

    parser = argparse.ArgumentParser(
        prog="pdf-converter batch",
        description="Convierte todos los PDFs de una carpeta a imágenes (una por página).",
    )
    parser.add_argument(
        "-i", "--input-dir", default="pdf", metavar="DIR",
        help="carpeta con PDFs de entrada (por defecto: pdf/)",
    )
    parser.add_argument(
        "-o", "--output-dir", default="img", metavar="DIR",
        help="carpeta de salida para imágenes (por defecto: img/)",
    )
    parser.add_argument(
        "-f", "--format", choices=("png", "jpg", "md"), default="png",
        help="formato de salida (por defecto: png)",
    )
    parser.add_argument(
        "-d", "--dpi", type=int, default=200, metavar="N",
        help="resolución en DPI, 72-600 (por defecto: 200)",
    )
    args = parser.parse_args(argv)

    if not (72 <= args.dpi <= 600):
        print("Error: el DPI debe estar entre 72 y 600.", file=sys.stderr)
        return 1

    print(f"PDFs en: {args.input_dir}/")
    print(f"Salida en: {args.output_dir}/")
    print(f"Formato: {args.format.upper()} · {args.dpi} DPI")
    print()

    try:
        ok, fail = convert_all_pdfs(
            Path(args.input_dir),
            Path(args.output_dir),
            args.format,
            args.dpi,
        )
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("=" * 40)
    print(f"Listo: {ok} imagen(es) generada(s)" + (f", {fail} con error." if fail else "."))
    return 0 if fail == 0 else 1


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "batch":
        return batch_main(sys.argv[2:])
    return run_cli(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())