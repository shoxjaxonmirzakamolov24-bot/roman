#!/usr/bin/env python3
"""Markdown boblarni bitta DOCX kitobga aylantiradi (tashqi kutubxonasiz, faqat stdlib).

Ishlatish:
    python3 _docx_yarat.py                 # barcha *-bob.md ni OTAM.docx ga
    python3 _docx_yarat.py 01-bob.md ...   # ko'rsatilgan fayllarni
"""
import sys, os, glob, zipfile, re, datetime

HERE = os.path.dirname(os.path.abspath(__file__))


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
             .replace('"', '&quot;'))


def run(text, *, bold=False, italic=False, size=None):
    rpr = []
    if bold:
        rpr.append('<w:b/>')
    if italic:
        rpr.append('<w:i/>')
    if size:
        rpr.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    rpr_xml = f'<w:rPr>{"".join(rpr)}</w:rPr>' if rpr else ''
    return f'<w:r>{rpr_xml}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def para(runs_xml, *, align=None, spacing_after=160, page_break_before=False,
         line=276, indent_first=None):
    ppr = ['<w:spacing w:after="%d" w:line="%d" w:lineRule="auto"/>' % (spacing_after, line)]
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    if page_break_before:
        ppr.append('<w:pageBreakBefore/>')
    if indent_first:
        ppr.append(f'<w:ind w:firstLine="{indent_first}"/>')
    ppr_xml = f'<w:pPr>{"".join(ppr)}</w:pPr>'
    return f'<w:p>{ppr_xml}{runs_xml}</w:p>'


def build_body(md_files):
    body = []
    # Sarlavha (title) sahifasi
    body.append(para(run('OTAM', bold=True, size=72), align='center', spacing_after=240))
    body.append(para(run('roman', italic=True, size=36), align='center', spacing_after=2400))
    body.append(para(run('Usmonning hikoyasi', size=28), align='center',
                     spacing_after=200, page_break_before=False))

    first_chapter = True
    for path in md_files:
        with open(path, encoding='utf-8') as fh:
            lines = fh.read().splitlines()
        for raw in lines:
            line = raw.rstrip()
            if not line.strip():
                continue
            if line.startswith('# '):
                title = line[2:].strip()
                body.append(para(run(title, bold=True, size=40), align='center',
                                 spacing_after=120, page_break_before=True))
                first_chapter = False
            elif line.startswith('## '):
                sub = line[3:].strip()
                body.append(para(run(sub, bold=True, italic=True, size=30),
                                 align='center', spacing_after=320))
            elif line.strip() in ('***', '* * *', '---'):
                body.append(para(run('* * *', size=24), align='center',
                                 spacing_after=200))
            else:
                # oddiy abzats / dialog
                body.append(para(run(line, size=24), align='both',
                                 indent_first=480, spacing_after=120))
    return '\n'.join(body)


def document_xml(body):
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            f'<w:body>{body}'
            '<w:sectPr>'
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
            'w:header="708" w:footer="708" w:gutter="0"/>'
            '</w:sectPr>'
            '</w:body></w:document>')


CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
    '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
    '</Types>')

RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
    '</Relationships>')

DOC_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    '</Relationships>')

STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:docDefaults><w:rPrDefault><w:rPr>'
    '<w:rFonts w:ascii="Georgia" w:hAnsi="Georgia" w:cs="Georgia"/>'
    '<w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="uz-Latn-UZ"/>'
    '</w:rPr></w:rPrDefault></w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    '<w:name w:val="Normal"/></w:style>'
    '</w:styles>')


def core_xml():
    now = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:title>OTAM</dc:title>'
        '<dc:creator>Usmon</dc:creator>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
        f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>'
        '</cp:coreProperties>')

APP_XML = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
    '<Application>Kiro</Application></Properties>')


def main():
    args = sys.argv[1:]
    if args:
        md_files = [a if os.path.isabs(a) else os.path.join(HERE, a) for a in args]
    else:
        md_files = sorted(glob.glob(os.path.join(HERE, '*-bob.md')))
    if not md_files:
        print('Bob fayllari topilmadi.')
        return

    body = build_body(md_files)
    out = os.path.join(HERE, 'OTAM.docx')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CONTENT_TYPES)
        z.writestr('_rels/.rels', RELS)
        z.writestr('word/document.xml', document_xml(body))
        z.writestr('word/_rels/document.xml.rels', DOC_RELS)
        z.writestr('word/styles.xml', STYLES)
        z.writestr('docProps/core.xml', core_xml())
        z.writestr('docProps/app.xml', APP_XML)
    print(f'Yaratildi: {out}')
    print(f'Boblar soni: {len(md_files)}')
    print('Fayllar:', ', '.join(os.path.basename(f) for f in md_files))


if __name__ == '__main__':
    main()
