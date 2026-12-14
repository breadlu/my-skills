#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
md_to_docx.py —— 公职人员文稿 Markdown → 规范 .docx 转换器
============================================================================
依据《党政机关公文格式》GB/T 9704—2012 与以下排版参数，将 Markdown 文稿
转换为可直接送印的 Word 文档：

    · 标题：       方正小标宋_GBK，二号（22pt），居中
    · 正文：       方正仿宋_GBK，三号（16pt）
    · 一级标题：   方正黑体_GBK，三号（16pt）        形如「一、」
    · 二级标题：   方正楷体_GBK，三号（16pt）        形如「（一）」
    · 三级标题：   方正仿宋_GBK，三号（16pt）加粗     形如「1.」「1、」
    · 文中数字/字母：Times New Roman（通过 ascii/hAnsi 字体自动实现）
    · 行间距：     固定值 28 磅（w:line=560, exact）
    · 段前/段后间距：0（仅以固定行距控制行间隙，不另加空行，符合公文不空行要求）
    · 层级标题：一级「一、」首行缩进 2 字、黑体；二级「（一）」首行缩进 2 字、楷体；
      三级「1.」首行缩进 2 字、仿宋加粗。标题标记独占一行且末尾不加点号（如
      「（一）广告内容」而非「（一）广告内容。」）；其后说明文字另起一行，自动
      改用正文字体（仿宋）并首行缩进 2 字（开头缩进 2 个字格）。
    · 大标题与正文：大标题（文档标题，居中）之后自动空一行，再排主送机关/正文，
      符合公文"标题与正文之间空一行"的版式。
    · 源文件空行：全部丢弃，正文段落完全连续、不夹带空行；红头与标题之间、大标题
      与正文之间的分隔空行由程序单独生成，不受此影响。
    · 页面边距：   上 3.7cm / 下 3.5cm / 左 2.8cm / 右 2.6cm
    · 正文首行缩进：2 字符（640dxa）；主送机关、落款不缩进；一级标题首行缩进 2 字
    · 纸张：       A4（210mm×297mm）
    · 红头（可选）：发文机关标志（红色、居中、小标宋二号）+ 红色分隔线；
                   可选发文字号（居中、仿宋三号），红线落在发文字号之下
    · 页码（默认开启）：单页右空一字、双页左空一字，四号半角宋体，「— N —」

设计原则：仅使用 Python 标准库（zipfile / re / xml），无需安装 python-docx，
保证在任意 WorkBuddy 运行环境中均可执行。

用法：
    python md_to_docx.py 文稿.md
    python md_to_docx.py 文稿.md --out 成文.docx
    python md_to_docx.py 文稿.md --no-indent          # 关闭正文首行缩进
    python md_to_docx.py 文稿.md --redhead "XX县人民政府文件" --docno "X政发〔2026〕1号"
    python md_to_docx.py 文稿.md --no-page             # 关闭页码

说明：
    · 自动识别层级：一、→一级；（一）→二级；1. / 1、→三级。
    · 文档第一行（去除 Markdown # 后）作为标题，居中。
    · 第一个层级标题之前、以全角冒号结尾的短行视为「主送机关」，不缩进。
    · 含「YYYY年M月D日」的落款行及 preceding 的机关署名行自动右对齐。
    · 数字、字母统一用 Times New Roman；中文用对应方正字体（靠 rFonts 实现）。
    · 红头需显式用 --redhead 指定发文机关标志文字；--docno 指定发文字号。
    · 页码默认开启，奇偶数页分别靠右/靠左并各空一字，格式「— N —」。
