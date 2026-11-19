import sys
sys.path.insert(0, "/Users/elanrey/Proyectos/PDFConverter/src")
from src.cli import run_cli

# Test with -f md
argv = ["-f", "md", "/Users/elanrey/Proyectos/PDFConverter/pdf/Copia de 140004_ELIZABETH REYES BAÑOS_Constancia General (1).pdf"]
exit_code = run_cli(argv)
print(f"Exit code: {exit_code}")
