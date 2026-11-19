"""Conversión por lotes: todos los PDFs de una carpeta a imágenes (una por página) o Markdown."""

from __future__ import annotations

from pathlib import Path

from src.converter import convert_page, convert_pdf_to_md, get_page_count


def convert_all_pdfs(
    input_dir: Path,
    output_dir: Path,
    output_format: str = "png",
    dpi: int = 200,
) -> tuple[int, int]:
    """Convierte todos los PDFs en input_dir a imágenes o Markdown en output_dir.

    Args:
        input_dir: Carpeta con archivos PDF.
        output_dir: Carpeta donde se guardarán las imágenes o archivos MD.
        output_format: "png", "jpg" o "md".
        dpi: Resolución en DPI.

    Returns:
        Tupla (ok, fail) con el conteo de elementos generados y fallidos.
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
            if output_format == "md":
                # Modo Markdown: convertir toda la página a texto
                output_filename = f"{base_name}_p{page_num}.md"
                output_path = output_dir / output_filename

                try:
                    # Usar convert_pdf_to_md que toma todo el PDF; extraemos solo la página
                    # Llamada sencilla: generar MD para esta página
                    from src.converter import convert_page_to_md

                    md = convert_page_to_md(pdf_file, page_num)
                    if md.strip():
                        output_path.write_text(md, encoding="utf-8")
                        total_ok += 1
                    else:
                        total_fail += 1
                except Exception:
                    total_fail += 1
            else:
                # Modo imagen (PNG/JPG) - código original
                output_filename = f"{base_name}_p{page_num}.{output_format}"
                output_path = output_dir / output_filename

                try:
                    convert_page(pdf_file, page_num, output_path, output_format, dpi)
                    total_ok += 1
                except Exception:
                    total_fail += 1

    return total_ok, total_fail