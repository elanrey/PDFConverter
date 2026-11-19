import sys
sys.path.insert(0, '/Users/elanrey/Proyectos/PDFConverter/src')
from src.converter import convert_page_to_md, convert_pdf_to_md

pdf = '/Users/elanrey/Proyectos/PDFConverter/pdf/Certificado_Actualizacio_n_Elizabeth_Reyes_Ban_os.pdf'
md = convert_page_to_md(pdf, 1)
print('=== Página 1 ===')
print(md[:500] if len(md) > 500 else md)
print()
print('Longitud:', len(md))

# Test convert_pdf_to_md with output
results = convert_pdf_to_md(pdf, output_path='/Users/elanrey/Proyectos/PDFConverter/test_output.md')
print('\n=== Resultados ===')
for page, text in results.items():
    print(f'Página {page}: {len(text)} chars, starts with: {text[:80]}')
