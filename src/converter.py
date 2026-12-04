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
def _get_text_font_info(page) -> list[tuple[str, float]]:
    """Extrae texto de una página con información de fuente y tamaño."""
    text_dict = page.get_text("dict")
    results = []
    for block in text_dict.get("blocks", []):
        if block.get("type") != 0:  # texto
            continue
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                text = span["text"].strip()
                if text:
                    size = span["size"]
                    results.append((text, size))
    return results


def convert_page_to_md(
    pdf_path: str | Path,
    page_number: int,
) -> str:
    """Convierte una página (1-based) de un PDF a texto formateado en Markdown.

    Detecta encabezados basándose en el tamaño de la fuente: texto más grande
    se formatea como encabezado (#), el resto como párrafo.

    Args:
        pdf_path: Ruta del archivo PDF de origen.
        page_number: Número de página a convertir (empieza en 1).

    Returns:
        Cadena de texto con el contenido en Markdown.
    """
    with pymupdf.open(str(pdf_path)) as doc:
        if page_number < 1 or page_number > doc.page_count:
            raise IndexError(
                f"Página {page_number} fuera de rango "
                f"(el PDF tiene {doc.page_count} páginas)."
            )
        page = doc.load_page(page_number - 1)
        spans = _get_text_font_info(page)

        if not spans:
            return ""

        # Determinar umbral de tamaño para encabezado (enfoque maximal: más texto)
        # Usamos percentil 25 en lugar de avg+stddev para incluir más texto
        sizes = [s for _, s in spans]
        if sizes:
            sorted_sizes = sorted(sizes)
            idx = int(len(sorted_sizes) * 0.25)  # 25th percentile - umbral bajo
            idx = max(idx, 0)  # Safety check
            header_threshold = sorted_sizes[idx]
        else:
            header_threshold = 12

        # Construir Markdown agrupando por líneas
        md_lines: list[str] = []
        current_line: list[str] = []
        current_size = None

        for text, size in spans:
            if current_size is None:
                current_size = size
                current_line = [text]
            elif abs(size - current_size) < 2:
                # Mismo tamaño de fuente → misma línea
                current_line.append(text)
            else:
                # Nueva línea - procesar la anterior
                line_text = " ".join(current_line)
                if current_size >= header_threshold:
                    md_lines.append(f"# {line_text}")
                else:
                    md_lines.append(line_text)
                current_size = size
                current_line = [text]

        # Última línea
        if current_line:
            line_text = " ".join(current_line)
            if current_size >= header_threshold:
                md_lines.append(f"# {line_text}")
            else:
                md_lines.append(line_text)

        return "\n\n".join(md_lines)


def _get_md_filename(pdf_path: str | Path) -> str:
    """Deriva el nombre de archivo Markdown desde la ruta del PDF.
    
    Ejemplos:
    - 'pdf/documento.pdf' → 'documento.md'
    - 'C:/files/test.pdf' → 'test.md'
    """
    path = Path(pdf_path)
    stem = path.stem  # nombre sin extensión
    # Reemplazar caracteres no deseados para nombres de archivo
    safe_name = stem.replace(" ", "_").replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ñ", "n")
    return f"{safe_name}.md"


def convert_pdf_to_md(
    pdf_path: str | Path,
    output_path: str | Path | None = None,
) -> dict[str, str]:
    """Convierte todas las páginas de un PDF a un diccionario de Markdown por página.

    Args:
        pdf_path: Ruta del archivo PDF de origen.
        output_path: Ruta opcional donde guardar el MD. 
                     Si es una carpeta, se usará el nombre derivado del PDF.
                     Si es None, no se guarda archivo (solo devuelve diccionario).

    Returns:
        Diccionario {número_página: markdown_texto}.
    """
    results: dict[str, str] = {}
    with pymupdf.open(str(pdf_path)) as doc:
        for page_num in range(1, doc.page_count + 1):
            md = convert_page_to_md(pdf_path, page_num)
            results[str(page_num)] = md

    if output_path:
        out = Path(output_path)
        # Si output_path es un directorio existente, derivar nombre del PDF
        if out.is_dir():
            md_name = _get_md_filename(pdf_path)
            out = out / md_name
        # Asegurar que el directorio padre exista
        out.parent.mkdir(parents=True, exist_ok=True)
        # Concatenar todas las páginas con separadores
        all_md_parts = []
        for k, v in results.items():
            all_md_parts.append(f"## Página {k}")
            all_md_parts.append(v)
        all_md = "\n---\n\n".join(all_md_parts)
        out.write_text(all_md, encoding="utf-8")

    return results