"""

import argparse
import datetime
import os
import re
import sys
import zipfile
from xml.sax.saxutils import escape

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:  # pragma: no cover
    pass

# ----------------------------------------------------------- 排版参数
FONT_TITLE = "方正小标宋_GBK"      # 标题 / 红头发文机关标志
FONT_HEI = "方正黑体_GBK"          # 一级标题
FONT_KAI = "方正楷体_GBK"          # 二级标题
FONT_FANGSONG = "方正仿宋_GBK"      # 正文 / 三级标题 / 发文字号
FONT_LATIN = "Times New Roman"     # 文中数字、字母
FONT_PAGE = "宋体"                 # 页码（四号半角宋体）

SZ_TITLE = 44   # 二号 = 22pt = 44 half-points
SZ_BODY = 32    # 三号 = 16pt = 32 half-points
SZ_PAGE = 28    # 四号 = 14pt = 28 half-points
LINE_DXA = 560  # 固定值 28 磅 = 560 dxa (20 * 28)
INDENT_DXA = 640  # 正文首行缩进 2 字符 ≈ 2 * 16pt = 640 dxa
PAGE_INDENT_DXA = 280  # 页码单/双页「空一字」≈ 四号一字宽

RED = "FF0000"  # 红头红色

# 页边距（厘米 → twips，1cm = 567twips）
MARGIN_TOP = int(round(3.7 * 567))    # 2098
MARGIN_BOTTOM = int(round(3.5 * 567))  # 1985
MARGIN_LEFT = int(round(2.8 * 567))    # 1588
MARGIN_RIGHT = int(round(2.6 * 567))   # 1474

# A4 纸张（twips）
PAGE_W = 11906
PAGE_H = 16838

CREATOR = "招财喵com"

# ----------------------------------------------------------- 层级识别
RE_H1 = re.compile(r"^[一二三四五六七八九十百千零〇]+\s*[、.．]")
RE_H2 = re.compile(r"^[（(][一二三四五六七八九十]+\s*[)）]")
RE_H3 = re.compile(r"^\d+\s*[.．、]|^[（(]\d+\s*[)）]")
RE_DATE = re.compile(r"\d{4}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日")
RE_MD_HEAD = re.compile(r"^#{1,6}\s*")


def classify(line, is_first_content):
    """返回段落类型：title / h1 / h2 / h3 / body"""
    s = RE_MD_HEAD.sub("", line).strip()
    if RE_H1.match(s):
        return "h1"
    if RE_H2.match(s):
        return "h2"
    if RE_H3.match(s):
        return "h3"
    if is_first_content:
        return "title"
    return "body"


def build_paragraphs(lines):
    """将文本行转换为带元数据的段落列表。

    源文件中的空行（Markdown 段落间空白）一律丢弃，使正文完全连续、
    不夹带由源空行产生的空段落；公文版式自带的分隔（红头与标题之间等）
    由 document_xml 单独处理，不受此影响。
    """
    paras = []
    first_content_seen = False
    for raw in lines:
        if raw.strip() == "":
            continue  # 丢弃源空行，正文连续无空行
        if raw.strip().startswith("```"):
            continue
        s = RE_MD_HEAD.sub("", raw).strip()
        if s == "":
            continue
        kind = classify(s, not first_content_seen)
        if kind != "blank":
            first_content_seen = True
        paras.append({"kind": kind, "text": s})
    return paras


def split_heading(text):
    """将"小标题 + 同行的正文内容"拆开，返回 (标题文字, 正文文字)。

    标题（一、 / （一） / 1.）常与其说明文字写在同行。以第一个句末标点
    （。！？）为界：其前（不含标点）归标题文字，其后归正文；标题文字末尾
    不保留标点（如"（一）广告内容"而非"（一）广告内容。"），符合公文小标题
    后不加点号的版式。若句末标点后无内容，则整行视为纯标题。
    """
    m = re.search(r"[。！？]", text)
    if m:
        return text[: m.start()], text[m.end():]
    return text, ""


def post_process(paras):
    """标注主送机关（不缩进）与落款（右对齐）。"""
    first_heading_idx = len(paras)
    for i, p in enumerate(paras):
        if p["kind"] in ("h1", "h2", "h3"):
            first_heading_idx = i
            break
    for i in range(first_heading_idx):
        p = paras[i]
        if p["kind"] == "body" and p["text"].endswith("：") and len(p["text"]) <= 30:
            p["kind"] = "recv"

    n = len(paras)
    for i, p in enumerate(paras):
        if p["kind"] in ("body", "recv") and RE_DATE.search(p["text"]):
            p["kind"] = "sign"
            for j in range(i - 1, max(-1, i - 3), -1):
                prev = paras[j]
                if prev["kind"] == "blank":
                    continue
                if (prev["kind"] == "body"
                        and re.fullmatch(
                            r"[一-鿿A-Za-z0-9（）()·、，。\s]{2,24}", prev["text"])
                        and not RE_DATE.search(prev["text"])
                        and not re.search(r"(妥否|当否|可否)", prev["text"])):
                    prev["kind"] = "sign"
                else:
                    break
    return paras


def style_for(kind):
    """返回 (eastasia_font, sz, align, indent, bold)。"""
    if kind == "title":
        return (FONT_TITLE, SZ_TITLE, "center", False, False)
    if kind == "h1":
        return (FONT_HEI, SZ_BODY, "left", False, False)
    if kind == "h2":
        return (FONT_KAI, SZ_BODY, "left", False, False)
    if kind == "h3":
        return (FONT_FANGSONG, SZ_BODY, "left", False, True)
    if kind in ("recv", "sign"):
        return (FONT_FANGSONG, SZ_BODY, "left" if kind == "recv" else "right",
                False, False)
    return (FONT_FANGSONG, SZ_BODY, "left", True, False)


def run_xml(text, eastasia, sz, bold, color=None):
    rpr = [
        f'<w:rFonts w:ascii="{FONT_LATIN}" w:hAnsi="{FONT_LATIN}" '
        f'w:eastAsia="{eastasia}" w:cs="{FONT_LATIN}"/>',
        f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>',
    ]
    if bold:
        rpr.append("<w:b/><w:bCs/>")
    if color:
        rpr.append(f'<w:color w:val="{color}"/>')
    return (
        f'<w:r><w:rPr>{"".join(rpr)}</w:rPr>'
        f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
    )


def _make_para(text, eastasia, sz, bold, align, do_indent, indent_flag,
              color=None):
    """生成单个段落 XML。indent_flag 且 do_indent 时首行缩进 2 字符。"""
    ppr = [f'<w:jc w:val="{align}"/>',
           f'<w:spacing w:before="0" w:after="0" w:line="{LINE_DXA}" '
           f'w:lineRule="exact"/>']
    if indent_flag and do_indent:
        ppr.append(f'<w:ind w:firstLine="{INDENT_DXA}"/>')
    ppr_xml = f'<w:pPr>{"".join(ppr)}</w:pPr>'
    return f"<w:p>{ppr_xml}{run_xml(text, eastasia, sz, bold, color)}</w:p>"


def para_xml(p, do_indent):
    if p["kind"] == "blank":
        return blank_para_xml()
    # 层级小标题：标题标记（含句末标点）独占一行；其后说明文字另起一行，
    # 改用正文字体（仿宋）并首行缩进 2 字。一级「一、」首行缩进 2 字；二/三级「（一）」
    # 「1.」首行缩进 2 字（符合公文版式，如图示：开头缩进 2 个字格）。
    if p["kind"] in ("h1", "h2", "h3"):
        head, body = split_heading(p["text"])
        if p["kind"] == "h1":
            he, hs, hb, hind = FONT_HEI, SZ_BODY, False, True   # 一级缩进2字
        elif p["kind"] == "h2":
            he, hs, hb, hind = FONT_KAI, SZ_BODY, False, True    # 二级缩进2字
        else:
            he, hs, hb, hind = FONT_FANGSONG, SZ_BODY, True, True  # 三级缩进2字
        out = _make_para(head, he, hs, hb, "left", do_indent, hind)
        if body:
            out += _make_para(body, FONT_FANGSONG, SZ_BODY, False, "left",
                              do_indent, True)
        return out
    eastasia, sz, align, indent, bold = style_for(p["kind"])
    return _make_para(p["text"], eastasia, sz, bold, align, do_indent, indent)


def blank_para_xml():
    return (f'<w:p><w:pPr><w:spacing w:before="0" w:after="0" '
            f'w:line="{LINE_DXA}" w:lineRule="exact"/></w:pPr></w:p>')


def header_para_xml(text, eastasia, sz, align, color=None, border=False):
    """红头发文机关标志 / 发文字号段落。border=True 时底部加红色分隔线。"""
    ppr = [f'<w:jc w:val="{align}"/>',
           f'<w:spacing w:before="0" w:after="0" w:line="{LINE_DXA}" '
           f'w:lineRule="exact"/>']
    if border:
        ppr.append('<w:pBdr><w:bottom w:val="single" w:sz="18" '
                   'w:space="6" w:color="FF0000"/></w:pBdr>')
    ppr_xml = f'<w:pPr>{"".join(ppr)}</w:pPr>'
    return f"<w:p>{ppr_xml}{run_xml(text, eastasia, sz, False, color)}</w:p>"


def redline_para_xml():
    """仅含红色分隔线的空段落（无发文字号时使用）。"""
    ppr = (f'<w:pPr><w:spacing w:before="0" w:after="0" w:line="280" '
           'w:lineRule="exact"/>'
           '<w:pBdr><w:bottom w:val="single" w:sz="18" '
           'w:space="6" w:color="FF0000"/></w:pBdr></w:pPr>')
    return f"<w:p>{ppr}</w:p>"


def footer_xml(align, ind_side):
    """页码页脚：— N —，单页右空一字 / 双页左空一字，四号半角宋体。"""
    jc = f'<w:jc w:val="{align}"/>'
    ind = (f'<w:ind w:right="{PAGE_INDENT_DXA}"/>' if ind_side == "right"
           else f'<w:ind w:left="{PAGE_INDENT_DXA}"/>')
    rpr = (f'<w:rFonts w:ascii="{FONT_PAGE}" w:hAnsi="{FONT_PAGE}" '
           f'w:eastAsia="{FONT_PAGE}" w:cs="{FONT_PAGE}"/>'
           f'<w:sz w:val="{SZ_PAGE}"/><w:szCs w:val="{SZ_PAGE}"/>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:p><w:pPr>{jc}{ind}'
        f'<w:spacing w:after="0" w:line="280" w:lineRule="exact"/></w:pPr>'
        f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">— </w:t></w:r>'
        '<w:fldSimple w:instr=" PAGE "><w:r><w:rPr>'
        f'{rpr}</w:rPr><w:t>1</w:t></w:r></w:fldSimple>'
        f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve"> —</w:t></w:r>'
        '</w:p></w:ftr>'
    )


def document_xml(paras, do_indent, redhead, docno, page_numbers):
    body_items = []
    if redhead:
        body_items.append(
            header_para_xml(redhead, FONT_TITLE, SZ_TITLE, "center",
                           color=RED, border=False))
        if docno:
            body_items.append(
                header_para_xml(docno, FONT_FANGSONG, SZ_BODY, "center",
                               border=True))
        else:
            body_items.append(redline_para_xml())
        body_items.append(blank_para_xml())
    # 正文组装：标题（大标题）之后插入一个空行，使大标题与正文（主送机关）之间空一行
    content_items = []
    for p in paras:
        content_items.append(para_xml(p, do_indent))
        if p["kind"] == "title":
            content_items.append(blank_para_xml())
    body_items += content_items
    body = "".join(body_items)

    sect = ["<w:sectPr>"]
    if page_numbers:
        sect.append("<w:evenAndOddHeaders/>")
        sect.append('<w:footerReference w:type="odd" r:id="rId2"/>')
        sect.append('<w:footerReference w:type="even" r:id="rId3"/>')
    sect.append(f'<w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/>')
    sect.append(
        f'<w:pgMar w:top="{MARGIN_TOP}" w:right="{MARGIN_RIGHT}" '
        f'w:bottom="{MARGIN_BOTTOM}" w:left="{MARGIN_LEFT}" '
        f'w:header="720" w:footer="720" w:gutter="0"/>')
    sect.append("</w:sectPr>")
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/'
        'wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<w:body>{body}{"".join(sect)}</w:body></w:document>'
    )


# ----------------------------------------------------------- 包内静态文件
CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
    '<Override PartName="/word/footer_odd.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
    '<Override PartName="/word/footer_even.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
    '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
    '</Types>'
)

RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
    '</Relationships>'
)

DOC_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer_odd.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer_even.xml"/>'
    '</Relationships>'
)

STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:docDefaults><w:rPrDefault><w:rPr>'
    f'<w:rFonts w:ascii="{FONT_LATIN}" w:hAnsi="{FONT_LATIN}" w:eastAsia="{FONT_FANGSONG}" w:cs="{FONT_LATIN}"/>'
    f'<w:sz w:val="{SZ_BODY}"/></w:rPr></w:rPrDefault></w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    '<w:name w:val="Normal"/></w:style></w:styles>'
)


def core_xml():
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f'<dc:creator>{CREATOR}</dc:creator>'
        f'<cp:lastModifiedBy>{CREATOR}</cp:lastModifiedBy>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
        f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>'
        '</cp:coreProperties>'
    )


APP_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
    f'<Application>WorkBuddy 公职人员写作技能</Application><Company>{CREATOR}</Company>'
    '</Properties>'
)


def convert(md_path, out_path, do_indent=True, redhead=None, docno=None,
            page_numbers=True):
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    paras = post_process(build_paragraphs(lines))
    doc = document_xml(paras, do_indent, redhead, docno, page_numbers)

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/document.xml", doc)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("word/styles.xml", STYLES)
        if page_numbers:
            z.writestr("word/footer_odd.xml", footer_xml("right", "right"))
            z.writestr("word/footer_even.xml", footer_xml("left", "left"))
        z.writestr("docProps/core.xml", core_xml())
        z.writestr("docProps/app.xml", APP_XML)
    return len(paras)


def main():
    ap = argparse.ArgumentParser(
        description="将公职人员文稿 Markdown 转换为 GB/T 9704 规范 .docx")
    ap.add_argument("input", help="输入 Markdown 文稿路径")
    ap.add_argument("--out", help="输出 .docx 路径（默认与输入同名）")
    ap.add_argument("--no-indent", action="store_true",
                    help="关闭正文首行缩进 2 字符")
    ap.add_argument("--redhead", help="红头发文机关标志文字，如『XX县人民政府文件』")
    ap.add_argument("--docno", help="发文字号，如『X政发〔2026〕1号』（需配合 --redhead）")
    ap.add_argument("--no-page", action="store_true", help="关闭页码")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        print(f"[错误] 找不到文件：{args.input}", file=sys.stderr)
        sys.exit(2)
    if args.docno and not args.redhead:
        print("[提示] 已忽略 --docno：发文字号需配合 --redhead 使用。",
              file=sys.stderr)

    out = args.out or (os.path.splitext(args.input)[0] + ".docx")
    try:
        n = convert(args.input, out, do_indent=not args.no_indent,
                    redhead=args.redhead,
                    docno=args.docno if args.redhead else None,
                    page_numbers=not args.no_page)
    except Exception as e:  # pragma: no cover
        print(f"[错误] 转换失败：{e}", file=sys.stderr)
        sys.exit(2)

    print(f"[完成] 已生成 {out}（共 {n} 个段落）")


if __name__ == "__main__":
    main()
