"""Parser de selecciones de páginas: "3", "1-5,8", "all"."""

from __future__ import annotations


def parse_pages(spec: str, total: int) -> list[int]:
    """Convierte una especificación de páginas en una lista de números (1-based).

    Acepta:
        "3"        → [3]
        "1-5,8"    → [1, 2, 3, 4, 5, 8]
        "all"      → [1, 2, ..., total]

    Raises:
        ValueError: si la especificación es inválida o está fuera de rango.
    """
    spec = spec.strip().lower()
    if spec in ("all", "todas", "*"):
        return list(range(1, total + 1))

    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, _, end_s = part.partition("-")
            try:
                start, end = int(start_s), int(end_s)
            except ValueError:
                raise ValueError(f"Rango inválido: '{part}'.") from None
            if start < 1 or end > total or start > end:
                raise ValueError(
                    f"Rango '{part}' fuera de rango (el PDF tiene {total} páginas)."
                )
            pages.update(range(start, end + 1))
        else:
            try:
                page = int(part)
            except ValueError:
                raise ValueError(f"Página inválida: '{part}'.") from None
            if page < 1 or page > total:
                raise ValueError(
                    f"Página {page} fuera de rango (el PDF tiene {total} páginas)."
                )
            pages.add(page)

    if not pages:
        raise ValueError("No se especificó ninguna página.")
    return sorted(pages)