def extract_md_iterative(pdf_path, page_number, mode="maximal"):
    """
    Extrae Markdown de forma iterativa con diferentes configuraciones.
    
    Modos disponibles:
    - "maximal": Incluye el mayor porcentaje de texto posible (percentil 25)
      Ideal para capturar todo el contenido, incluso texto pequeño o menos importante.
      El agente puede después filtrar o seleccionar qué parte usar.
    
    - "structured": Solo incluye texto relevante (percentil 75) con buena formateo.
      Mejor para output limpio y profesional, pero puede faltar algo de contenido.
    
    Args:
        pdf_path: Ruta del archivo PDF
        page_number: Número de página (1-based)
        mode: "maximal" o "structured"
    
    Returns:
        String con el Markdown extraído en el modo especificado
    """
    with pymupdf.open(str(pdf_path)) as doc:
        if page_number < 1 or page_number > doc.page_count:
            raise IndexError(
                f"Página {page_number} fuera de rango "
                f"(el PDF tiene {doc.page_count} páginas)."
            )
        page = doc.load_page(page_number - 1)
        spans_raw = _get_text_font_info(page)
    
    # Ordenar por posición para mejor flujo de lectura
    spans = _sort_spans_by_position(spans_raw)
    
    if not spans:
        return "" if mode == "maximal" else ""
    
    # Configurar umbral y tamaño mínimo según el modo
    if mode == "maximal":
        # Umbral bajo: percentil 25 - incluye más texto
        sorted_sizes = sorted([s[1] for s in spans])
        idx = int(len(sorted_sizes) * 0.25)
        idx = max(idx, 0)
        threshold = sorted_sizes[idx]
        min_size = 6  # Incluir incluso texto muy pequeño
        mode_name = "Maximal (mayor cobertura)"
    else:  # structured
        # Umbral alto: percentil 75 - solo texto relevante
        sorted_sizes = sorted([s[1] for s in spans])
        idx = int(len(sorted_sizes) * 0.75)
        idx = min(idx, len(sorted_sizes) - 1)
        threshold = sorted_sizes[idx]
        min_size = 8  # Solo texto de tamaño razonable
        mode_name = "Structured (texto relevante)"
    
    # Filtrar spans por tamaño mínimo
    filtered = [(t, s, x, y) for t, s, x, y in spans if s >= min_size]
    
    if not filtered:
        # Fallback: usar todos los spans si el filtrado quitó todo
        filtered = spans
    
    # Construir Markdown agrupando por líneas (misma posición Y cercana)
    md_lines: list[str] = []
    current_line: list[str] = []
    current_size = None
    current_y = None
    
    for text, size, x, y in filtered:
        # Nueva línea si la posición Y cambia significativamente
        if current_y is not None and abs(y - current_y) > 3:
            # Procesar línea anterior
            if current_line:
                line_text = " ".join(current_line)
                if current_size and current_size >= threshold:
                    md_lines.append(f"# {line_text}")
                else:
                    md_lines.append(line_text)
            current_line = []
            current_size = None
            current_y = None
        
        # Empezar o continuar línea actual
        if current_size is None:
            current_size = size
            current_y = y
            current_line = [text]
        elif abs(size - current_size) < 2 and abs(y - current_y) <= 3:
            # Mismo tamaño de fuente Y posición Y similar → misma línea
            current_line.append(text)
        else:
            # Nueva línea - procesar la anterior
            if current_line:
                line_text = " ".join(current_line)
                if current_size and current_size >= threshold:
                    md_lines.append(f"# {line_text}")
                else:
                    md_lines.append(line_text)
            current_size = size
            current_y = y
            current_line = [text]
    
    # Última línea
    if current_line:
        line_text = " ".join(current_line)
        if current_size and current_size >= threshold:
            md_lines.append(f"# {line_text}")
        else:
            md_lines.append(line_text)
    
    result = "\n\n".join(md_lines)
    
    return result


def is_image_based_pdf(pdf_path: str | Path) -> bool:
    """Detectar si un PDF es basado en imágenes (sin texto extraíble).
    
    Esta función usa PyMuPDF para extraer texto del PDF.
    Si no se encuentra texto extraíble, el PDF probablemente es un scan/imagen.
    
    Args:
        pdf_path: Ruta del archivo PDF a verificar.
    
    Returns:
        True si el PDF es basado en imágenes, False si tiene texto seleccionable.
    """
    try:
        with pymupdf.open(str(pdf_path)) as doc:
            # Verificar la primera página
            page = doc.load_page(0)
            text = page.get_text()
            # Si hay muy poco texto (< 10 chars), es probable que sea imagen
            return len(text.strip()) < 10
    except Exception:
        # Si hay error al abrir, asumimos que necesita revisión
        return True


def get_pdf_text_status(pdf_path: str | Path) -> dict:
    """Obtener el estado del texto de un PDF.
    
    Analiza cuánto texto se puede extraer y si el PDF requiere OCR.
    
    Args:
        pdf_path: Ruta del archivo PDF a analizar.
    
    Returns:
        Diccionario con el estado del PDF:
        - "has_text": bool - si hay texto extraíble
        - "text_length": int - número de caracteres de texto
        - "needs_ocr": bool - si requiere OCR
        - "page_count": int - número de páginas
    """
    try:
        with pymupdf.open(str(pdf_path)) as doc:
            pages_info = []
            total_text = 0
            
            for i in range(doc.page_count):
                page = doc.load_page(i)
                text = page.get_text()
                text_len = len(text.strip())
                total_text += text_len
                pages_info.append({
                    "page": i + 1,
                    "text_chars": text_len,
                    "has_text": text_len > 5
                })
            
            # Un PDF necesita OCR si la mayoría de páginas tienen poco texto
            pages_needing_ocr = sum(1 for p in pages_info if not p["has_text"])
            needs_ocr = pages_needing_ocr > doc.page_count * 0.5
            
            return {
                "has_text": total_text > 10,
                "text_length": total_text,
                "needs_ocr": needs_ocr,
                "page_count": doc.page_count,
                "pages_info": pages_info
            }
    except Exception as e:
        return {
            "has_text": False,
            "text_length": 0,
            "needs_ocr": True,
            "page_count": 0,
            "error": str(e)
        }
