"""Development check: python tests/pdf_test.py (requires pypdf)."""
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream

import sys
language = sys.argv[1] if len(sys.argv)>1 else 'ja'
path = Path(__file__).resolve().parents[1] / ('pdf/color_test_A4_en.pdf' if language=='en' else 'pdf/color_test_A4.pdf')
reader = PdfReader(path)
assert len(reader.pages) == 1
page = reader.pages[0]
assert abs(float(page.mediabox.width) - 595.276) < .01
assert abs(float(page.mediabox.height) - 841.890) < .01
space = page['/Resources']['/ColorSpace']['/DefaultRGB']
assert space[0] == '/ICCBased'
assert space[1].get_object()['/N'] == 3
assert len(space[1].get_object().get_data()) > 100
expected = [(255,102,102),(102,255,102),(102,102,255),(102,255,255),(255,102,255),(255,255,102),(102,102,102)]
ops = ContentStream(page['/Contents'], reader).operations
fills = [tuple(float(v) for v in operands) for operands,op in ops if op == b'rg']
for color in expected:
    assert any(all(abs(a-b/255) < 1e-6 for a,b in zip(fill,color)) for fill in fills), color
text = page.extract_text()
words = ['Reference sheet','Red','Green','Blue','Cyan','Magenta','Yellow','Gray','print quality'] if language=='en' else ['基準色シート','赤','緑','青','シアン','マゼンタ','黄色','グレー','印刷品質']
for word in words:
    assert word in text, word
fonts = page['/Resources']['/Font'].get_object().values()
assert any('/FontFile2' in f.get_object().get('/FontDescriptor',{}).get_object() for f in fonts if '/FontDescriptor' in f.get_object())
print('PASS: one A4 portrait page, embedded sRGB profile, exact seven RGB fills, localized labels and embedded font ('+language+')')
