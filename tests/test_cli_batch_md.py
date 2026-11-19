import sys
sys.path.insert(0, "/Users/elanrey/Proyectos/PDFConverter/src")
from src.main import main

# Test batch mode with -f md
sys.exit(main(["batch", "-f", "md"]))
