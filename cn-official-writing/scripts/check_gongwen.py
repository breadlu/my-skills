#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
公文成稿自检工具 (check_gongwen.py)
===================================
依据《党政机关公文处理工作条例》(中办发〔2012〕14号)、GB/T 9704—2012、
GB/T 15835—2011、GB/T 15834—2011 对文稿进行静态硬伤检查。

用法：
    python check_gongwen.py <文件路径> [更多文件...]
    python check_gongwen.py 通知.md --json            # 输出 JSON
    python check_gongwen.py 通知.md --ignore 文采 文风  # 跳过某类检查
    python check_gongwen.py 通知.md --stats           # 只输出统计信息

检查类别：
    文号     —— 发文字号格式
    日期     —— 成文日期、年份写法
    层次     —— 结构层次序数
    标点     —— 标点符号用法
    数字     —— 数字用法
    文字     —— 错别字、成语误用
    政治     —— 政治表述与敏感用语（红线）
    语法     —— 常见语法错误
    文风     —— 空话套话统计、口语词、长句检测
    文采     —— 万能动词、名词化结尾、"的"字密度、抽象名词、句长、
               命令句式、感叹号、缺数据（讲话/发言/总结/调研类适用）

退出码：0=无严重问题；1=存在【错误】级问题；2=文件读取失败
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:  # pragma: no cover
    pass

# ---------------------------------------------------------------- 规则定义

