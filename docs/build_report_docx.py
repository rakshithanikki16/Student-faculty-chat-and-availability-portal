from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import html
import re


BASE_DIR = Path(__file__).resolve().parent
SOURCE = BASE_DIR / 'STUDENT_FACULTY_CHAT_AVAILABILITY_PORTAL_REPORT.md'
OUTPUT = BASE_DIR / 'STUDENT_FACULTY_CHAT_AVAILABILITY_PORTAL_REPORT.docx'


def esc(value):
    return html.escape(value, quote=True)


def text_runs(text, bold=False):
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = text.replace('`', '')
    props = '<w:rPr><w:b/></w:rPr>' if bold else ''
    return f'<w:r>{props}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def paragraph(text='', style=None, bold=False):
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ''
    return f'<w:p>{ppr}{text_runs(text, bold=bold)}</w:p>'


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def table(rows):
    grid = ''.join('<w:gridCol w:w="2400"/>' for _ in rows[0])
    xml = ['<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/></w:tblPr>', f'<w:tblGrid>{grid}</w:tblGrid>']
    for row_index, row in enumerate(rows):
        xml.append('<w:tr>')
        for cell in row:
            xml.append('<w:tc><w:tcPr><w:tcW w:w="2400" w:type="dxa"/></w:tcPr>')
            xml.append(paragraph(cell.strip(), bold=row_index == 0))
            xml.append('</w:tc>')
        xml.append('</w:tr>')
    xml.append('</w:tbl>')
    return ''.join(xml)


def parse_markdown(markdown):
    lines = markdown.splitlines()
    body = []
    index = 0
    in_code = False

    while index < len(lines):
        line = lines[index].rstrip()

        if line.startswith('```'):
            in_code = not in_code
            index += 1
            continue

        if in_code:
            body.append(paragraph(line, style='Code'))
            index += 1
            continue

        if line.strip() == '---':
            body.append(page_break())
            index += 1
            continue

        if line.startswith('|') and line.endswith('|'):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith('|') and lines[index].strip().endswith('|'):
                current = lines[index].strip()
                if not re.match(r'^\|\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|$', current):
                    table_lines.append([cell.strip() for cell in current.strip('|').split('|')])
                index += 1
            if table_lines:
                body.append(table(table_lines))
            continue

        if line.startswith('# '):
            body.append(paragraph(line[2:].strip(), style='Title'))
        elif line.startswith('## '):
            body.append(paragraph(line[3:].strip(), style='Heading1'))
        elif line.startswith('### '):
            body.append(paragraph(line[4:].strip(), style='Heading2'))
        elif line.startswith('- '):
            body.append(paragraph(line[2:].strip(), style='ListParagraph'))
        elif re.match(r'^\d+\.\s+', line):
            body.append(paragraph(line, style='ListParagraph'))
        elif not line.strip():
            body.append(paragraph())
        else:
            body.append(paragraph(line))
        index += 1

    return ''.join(body)


CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

DOCUMENT_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'''

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:rPr><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:pPr><w:jc w:val="center"/><w:spacing w:after="240"/></w:pPr><w:rPr><w:b/><w:sz w:val="36"/><w:szCs w:val="36"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:pPr><w:spacing w:before="240" w:after="120"/></w:pPr><w:rPr><w:b/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:pPr><w:spacing w:before="180" w:after="80"/></w:pPr><w:rPr><w:b/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:pPr><w:ind w:left="720"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="20"/></w:rPr></w:style>
<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:left w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:right w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tblBorders></w:tblPr></w:style>
</w:styles>'''


def main():
    document_body = parse_markdown(SOURCE.read_text(encoding='utf-8'))
    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body>{document_body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/></w:sectPr></w:body>
</w:document>'''

    with ZipFile(OUTPUT, 'w', ZIP_DEFLATED) as docx:
        docx.writestr('[Content_Types].xml', CONTENT_TYPES)
        docx.writestr('_rels/.rels', RELS)
        docx.writestr('word/_rels/document.xml.rels', DOCUMENT_RELS)
        docx.writestr('word/styles.xml', STYLES)
        docx.writestr('word/document.xml', document_xml)

    print(OUTPUT)


if __name__ == '__main__':
    main()
