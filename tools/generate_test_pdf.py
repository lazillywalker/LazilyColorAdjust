#!/usr/bin/env python3
"""Regenerate the one-page sRGB reference. App use requires no Python.
Generation only: pip install reportlab pypdf pillow
Pass --font /path/to/Japanese.ttf if no Japanese TrueType font is found.
"""
import argparse
import io
import os
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (NameObject, NumberObject, ArrayObject,
                           DictionaryObject, DecodedStreamObject, TextStringObject)
from PIL import ImageCms


def generate(output, font, language="ja"):
    # Single source of truth for reference colors: calibration.js contains JSON-compatible rows.
    import re
    source = (Path(__file__).resolve().parents[1] / 'js/calibration.js').read_text(encoding='utf-8')
    colors = re.findall(r"id:'([^']+)',name:'([^']+)',rgb:\[([0-9,]+)\]", source)
    if len(colors) != 7:
        raise ValueError('Expected exactly seven calibration colors')
    english = {
        'LazilyColorAdjust | 基準色シート': 'LazilyColorAdjust | Reference sheet',
        'A4・縦 / sRGB / 基準濃度 60% / 0.1.0': 'A4 portrait / sRGB / Reference density 60% / 0.2.0',
        '今後使用する用紙・印刷品質・プリンター設定と同じ条件で印刷してください。': 'Use the same paper, print quality, and printer settings you will use for your photos.',
        '用紙に印刷した色と、画面上の同じ番号の見本を見比べます。': 'Compare each printed color with the same numbered swatches on screen.',
        '日時：________________  用紙：________________  品質：________________': 'Date: ________________  Paper: ________________  Quality: ________________',
        'プリンター名：________________________________________________________': 'Printer: ________________________________________________________',
        '目視による簡易補正用です。測色器やICCプロファイルによる厳密な色管理ではありません。': 'Simple visual calibration; not precise color management with a measuring device or ICC profile.',
        '指定RGB値を優先した色見本です。「60%」は色材量・インク量の指定ではありません。': 'RGB values define these swatches. "60%" does not specify an amount of ink.'
    }
    color_names = {'red':'Red','green':'Green','blue':'Blue','cyan':'Cyan','magenta':'Magenta','yellow':'Yellow','gray':'Gray'}
    pdfmetrics.registerFont(TTFont('ReferenceFont', str(font)))
    stream = io.BytesIO()
    c = canvas.Canvas(stream, pagesize=A4)
    c.setTitle('LazilyColorAdjust - A4 reference 60%')
    c.setAuthor('LazilyColorAdjust 0.2.0')
    width, height = A4
    def text(x,y,s,size=10):
        c.setFillColorRGB(.12,.19,.16)
        if language == 'en':
            s = english.get(s, s)
        else:
            s = s.replace('0.1.0', '0.2.0')
        c.setFont('ReferenceFont',size)
        c.drawString(x,y,s)
    text(36, height-40, 'LazilyColorAdjust | 基準色シート', 18)
    text(36, height-62, 'A4・縦 / sRGB / 基準濃度 60% / 0.1.0', 10)
    text(36, height-86, '今後使用する用紙・印刷品質・プリンター設定と同じ条件で印刷してください。', 9)
    text(36, height-102, '用紙に印刷した色と、画面上の同じ番号の見本を見比べます。', 9)
    text(36, height-118, '日時：________________  用紙：________________  品質：________________', 9)
    # Seven large swatches: 130 x 23 mm, all exactly the specified RGB values.
    for i, (key, name, channels) in enumerate(colors):
        rgb = [int(x) for x in channels.split(',')]
        y = height - 150 - i*85
        label = color_names[key] if language == 'en' else name
        text(36,y-17,f'{i+1}  {label}',11)
        c.setFillColorRGB(*(v/255 for v in rgb))
        c.rect(145,y-65,width-181,65,fill=1,stroke=0)
        text(36,y-36,'60%',10)
    text(36, 63, 'プリンター名：________________________________________________________', 9)
    text(36, 43, '目視による簡易補正用です。測色器やICCプロファイルによる厳密な色管理ではありません。', 8)
    text(36, 29, '指定RGB値を優先した色見本です。「60%」は色材量・インク量の指定ではありません。', 8)
    c.showPage()
    c.save()
    reader=PdfReader(io.BytesIO(stream.getvalue()))
    writer=PdfWriter()
    writer.clone_document_from_reader(reader)
    icc=DecodedStreamObject()
    icc.set_data(ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
    icc.update({NameObject('/N'):NumberObject(3),NameObject('/Alternate'):NameObject('/DeviceRGB')})
    icc_ref=writer._add_object(icc)
    resources=writer.pages[0]['/Resources']
    resources[NameObject('/ColorSpace')]=DictionaryObject({NameObject('/DefaultRGB'):ArrayObject([NameObject('/ICCBased'),icc_ref])})
    intent=DictionaryObject({NameObject('/Type'):NameObject('/OutputIntent'),NameObject('/S'):NameObject('/GTS_PDFA1'),NameObject('/OutputConditionIdentifier'):TextStringObject('sRGB IEC61966-2.1'),NameObject('/DestOutputProfile'):icc_ref})
    writer._root_object[NameObject('/OutputIntents')]=ArrayObject([writer._add_object(intent)])
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('wb') as f:
        writer.write(f)
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--language', choices=['ja','en'], default='ja')
    args=parser.parse_args()
    candidates=[args.font,Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msgothic.ttc',Path('/Library/Fonts/Arial Unicode.ttf'),Path('/usr/share/fonts/truetype/fonts-japanese-gothic.ttf'),Path.home()/'.fonts/ume-pgc5.ttf']
    if args.language == 'en':
        candidates = [args.font, Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    font=next((p for p in candidates if p and p.is_file()),None)
    if font is None:
        parser.error('Japanese TrueType font required. Use --font /path/to/Japanese.ttf')
    output = args.output or Path(__file__).resolve().parents[1]/('pdf/color_test_A4_en.pdf' if args.language == 'en' else 'pdf/color_test_A4.pdf')
    print(generate(output,font,args.language))

if __name__=='__main__':
    main()
