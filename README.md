# PDF Converter

Convierte páginas de un PDF a imágenes **PNG** o **JPG** desde la línea de comandos.

## Uso

```bash
uv run pdf-converter documento.pdf                # página 1 → documento.png
uv run pdf-converter documento.pdf -p 3           # página 3 → documento_p3.png
uv run pdf-converter documento.pdf -p 1-5,8       # varias páginas
uv run pdf-converter documento.pdf -p all -f jpg  # todas, en JPG
uv run pdf-converter documento.pdf -o salidas/ -d 300 -n miImagen
```

Opciones:

| Opción | Descripción |
|---|---|
| `-p, --pages` | Página(s): número, rango (`2-5`), lista (`1,3,7`) o `all` (por defecto: `1`) |
| `-f, --format` | `png` o `jpg` (por defecto: `png`) |
| `-d, --dpi` | Resolución 72–600 (por defecto: `200`) |
| `-o, --output-dir` | Carpeta de salida (por defecto: la actual) |
| `-n, --name` | Nombre base de salida (por defecto: el nombre del PDF) |

## Instalación

```bash
uv sync   # instala dependencias (PyMuPDF)
```

## Uso como librería

```python
from pdf_converter import convert_page, get_page_count, parse_pages

print(get_page_count("documento.pdf"))                      # nº de páginas
convert_page("documento.pdf", 3, "salida", "png", dpi=300)  # página 3 → salida.png
```


