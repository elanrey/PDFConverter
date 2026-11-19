# PDF Converter

Convierte páginas de un PDF a imágenes **PNG** o **JPG** y a **Markdown** desde la línea de comandos.

## 📄 Nueva funcionalidad: Extracción a Markdown

Convierte el contenido de tus PDFs a Markdown estructurado, ideal para que un agente de IA pueda consultar la información.

### Comandos Markdown

```bash
uv run pdf-converter documento.pdf -f md           # página 1 → salida Markdown (stdout)
uv run pdf-converter documento.pdf -f md -o ./md/  # guardar MD en carpeta
uv run pdf-converter batch -f md                   # lote a Markdown
```

### Opciones nuevas

| Opción | Descripción |
|---|---|
| `-f, --format` | `png`, `jpg` o `md` (por defecto: `png`) |
| `-o, --output-dir` | Carpeta de salida (por defecto: la actual) |

### Ejemplo de salida Markdown

```markdown
# Título del Documento

Párrafo normal con contenido del documento.

## Subtítulo

Más contenido estructurado en esta sección.
```

## 📸 Funciónnalités sociales (próximamente)

Próximamente: Generación de imágenes optimizadas para redes sociales (Instagram, Twitter, etc.) usando Pillow.

## Uso

```bash
uv run pdf-converter documento.pdf                # página 1 → documento.png
uv run pdf-converter documento.pdf -p 3           # página 3 → documento_p3.png
uv run pdf-converter documento.pdf -p 1-5,8       # varias páginas
uv run pdf-converter documento.pdf -p all -f jpg  # todas, en JPG
uv run pdf-converter documento.pdf -f md          # página 1 → Markdown (nuevo!)
uv run pdf-converter documento.pdf -f md -o ./md/ # guardar MD en carpeta
uv run pdf-converter documento.pdf -o salidas/ -d 300 -n miImagen
```

Opciones:

| Opción | Descripción |
|---|---|
| `-p, --pages` | Página(s): número, rango (`2-5`), lista (`1,3,7`) o `all` (por defecto: `1`) |
| `-f, --format` | `png`, `jpg` o `md` (por defecto: `png`) |
| `-d, --dpi` | Resolución 72–600 (por defecto: `200`) |
| `-o, --output-dir` | Carpeta de salida (por defecto: la actual) |
| `-n, --name` | Nombre base de salida (por defecto: el nombre del PDF) |

## Instalación

```bash
uv sync   # instala dependencias (PyMuPDF)
```

## Uso como librería

```python
from pdf_converter import convert_page, get_page_count, parse_pages, convert_page_to_md, convert_pdf_to_md

print(get_page_count("documento.pdf"))                      # nº de páginas
convert_page("documento.pdf", 3, "salida", "png", dpi=300)  # página 3 → salida.png
convert_page_to_md("documento.pdf", 3)                    # página 3 → Markdown
convert_pdf_to_md("documento.pdf", output_path="salida.md") # todo PDF a MD
```


