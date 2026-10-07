"""Conversor de PDF a PNG/JPG por línea de comandos.

Usa PyMuPDF (pymupdf) para renderizar las páginas del PDF a imágenes.

Ejemplos:
    uv run pdf-converter documento.pdf                    # página 1 → PNG
    uv run pdf-converter documento.pdf -p 3               # página 3
    uv run pdf-converter documento.pdf -p 1-5,8           # varias páginas
    uv run pdf-converter documento.pdf -p all -f jpg      # todas, en JPG
    uv run pdf-converter documento.pdf -o salidas/ -d 300
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pymupdf

from pdf_converter.pages import parse_pages


def get_page_count(pdf_path: str | Path) -> int:
    """Devuelve el número de páginas de un PDF."""
    with pymupdf.open(str(pdf_path)) as doc:
        return doc.page_count


def convert_page(
    pdf_path: str | Path,
    page_number: int,
    output_path: str | Path,
    output_format: str = "png",
    dpi: int = 200,
) -> Path:
    """Convierte una página (1-based) de un PDF a PNG o JPG.

    Args:
        pdf_path: Ruta del archivo PDF de origen.
        page_number: Número de página a convertir (empieza en 1).
        output_path: Ruta donde se guardará la imagen de salida.
        output_format: "png" o "jpg".
        dpi: Resolución en puntos por pulgada (mayor = mejor calidad).

    Returns:
        La ruta de la imagen generada.
    """
    fmt = output_format.lower().lstrip(".").strip()
    if fmt not in ("png", "jpg", "jpeg"):
        raise ValueError("El formato debe ser 'png' o 'jpg'.")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    with pymupdf.open(str(pdf_path)) as doc:
        if page_number < 1 or page_number > doc.page_count:
            raise IndexError(
                f"Página {page_number} fuera de rango "
                f"(el PDF tiene {doc.page_count} páginas)."
            )
        page = doc.load_page(page_number - 1)
        pix = page.get_pixmap(dpi=dpi)

        if fmt in ("jpg", "jpeg"):
            # JPG no soporta transparencias; componemos sobre fondo blanco.
            bg = pymupdf.Pixmap(pymupdf.csRGB, pix)
            jpg_path = out.with_name(out.stem + ".jpg")
            bg.save(str(jpg_path))
            return jpg_path

        png_path = out.with_name(out.stem + ".png")
        pix.save(str(png_path))
        return png_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf-converter",
        description="Convierte páginas de un PDF a imágenes PNG o JPG.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Ejemplos:\n"
            "  pdf-converter doc.pdf                 página 1 → doc.png\n"
            "  pdf-converter doc.pdf -p 3            página 3 → doc_p3.png\n"
            "  pdf-converter doc.pdf -p 1-5,8        páginas 1,2,3,4,5 y 8\n"
            "  pdf-converter doc.pdf -p all -f jpg   todas las páginas en JPG\n"
        ),
    )
    parser.add_argument("pdf", help="ruta del archivo PDF a convertir")
    parser.add_argument(
        "-p", "--pages",
        default="1",
        help="página(s) a convertir: número, rango (2-5), lista (1,3,7) o 'all' (por defecto: 1)",
    )
    parser.add_argument(
        "-f", "--format",
        choices=("png", "jpg"),
        default="png",
        help="formato de salida (por defecto: png)",
    )
    parser.add_argument(
        "-d", "--dpi",
        type=int,
        default=200,
        metavar="N",
        help="resolución en DPI, 72-600 (por defecto: 200)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        default=".",
        metavar="DIR",
        help="carpeta de salida (por defecto: la actual)",
    )
    parser.add_argument(
        "-n", "--name",
        default=None,
        metavar="NOMBRE",
        help="nombre base de salida (por defecto: el nombre del PDF)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de la aplicación de texto. Devuelve el código de salida."""
    parser = build_parser()
    args = parser.parse_args(argv)

    pdf = Path(args.pdf)
    if not pdf.is_file():
        print(f"Error: no existe el archivo '{pdf}'.", file=sys.stderr)
        return 1

    try:
        total = get_page_count(pdf)
        pages = parse_pages(args.pages, total)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not (72 <= args.dpi <= 600):
        print("Error: el DPI debe estar entre 72 y 600.", file=sys.stderr)
        return 1

    out_dir = Path(args.output_dir)
    name = args.name or pdf.stem
    multiple = len(pages) > 1

    print(f"PDF: {pdf} ({total} página(s))")
    print(f"Páginas: {', '.join(str(p) for p in pages)}")
    print(f"Formato: {args.format.upper()} · {args.dpi} DPI → {out_dir}/")
    print()

    ok, fail = 0, 0
    for page in pages:
        suffix = f"_p{page}" if multiple else ""
        base_path = out_dir / f"{name}{suffix}.{args.format}"
        try:
            result = convert_page(pdf, page, base_path, args.format, args.dpi)
        except Exception as exc:  # noqa: BLE001
            print(f"  ✗ Página {page}: {exc}")
            fail += 1
            continue
        print(f"  ✓ Página {page} → {result} ({result.stat().st_size / 1024:.1f} KB)")
        ok += 1

    print()
    print(f"Listo: {ok} imagen(es) generada(s)" + (f", {fail} con error." if fail else "."))
    return 1 if fail and not ok else 0


if __name__ == "__main__":
    sys.exit(main())