# 严重级别：error（必须改） / warn（建议改） / info（提示）
RULES = [
    # ============ 文号 ============
    dict(
        cat="文号", level="error", name="发文字号使用方括号",
        pattern=r"\[\s*\d{4}\s*\]号?",
        advice="年份须用六角括号〔〕括入，如 ×发〔2026〕1号",
    ),
    dict(
        cat="文号", level="error", name="发文字号使用圆括号",
        pattern=r"[（(]\s*\d{4}\s*[)）]\s*号?",
        advice="年份须用六角括号〔〕括入，如 ×发〔2026〕1号",
    ),
    dict(
        cat="文号", level="error", name="发文字号顺序号含\"第\"字",
        pattern=r"(?:〔\d{4}〕|[\[(（]\s*\d{4}\s*[\])）])\s*第\s*\d+\s*号",
        advice="顺序号不加\"第\"字：×发〔2026〕1号",
    ),
    dict(
        cat="文号", level="error", name="发文字号顺序号编虚位",
        pattern=r"(?:〔\d{4}〕|[\[(（]\s*\d{4}\s*[\])）])\s*第?\s*0\d+\s*号",
        advice="顺序号不编虚位（1不编为01）：×发〔2026〕1号",
    ),
    dict(
        cat="文号", level="error", name="年份未标全称",
        pattern=r"〔\s*\d{2}\s*〕",
        advice="年份应标全称：〔2026〕而非〔26〕",
    ),

    # ============ 日期 ============
    dict(
        cat="日期", level="error", name="成文日期使用汉字数字",
        pattern=r"[一二三四五六七八九十〇○零]{2,4}年[一二三四五六七八九十]{1,3}月[一二三四五六七八九十]{1,3}日",
        advice="成文日期用阿拉伯数字标全：2026年3月5日（GB/T 9704—2012）",
    ),
    dict(
        cat="日期", level="error", name="成文日期月日编虚位",
        pattern=r"\d{4}年\s*0\d{1}\s*月|\d{4}年\d{1,2}月\s*0\d{1}\s*日",
        advice="月、日不编虚位：2026年3月5日，非2026年03月05日",
    ),
    dict(
        cat="日期", level="error", name="年份简写",
        pattern=r"(?<!\d)['’]\d{2}年",
        advice="年份不得简写：2026年，非'26年",
    ),

    # ============ 层次序数 ============
    dict(
        cat="层次", level="error", name="第三层序号用了顿号",
        pattern=r"(?m)^\s*\d{1,2}、(?!\s*$)",
        advice="第三层应为\"1.\"（下圆点），不是\"1、\"",
    ),
    dict(
        cat="层次", level="error", name="括号序号后误加标点",
        pattern=r"（(?:[一二三四五六七八九十]{1,3}|\d{1,2})）\s*[、，,]",
        advice="\"（一）\"\"（1）\"后不加顿号或逗号",
    ),
    dict(
        cat="层次", level="warn", name="使用非规范层次符号",
        pattern=r"(?m)^\s*(?:[A-Za-z][、.．]|[①②③④]|Ⅰ|Ⅱ)\s*",
        advice="结构层次序数应为：一、→（一）→ 1. →（1）",
    ),

    # ============ 标点 ============
    dict(
        cat="标点", level="error", name="并列书名号之间加顿号",
        pattern=r"》[、,，]\s*《",
        advice="并列书名号之间不加顿号：《××》《××》",
    ),
    dict(
        cat="标点", level="warn", name="并列引号之间加顿号",
        pattern=r"”[、,，]\s*“",
        advice="并列引号之间不加顿号：\"××\"\"××\"",
    ),
    dict(
        cat="标点", level="warn", name="中文后使用半角标点",
        pattern=r"[\u4e00-\u9fa5][,;!?]|[\u4e00-\u9fa5]\.(?!\d)|[\u4e00-\u9fa5]:(?![\d/])",
        advice="中文语境应使用全角标点：，；！？。：",
    ),
    dict(
        cat="标点", level="warn", name="\"等\"与省略号连用",
        pattern=r"等\s*…|…\s*等",
        advice="\"等\"与省略号不连用，二选一",
    ),
    dict(
        cat="标点", level="info", name="附件名称后加了句号",
        pattern=r"附件[：:][^\n]*。",
        advice="附件说明中附件名称后不加标点符号",
    ),

    # ============ 数字 ============
    dict(
        cat="数字", level="warn", name="概数之间误加顿号",
        pattern=r"[一二三四五六七八九]、[一二三四五六七八九](?:个|天|年|月|条|项|人|次|万)",
        advice="相邻两数连用表概数时中间不加顿号：三四天，非三、四天",
    ),
    dict(
        cat="数字", level="error", name="降低/减少用\"倍\"",
        pattern=r"(?:降低|减少|下降|缩小)[了至到]?\s*\d+(?:\.\d+)?\s*倍",
        advice="降低、减少不能用倍数，应改用分数或百分数",
    ),
    dict(
        cat="数字", level="warn", name="数值范围用一字线",
        pattern=r"\d+\s*—\s*\d+\s*(?:%|％)",
        advice="数值范围宜用浪纹线～：20%～30%",
    ),

    # ============ 文字（错别字） ============
    dict(cat="文字", level="error", name="错别字：部署", pattern=r"布署", advice="应为\"部署\""),
    dict(cat="文字", level="error", name="错别字：竣工", pattern=r"峻工", advice="应为\"竣工\""),
    dict(cat="文字", level="error", name="错别字：贯彻", pattern=r"贯策", advice="应为\"贯彻\""),
    dict(cat="文字", level="error", name="错别字：重叠", pattern=r"重迭", advice="应为\"重叠\""),
    dict(cat="文字", level="error", name="错别字：安装", pattern=r"按装", advice="应为\"安装\""),
    dict(cat="文字", level="error", name="错别字：辐射", pattern=r"幅射", advice="应为\"辐射\""),
    dict(cat="文字", level="error", name="错别字：妨碍", pattern=r"防碍", advice="应为\"妨碍\""),
    dict(cat="文字", level="error", name="错别字：度假", pattern=r"渡假", advice="应为\"度假\""),
    dict(cat="文字", level="error", name="错别字：气概", pattern=r"气慨", advice="应为\"气概\""),
    dict(cat="文字", level="error", name="错别字：凑合", pattern=r"凑和", advice="应为\"凑合\""),
    dict(cat="文字", level="error", name="错别字：即使", pattern=r"既使", advice="应为\"即使\""),
    dict(cat="文字", level="error", name="错别字：一如既往", pattern=r"一如继往", advice="应为\"一如既往\""),
    dict(cat="文字", level="error", name="错别字：迫不及待", pattern=r"迫不急待", advice="应为\"迫不及待\""),
    dict(cat="文字", level="error", name="错别字：挖墙脚", pattern=r"挖墙角", advice="应为\"挖墙脚\""),
    dict(cat="文字", level="error", name="错别字：再接再厉", pattern=r"再接再励", advice="应为\"再接再厉\""),
    dict(cat="文字", level="error", name="错别字：水龙头", pattern=r"水笼头", advice="应为\"水龙头\""),
    dict(cat="文字", level="error", name="错别字：明信片", pattern=r"名信片", advice="应为\"明信片\""),
    dict(cat="文字", level="error", name="错别字：墨守成规", pattern=r"默守成规", advice="应为\"墨守成规\""),
    dict(cat="文字", level="error", name="错别字：大拇指", pattern=r"大姆指", advice="应为\"大拇指\""),
    dict(cat="文字", level="error", name="错别字：呕心沥血", pattern=r"沤心沥血", advice="应为\"呕心沥血\""),
    dict(cat="文字", level="error", name="错别字：修葺", pattern=r"修茸", advice="应为\"修葺\""),
    dict(cat="文字", level="error", name="错别字：青睐", pattern=r"亲睐", advice="应为\"青睐\""),
    dict(cat="文字", level="error", name="错别字：入场券", pattern=r"入场卷", advice="应为\"入场券\""),
    dict(cat="文字", level="error", name="错别字：寒暄", pattern=r"寒喧", advice="应为\"寒暄\""),
    dict(cat="文字", level="error", name="错别字：旋律", pattern=r"弦律", advice="应为\"旋律\""),
    dict(cat="文字", level="error", name="错别字：坐镇", pattern=r"坐阵", advice="应为\"坐镇\""),
    dict(cat="文字", level="error", name="错别字：赃款", pattern=r"脏款", advice="应为\"赃款\""),
    dict(cat="文字", level="error", name="错别字：编纂", pattern=r"编篡", advice="应为\"编纂\""),
    dict(cat="文字", level="error", name="错别字：迄今", pattern=r"起今", advice="应为\"迄今\""),
    dict(cat="文字", level="error", name="错别字：不胫而走", pattern=r"不径而走", advice="应为\"不胫而走\""),
    dict(cat="文字", level="error", name="错别字：滥竽充数", pattern=r"滥芋充数", advice="应为\"滥竽充数\""),
    dict(cat="文字", level="error", name="错别字：饮鸩止渴", pattern=r"饮鸠止渴", advice="应为\"饮鸩止渴\""),
    dict(cat="文字", level="error", name="错别字：世外桃源", pattern=r"世外桃园", advice="应为\"世外桃源\""),
    dict(cat="文字", level="error", name="错别字：震撼", pattern=r"震憾", advice="应为\"震撼\""),
    dict(cat="文字", level="error", name="错别字：粗犷", pattern=r"粗旷", advice="应为\"粗犷\""),
    dict(cat="文字", level="error", name="错别字：宣泄", pattern=r"渲泄", advice="应为\"宣泄\""),
    dict(cat="文字", level="error", name="错别字：矫揉造作", pattern=r"娇揉造作", advice="应为\"矫揉造作\""),
    dict(cat="文字", level="error", name="错别字：鼎力相助", pattern=r"鼎立相助", advice="应为\"鼎力相助\""),
    dict(cat="文字", level="error", name="错别字：黄粱美梦", pattern=r"黄梁美梦", advice="应为\"黄粱美梦\""),
    dict(cat="文字", level="error", name="错别字：蛛丝马迹", pattern=r"蛛丝蚂迹", advice="应为\"蛛丝马迹\""),
    dict(cat="文字", level="error", name="错别字：萎靡不振", pattern=r"萎糜不振", advice="应为\"萎靡不振\""),
    dict(cat="文字", level="error", name="错别字：沉湎", pattern=r"沉缅", advice="应为\"沉湎\""),
    dict(cat="文字", level="error", name="错别字：罄竹难书", pattern=r"磬竹难书", advice="应为\"罄竹难书\""),
    dict(cat="文字", level="error", name="错别字：天翻地覆", pattern=r"天翻地复", advice="应为\"天翻地覆\""),
    dict(cat="文字", level="error", name="错别字：精粹", pattern=r"精萃", advice="应为\"精粹\""),
    dict(cat="文字", level="error", name="错别字：一鼓作气", pattern=r"一股作气", advice="应为\"一鼓作气\""),
    dict(cat="文字", level="error", name="错别字：打蜡", pattern=r"打腊", advice="应为\"打蜡\""),
    dict(cat="文字", level="error", name="错别字：痉挛", pattern=r"痉孪", advice="应为\"痉挛\""),
    dict(cat="文字", level="error", name="错别字：赝品", pattern=r"膺品", advice="应为\"赝品\""),
    dict(cat="文字", level="error", name="错别字：竭泽而渔", pattern=r"竭泽而鱼", advice="应为\"竭泽而渔\""),
    dict(cat="文字", level="error", name="错别字：蛰伏", pattern=r"蜇伏", advice="应为\"蛰伏\""),
    dict(cat="文字", level="error", name="错别字：装帧", pattern=r"装祯", advice="应为\"装帧\""),
    dict(cat="文字", level="error", name="错别字：旁征博引", pattern=r"旁证博引", advice="应为\"旁征博引\""),
    dict(cat="文字", level="error", name="错别字：表率", pattern=r"表帅", advice="应为\"表率\""),
    dict(cat="文字", level="error", name="错别字：瞭望", pattern=r"了望", advice="应为\"瞭望\""),
    dict(cat="文字", level="error", name="错别字：不能自已", pattern=r"不能自己", advice="应为\"不能自已\""),
    dict(cat="文字", level="error", name="错别字：犹如", pattern=r"尤如", advice="应为\"犹如\""),
    dict(cat="文字", level="error", name="错别字：出其不意", pattern=r"出奇不意", advice="应为\"出其不意\""),
    dict(cat="文字", level="error", name="错别字：平添", pattern=r"凭添", advice="应为\"平添\""),
    dict(cat="文字", level="error", name="错别字：死皮赖脸", pattern=r"死皮癞脸", advice="应为\"死皮赖脸\""),
    dict(cat="文字", level="error", name="错别字：草菅人命", pattern=r"草管人命", advice="应为\"草菅人命\""),
    dict(cat="文字", level="error", name="错别字：一诺千金", pattern=r"一诺千斤", advice="应为\"一诺千金\""),
    dict(cat="文字", level="error", name="错别字：脍炙人口", pattern=r"烩炙人口", advice="应为\"脍炙人口\""),
    dict(cat="文字", level="error", name="错别字：老两口", pattern=r"老俩口", advice="应为\"老两口\""),
    dict(cat="文字", level="error", name="错别字：蓝天白云", pattern=r"兰天白云", advice="应为\"蓝天白云\""),
    dict(cat="文字", level="error", name="错别字：杀戮", pattern=r"杀戳", advice="应为\"杀戮\""),
    dict(cat="文字", level="error", name="错别字：啰嗦", pattern=r"罗唆", advice="应为\"啰嗦\""),
    dict(cat="文字", level="warn", name="成语误用风险：炙手可热", pattern=r"炙手可热", advice="本义为权势大（含贬义），不可用作\"热门\""),
    dict(cat="文字", level="warn", name="成语误用风险：差强人意", pattern=r"差强人意", advice="本义为\"大体令人满意\"，非\"不满意\""),
    dict(cat="文字", level="warn", name="成语误用风险：首当其冲", pattern=r"首当其冲", advice="本义为\"最先受到冲击\"，非\"首先\""),
    dict(cat="文字", level="warn", name="成语误用风险：七月流火", pattern=r"七月流火", advice="本义为天气转凉，非\"炎热\""),
    dict(cat="文字", level="warn", name="成语误用风险：空穴来风", pattern=r"空穴来风", advice="语义两解，正式公文建议避免使用"),

    # ============ 政治表述（红线） ============
    dict(cat="政治", level="error", name="涉台严重错误表述", pattern=r"中华民国|两国关系|中台关系|台湾国",
         advice="涉台表述必须体现一个中国原则：台湾地区、中国台湾、两岸关系"),
    dict(cat="政治", level="warn", name="涉台表述需核对", pattern=r"(?<!中国)台湾(?!省|地区|同胞|岛|当局)",
         advice="涉台表述建议规范为\"台湾地区\"\"中国台湾\"，并与国家名并列时须特别谨慎"),
    dict(cat="政治", level="warn", name="涉港澳表述需核对", pattern=r"(?<!中国)(?<!特别行政区的)香港(?!特别行政区|特区|同胞)|(?<!中国)澳门(?!特别行政区|特区|同胞)",
         advice="建议规范为\"香港特别行政区\"或\"中国香港\"；内地与香港对应，不用\"大陆\""),
    dict(cat="政治", level="warn", name="民族旧称/不规范简称", pattern=r"满清|蒙族(?![自治])|回民(?![小]|群众)",
         advice="应使用规范民族称谓：满族（历史表述用\"清朝\"）、蒙古族、回族群众"),
    dict(cat="政治", level="error", name="歧视性表述", pattern=r"残废人?|瞎子|聋子|疯子|神经病|盲流",
         advice="应使用规范表述：残疾人、视力障碍者、精神障碍患者、进城务工人员"),
    dict(cat="政治", level="warn", name="领导人不规范称呼", pattern=r"(?:老板|老大|头儿)(?![板凳]|板)",
         advice="党内一律称\"同志\"，不使用\"老板\"\"老大\"等称呼"),
    dict(cat="政治", level="warn", name="理论表述疑似不完整", pattern=r"习近平(?:总书记)?(?:新时代)?(?!新时代中国特色社会主义思想)\S{0,4}思想(?!体系)",
         advice="重大理论表述须完整准确，如\"习近平新时代中国特色社会主义思想\""),

    # ============ 语法 ============
    dict(cat="语法", level="error", name="主语残缺（通过/在…下 + 使）",
         pattern=r"(?:通过|经过|在[^，。]{2,20}(?:下|中|上)|由于)[^。！？；]{0,40}?，?\s*(?:使|让|令)",
         advice="删去\"通过/在…下\"或删去\"使\"，让主语显明"),
    dict(cat="语法", level="warn", name="句式杂糅（原因是…造成的）",
         pattern=r"原因(?:是|在于)[^。！？]{0,30}(?:造成的|所致的)",
         advice="改为\"原因是…\"或\"是…造成的\"，二选一"),
    dict(cat="语法", level="warn", name="重复赘余（约…左右）",
         pattern=r"(?:约|大约|大概)[^。！？，]{0,10}?(?:左右|上下)",
         advice="\"约\"与\"左右\"重复，保留其一"),
    dict(cat="语法", level="warn", name="否定失当（防止不再）",
         pattern=r"(?:防止|避免|杜绝|防范)[^。！？]{0,10}?不(?:再|发生|出现)",
         advice="应为\"防止再次发生\"，去掉\"不\""),
    dict(cat="语法", level="warn", name="重复赘余（凯旋归来 / 亲眼目睹 / 免费赠送）",
         pattern=r"凯旋(?:归来|而归)|亲眼目睹|免费赠送|共同协商|过分(?:溺爱|苛求)|悬殊很大",
         advice="语义重复，删去冗余部分"),
    dict(cat="语法", level="info", name="\"提高…意识\"搭配不当",
         pattern=r"提高[^。！？，；]{0,8}(?:意识|观念)",
         advice="宜用\"增强意识\"；\"提高\"应搭配\"认识/水平/能力\""),
    dict(cat="语法", level="info", name="\"加强…责任\"搭配不当",
         pattern=r"加强[^。！？，；]{0,6}责任",
         advice="宜用\"压实责任\"\"强化责任\""),
]

