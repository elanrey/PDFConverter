"""Funciones core para conversión de PDF a imágenes (PNG/JPG)."""

from __future__ import annotations

from pathlib import Path

import pymupdf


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
