import sys
sys.path.insert(0, "/Users/elanrey/Proyectos/PDFConverter/src")
from src.batch import convert_all_pdfs
from pathlib import Path

# Test batch MD
input_dir = Path("/Users/elanrey/Proyectos/PDFConverter/pdf")
output_dir = Path("/tmp/batch_md_test")

ok, fail = convert_all_pdfs(input_dir, output_dir, output_format="md", dpi=200)
print(f"OK: {ok}, FAIL: {fail}")
print(f"Archivos generados en: {output_dir}/")
if output_dir.exists():
    for f in sorted(output_dir.iterdir()):
        print(f"  - {f.name}")