# 文风：空话高频词
BLOAT_WORDS = [
    "进一步", "不断", "切实", "扎实", "大力", "积极", "认真", "深入",
    "全面", "狠抓", "充分", "高度", "严格", "努力",
]

# 网络/口语禁用词
COLLOQUIAL = [
    "yyds", "YYDS", "破防", "内卷", "躺平", "打call", "666", "绝绝子",
    "给力", "牛", "牛逼", "搞定", "搞掂", "拍脑袋", "拍板", "走形式",
]

# 文采取检：万能动词（缺少画面感，应替换为具体动作）
WEAK_VERBS = [
    "进行", "开展", "加以", "予以", "作出了", "实现了", "得到了", "受到",
]

# 文采取检：抽象名词（应替换为具体事实与数据）
ABSTRACT_NOUNS = ["水平", "能力", "机制", "体系", "格局", "意识", "实效"]

# 文采取检：陈旧套路开场
STALE_OPENINGS = [
    r"^[\s\S]{0,100}?(?:今天|现在)，我们(?:在这里)?(?:召开|举行|欢聚)",
    r"^[\s\S]{0,100}?在[^，。]{2,24}(?:的)?(?:正确|坚强)?领导(?:下|下，)",
    r"^[\s\S]{0,100}?(?:我|我们)?代表[^，。]{2,20}向[^，。]{0,20}表示",
]


