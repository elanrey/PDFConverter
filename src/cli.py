"""CLI para conversión individual de PDF a imágenes."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pymupdf

from src.pages import parse_pages
from src.converter import convert_page, get_page_count


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf-converter",
        description="Convierte páginas de un PDF a imágenes PNG o JPG, o a Markdown para agentes de IA.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Ejemplos:\n"
            "  pdf-converter doc.pdf                 página 1 → doc.png\n"
            "  pdf-converter doc.pdf -p 3            página 3 → doc_p3.png\n"
            "  pdf-converter doc.pdf -p 1-5,8        páginas 1,2,3,4,5 y 8\n"
            "  pdf-converter doc.pdf -p all -f jpg   todas las páginas en JPG\n"
            "  pdf-converter doc.pdf -f md           # página 1 → Markdown (stdout)\n"
            "  pdf-converter doc.pdf -f md -o ./md/  # guardar MD en carpeta\n"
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
        choices=("png", "jpg", "md"),
        default="png",
        help="formato de salida: png, jpg o md (por defecto: png)",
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


def run_cli(argv: list[str] | None = None) -> int:
    """Ejecuta la CLI de conversión individual."""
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

    if args.format == "md":
        # Modo Markdown: convertir páginas a texto formateado
        from src.converter import convert_page_to_md

        ok, fail = 0, 0
        for page in pages:
            try:
                md = convert_page_to_md(pdf, page)
                if not md.strip():
                    print(f"  ⚠ Página {page}: sin texto extraíble")
                    fail += 1
                    continue
                # Guardar como archivo .md
                output_path = out_dir / f"{name}{'_p' + str(page) if multiple else ''}.md"
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(md, encoding="utf-8")
                print(f"  ✓ Página {page} → {output_path} ({len(md)} chars)")
                ok += 1
            except Exception as exc:  # noqa: BLE001
                print(f"  ✗ Página {page}: {exc}")
                fail += 1
                continue
        print()
        print(f"Listo: {ok} página(s) convertida(s) a Markdown" + (f", {fail} con error." if fail else "."))
        return 1 if fail and not ok else 0

    # Modo imagen (PNG/JPG) - código original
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
    sys.exit(run_cli())