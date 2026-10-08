"""Conversión por lotes: todos los PDFs de una carpeta a imágenes (una por página)."""

from __future__ import annotations

from pathlib import Path

from src.converter import convert_page, get_page_count


def convert_all_pdfs(
    input_dir: Path,
    output_dir: Path,
    output_format: str = "png",
    dpi: int = 200,
) -> tuple[int, int]:
    """Convierte todos los PDFs en input_dir a imágenes en output_dir.

    Args:
        input_dir: Carpeta con archivos PDF.
        output_dir: Carpeta donde se guardarán las imágenes.
        output_format: "png" o "jpg".
        dpi: Resolución en DPI.

    Returns:
        Tupla (ok, fail) con el conteo de imágenes generadas y fallidas.
    """
    if not input_dir.is_dir():
        raise FileNotFoundError(f"La carpeta de entrada '{input_dir}' no existe.")

    pdf_files = sorted(input_dir.glob("*.pdf"))
    if not pdf_files:
        return 0, 0

    output_dir.mkdir(parents=True, exist_ok=True)

    total_ok = 0
    total_fail = 0

    for pdf_file in pdf_files:
        try:
            page_count = get_page_count(pdf_file)
        except Exception:
            total_fail += 1
            continue

        base_name = pdf_file.stem

        for page_num in range(1, page_count + 1):
            output_filename = f"{base_name}_p{page_num}.{output_format}"
            output_path = output_dir / output_filename

            try:
                convert_page(pdf_file, page_num, output_path, output_format, dpi)
                total_ok += 1
            except Exception:
                total_fail += 1

    return total_ok, total_fail