# ---------------------------------------------------------------- 检查逻辑

def read_file(path: Path) -> str:
    """读取 .txt/.md 文件；.docx 需 python-docx，缺失时给出提示。"""
    suffix = path.suffix.lower()
    if suffix == ".docx":
        try:
            import docx  # type: ignore
        except ImportError:
            raise RuntimeError(
                "读取 .docx 需要 python-docx：pip install python-docx；"
                "或将文档另存为 .txt/.md 后再检查"
            )
        d = docx.Document(str(path))
        return "\n".join(p.text for p in d.paragraphs)
    for enc in ("utf-8", "utf-8-sig", "gbk", "gb18030"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    raise RuntimeError(f"无法解码文件：{path}")


def find_context(text: str, start: int, end: int, width: int = 28) -> str:
    """截取匹配处上下文。"""
    left = max(0, start - width)
    right = min(len(text), end + width)
    frag = text[left:right].replace("\n", " ")
    return f"…{frag}…"


def run_checks(text: str, ignore_cats=None) -> list:
    ignore_cats = set(ignore_cats or [])
    hits = []
    for rule in RULES:
        if rule["cat"] in ignore_cats:
            continue
        for m in re.finditer(rule["pattern"], text):
            hits.append(dict(
                cat=rule["cat"],
                level=rule["level"],
                name=rule["name"],
                advice=rule["advice"],
                match=m.group(0),
                context=find_context(text, m.start(), m.end()),
                pos=m.start(),
            ))
    return hits


def check_style(text: str) -> list:
    """文风检查：空话统计 + 长句 + 口语词。"""
    hits = []
    n_chars = len(re.sub(r"\s", "", text))

    counts = {w: text.count(w) for w in BLOAT_WORDS if text.count(w) >= 3}
    if counts:
        top = sorted(counts.items(), key=lambda kv: -kv[1])
        hits.append(dict(
            cat="文风", level="info", name="高频空话词",
            advice="考虑替换为具体事实与数据：" +
                   "；".join(f"{k}×{v}" for k, v in top[:8]),
            match="", context="", pos=-1,
        ))

    for w in COLLOQUIAL:
        for m in re.finditer(re.escape(w), text):
            hits.append(dict(
                cat="文风", level="warn", name=f"口语/网络用语：{w}",
                advice="公文应使用规范书面语，删除或替换为规范表述",
                match=w, context=find_context(text, m.start(), m.end()), pos=m.start(),
            ))

    # 长句检测（讲话稿适用）：超过 80 字无停顿标点
    for m in re.finditer(r"[^\n。！？；：，、]{81,}", text):
        hits.append(dict(
            cat="文风", level="info", name="超长句（>80字无停顿）",
            advice="讲话稿单句宜控制在30字内，长句须拆分",
            match=m.group(0)[:60] + "…",
            context=find_context(text, m.start(), m.end()), pos=m.start(),
        ))

    if n_chars == 0:
        hits.append(dict(cat="文风", level="warn", name="空文档", advice="",
                         match="", context="", pos=-1))
    return hits


def check_elegance(text: str) -> list:
    """文采体检：面向讲话、发言、总结、调研报告类材料（references/09 配套）。"""
    hits = []

    def add(level, name, advice, match="", pos=-1):
        hits.append(dict(cat="文采", level=level, name=name, advice=advice,
                         match=match,
                         context=(find_context(text, pos, pos + len(match))
                                  if pos >= 0 else ""),
                         pos=pos))

    n = len(re.sub(r"\s", "", text))
    if n < 100:
        return hits

    # 1. 万能动词
    weak = {}
    for w in WEAK_VERBS:
        c = text.count(w)
        if c >= 2:
            weak[w] = c
    if weak:
        first = sorted(weak.items(), key=lambda kv: -kv[1])[0][0]
        add("warn",
            "万能动词过多（" + "、".join(
                f"{k}×{v}" for k, v in
                sorted(weak.items(), key=lambda kv: -kv[1])[:6]) + "）",
            "替换为具体动词或具体事实：\"进行了走访\"→\"走遍了12个乡镇\"，"
            "详见 references/09 第一节\"炼字\"",
            match=first, pos=text.find(first))

    # 2. 名词化结尾（XX了……的提升/改善/提高）
    nm = list(re.finditer(
        r"(?:实现|得到|取得|获得)[了]?[^。！？；，]{0,14}?"
        r"(?:提升|提高|改善|加强|增强|优化|推进)",
        text))
    if nm:
        add("info", f"名词化结尾 {len(nm)} 处",
            "改为动词句或直接给事实：\"实现了能力的提升\"→\"独当一面的干部多了8个\"",
            match=nm[0].group(0), pos=nm[0].start())

    # 3. "的"字密度（定语拖沓）
    de = text.count("的")
    if de / n > 0.075:
        add("info", f"\"的\"字密度偏高（{de / n:.1%}）",
            "定语过长导致句子拖沓。拆长句、删多余\"的\"，目标降到 6% 以下")

    # 4. 抽象名词密度
    ab = sum(text.count(x) for x in ABSTRACT_NOUNS)
    if ab / n > 0.02:
        add("info", f"抽象名词偏多（合计 {ab} 处）",
            "用事实和数据替代抽象名词：\"党建水平提升\"→\"23个合作社建起了党小组\"")

    # 5. 句长
    sentences = [s for s in re.split(r"[。！？；\n]", text) if len(s.strip()) > 4]
    if sentences:
        lengths = [len(s.strip()) for s in sentences]
        avg = sum(lengths) / len(lengths)
        longs = [s for s in sentences if len(s.strip()) > 60]
        if avg > 45:
            add("warn", f"平均句长偏长（{avg:.0f} 字）",
                "讲话稿单句宜 ≤30 字。拆分长句，在情绪高点处改用短句提气")
        elif longs:
            add("info", f"存在 {len(longs)} 处超长句（>60字）",
                "建议拆分", match=longs[0].strip()[:50] + "…",
                pos=text.find(longs[0].strip()[:20]))

    # 6. 命令/排比句式泛滥
    yao = len(re.findall(r"(?:要|必须|应该|坚持|强化|加强|提高|增强|提升)(?=[^\n]{4,})",
                         text))
    if yao >= 8:
        add("info", f"\"要/必须/坚持\"类句式 {yao} 处",
            "命令句式过多易致听觉疲劳。穿插设问、案例、数据，做到整散结合")

    # 7. 感叹号
    bang = text.count("！")
    if bang >= 3:
        add("info", f"感叹号 {bang} 处",
            "公文与讲话中的抒情需克制，感叹号建议控制在 3 处以内")

    # 8. 陈旧套路开场（只检查开头约 200 字）
    head = text[:200]
    for pat in STALE_OPENINGS:
        m = re.search(pat, head)
        if m:
            add("info", "开场为常见套路句",
                "开场是全篇最贵的位置。建议改用场景式（一个具体画面或案例）"
                "或设问式（一个问题）切入，详见 references/09 第四节\"炼构\"",
                match=m.group(0)[:40], pos=m.start())
            break

    # 9. 缺少量化支撑
    if n > 400 and not re.search(
            r"\d+(?:\.\d+)?\s*(?:%|％|个|万元|亿元|人|户|家|公里|亩|吨|项|件|次|个百分点)",
            text):
        add("warn", "全文缺少量化数据",
            "总结/讲话/调研类材料应有数据支撑。补充数据，或用具体事例替代空泛表述")

    return hits


def stats(text: str) -> dict:
    n = len(re.sub(r"\s", "", text))
    return dict(
        字符数=n,
        预计朗读分钟=round(n / 210, 1) if n else 0,
        段落数=len([p for p in text.split("\n") if p.strip()]),
    )


LEVEL_ORDER = {"error": 0, "warn": 1, "info": 2}
LEVEL_LABEL = {"error": "【错误】", "warn": "【提醒】", "info": "【提示】"}


def report(path: Path, hits: list, st: dict, out_json: bool = False):
    if out_json:
        return dict(file=str(path), stats=st, issues=hits)

    print("=" * 72)
    print(f"公文自检报告：{path}")
    print("=" * 72)
    print(f"字数 {st['字符数']}  |  预计朗读 {st['预计朗读分钟']} 分钟  |  段落 {st['段落数']}")
    print()

    if not hits:
        print("✅ 未发现问题。")
        return 0

    hits.sort(key=lambda h: LEVEL_ORDER.get(h["level"], 9))
    by_level = {}
    for h in hits:
        by_level.setdefault(h["level"], []).append(h)

    for lv in ("error", "warn", "info"):
        items = by_level.get(lv, [])
        if not items:
            continue
        print(f"{LEVEL_LABEL[lv]} 共 {len(items)} 项")
        print("-" * 72)
        for i, h in enumerate(items, 1):
            print(f"{i}. [{h['cat']}] {h['name']}")
            if h["match"]:
                print(f"   命中：{h['match'][:60]}")
            if h["context"]:
                print(f"   上下文：{h['context']}")
            if h["advice"]:
                print(f"   建议：{h['advice']}")
        print()

    n_err = len(by_level.get("error", []))
    n_warn = len(by_level.get("warn", []))
    print("=" * 72)
    print(f"合计：错误 {n_err} 项，提醒 {n_warn} 项，提示 {len(by_level.get('info', []))} 项")
    print("=" * 72)
    return 1 if n_err else 0


# ---------------------------------------------------------------- 入口

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="党政机关公文成稿自检工具（GB/T 9704—2012 等规范）")
    ap.add_argument("files", nargs="+", help="待检文件（.txt/.md/.docx）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--stats", action="store_true", help="只输出统计信息")
    ap.add_argument("--ignore", nargs="*", default=[],
                    help="跳过的检查类别，如：文风 政治 层次")
    args = ap.parse_args(argv)

    results = []
    exit_code = 0

    for f in args.files:
        p = Path(f)
        if not p.exists():
            print(f"❌ 文件不存在：{p}", file=sys.stderr)
            exit_code = max(exit_code, 2)
            continue
        try:
            text = read_file(p)
        except Exception as e:
            print(f"❌ 读取失败 {p}：{e}", file=sys.stderr)
            exit_code = max(exit_code, 2)
            continue

        st = stats(text)
        if args.stats:
            print(f"{p}\t字数 {st['字符数']}\t朗读约 {st['预计朗读分钟']} 分钟")
            continue

        hits = (run_checks(text, args.ignore)
                + ([] if "文风" in args.ignore else check_style(text))
                + ([] if "文采" in args.ignore else check_elegance(text)))

        if args.json:
            results.append(report(p, hits, st, out_json=True))
        else:
            exit_code = max(exit_code, report(p, hits, st))

    if args.json:
        print(json.dumps(results if len(results) != 1 else results[0],
                         ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
