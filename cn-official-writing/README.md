# 公职人员写作技能 / Chinese Official Document Writing

> 党政机关及公职人员文字材料写作技能：15种法定公文、调研报告、总结汇报、述职、会议发言、领导讲话稿的写法、模板、GB/T 9704—2012 格式规范与文风文采锤炼。
>
> Writing assistant for Chinese Party and government organs: 15 statutory document types, research reports, work summaries, meeting speeches and leader speeches — methods, templates, GB/T 9704-2012 formatting, and style refinement.

- Version: 1.0.0
- Author: 招财喵com
- Category: document
- License: MIT（见 `LICENSE.txt`）

---

## 中文说明

### 能做什么

| 类别 | 覆盖内容 |
| --- | --- |
| **法定公文** | 15种文种（请示、报告、通知、通报、意见、批复、函、纪要、决定、决议、命令、公报、公告、通告、议案）的适用、结构、结尾用语、禁止事项 |
| **综合材料** | 工作总结、汇报材料、述职述廉、民主生活会对照检查、经验材料、简报信息、工作要点、实施方案 |
| **调研报告** | 调研"五字诀"（深实细准效）、六步流程、8种调研方法、4种结构模式、调研纪律 |
| **会议与讲话** | 领导讲话稿、表态发言、经验交流发言、研讨发言、即席发言、主持词、12类礼仪文书、座次规则 |
| **格式规范** | GB/T 9704—2012 全部18个格式要素的版式参数、行文规则、涉密规定 |
| **文采锤炼** | 五炼技法（炼字/炼句/炼象/炼构/炼情）、12项增色技法、古诗文引用库、30组破套话改写、4组润色前后案例 |
| **成稿自检** | `scripts/check_gongwen.py` 自动检查10类问题 |

### 触发词

写公文、写材料、写讲话稿、写发言稿、写总结、写汇报、写调研报告、写述职报告、起草通知、请示、批复、函、纪要、对照检查、经验材料、简报、主持词、会议发言、润色、有文采、公文格式检查

### 典型用法

```
帮我起草一份关于××的请示
写一份全县乡村振兴工作推进会上的领导讲话稿（40分钟）
把这份工作总结润色一下，让它更有文采
检查这份通知的公文格式是否规范
帮我拟一份调研方案，主题是××
```

### 附带的自检脚本

```bash
python scripts/check_gongwen.py 文稿.md            # 全量检查
python scripts/check_gongwen.py 通知.md --ignore 文采  # 法定公文跳过文采取检
python scripts/check_gongwen.py 讲话稿.md --json   # JSON 输出
python scripts/check_gongwen.py 讲话稿.md --stats  # 字数与预计朗读时长
```

检查类别：文号、日期、层次序数、标点、数字、文字（错别字/成语误用）、政治表述、语法、文风、文采。
退出码：0=无错误；1=存在错误级问题；2=文件读取失败。

### 附带成稿 Word 生成脚本

将 Markdown 成稿一键转换为符合 GB/T 9704—2012 与下述排版参数的 `.docx`：

```bash
python scripts/md_to_docx.py 文稿.md            # 输出 文稿.docx（默认带页码）
python scripts/md_to_docx.py 文稿.md --out 成文.docx
python scripts/md_to_docx.py 文稿.md --no-indent   # 关闭正文首行缩进
python scripts/md_to_docx.py 文稿.md --redhead "XX县人民政府文件" --docno "X政发〔2026〕1号"   # 红头 + 发文字号
python scripts/md_to_docx.py 文稿.md --no-page     # 关闭页码
```

排版参数（与第①铁律、第⑤步交付一致）：

| 项目 | 参数 |
| --- | --- |
| 标题 | 方正小标宋_GBK，二号（22pt），居中 |
| 正文 | 方正仿宋_GBK，三号（16pt） |
| 一级标题（一、） | 方正黑体_GBK，三号，**首行缩进 2 字**，独占一行 |
| 二级标题（（一）） | 方正楷体_GBK，三号，**首行缩进 2 字**，独占一行 |
| 三级标题（1. / 1、） | 方正仿宋_GBK，三号，加粗，**首行缩进 2 字**，独占一行 |
| 文中数字、字母 | Times New Roman（rFonts 自动切换） |
| 行间距 | 固定值 28 磅 |
| 页面边距 | 上 3.7 / 下 3.5 / 左 2.8 / 右 2.6 cm |
| 正文首行缩进 | 2 字符 |
| 落款与日期 | 右对齐 |
| 红头（可选） | `--redhead` 生成红色发文机关标志（小标宋二号居中）；`--docno` 追加居中发文字号（仿宋三号），红色分隔线落其下 |
| 页码（默认开） | 单页右空一字、双页左空一字，四号半角宋体，`— N —` 格式；`--no-page` 关闭 |

小标题（（一）/1.）与说明文字同行时：标题标记独占一行（用标题字体）、**末尾不加点号**（如「（一）广告内容」而非「（一）广告内容。」），其后的说明文字自动另起一行、改用正文字体（仿宋）并**首行缩进 2 字**。一级「一、」、二级「（一）」、三级「1.」**均首行缩进 2 字、独占一行**，与图示「开头缩进 2 个字格」一致；正文每段开头同样缩进 2 字。**大标题（文档标题）之后自动空一行**再排主送机关/正文。期请语（"妥否，请批示。"等）始终作为独立正文段落、左对齐且首行缩进 2 字，不会被误判为右对齐的落款。
| 段前/段后间距 | 0（仅固定行距控制行间隙） |
| 源文件空行 | 全部丢弃，正文完全连续、不夹空行（红头与标题之间的分隔空行由程序单独生成） |
| 小标题与同行正文 | "一、/（一）/1." 用对应标题字体，其后说明文字自动改用正文字体（仿宋），避免整行误用标题字体 |

层级自动识别：行首「一、」→一级、「（一）」→二级、「1. / 1、」→三级；第一行作为标题居中；首个层级标题前以全角冒号结尾的短行视为主送机关（不缩进）；含「YYYY年M月D日」的落款行及 preceding 机关署名行自动右对齐。红头需显式用 `--redhead` 指定发文机关标志文字；页码默认开启、奇偶数页分别靠右/靠左并各空一字。纯 Python 标准库实现，无需安装 python-docx。

### 目录结构

```
cn-official-writing/
├── SKILL.md                      # 主入口：铁律、工作流、文种决策树、资源路由
├── README.md                     # 本文件
├── LICENSE.txt                   # MIT
├── _meta.json                    # 市场元数据（display_name/emoji/color/tags 等）
├── _icon.png                     # 封面图标
├── references/
│   ├── 01-法规依据与格式规范.md
│   ├── 02-法定公文文种写法与模板.md
│   ├── 03-调研报告写作.md
│   ├── 04-总结汇报述职等综合材料.md
│   ├── 05-会议发言与主持词礼仪文书.md
│   ├── 06-领导讲话稿起草.md
│   ├── 07-语言规范与易错清单.md
│   ├── 08-常用句式与素材库.md
│   └── 09-文稿文采锤炼.md
├── scripts/
│   ├── check_gongwen.py          # 成稿自检工具（仅用 Python 标准库）
│   └── md_to_docx.py             # Markdown → GB/T 9704 规范 .docx（仅用 Python 标准库）
└── assets/
    └── 空白骨架模板.md            # 19类文种可直接复制的骨架
```

### 规范依据

- 《党政机关公文处理工作条例》（中办发〔2012〕14号）
- 《党政机关公文格式》GB/T 9704—2012
- GB/T 15834—2011《标点符号用法》
- GB/T 15835—2011《出版物上数字用法》
- 《关于在全党大兴调查研究的工作方案》（中共中央办公厅2023年3月印发）
- 《关于解决形式主义突出问题为基层减负的通知》
- 习近平《努力克服不良文风 积极倡导优良文风》（2010年5月12日中央党校讲话）
- 毛泽东《反对党八股》（1942）

### 免责声明

1. 本技能提供的是**写作方法与格式规范**，不替代本单位办公（厅）室的具体口径与审核流程。正式发文须按程序审核、签发、用印。
2. 引用党和国家领导人讲话、法律法规、中央文件时，**必须核对原文**并注明时间场合与文号。本技能只保证格式与结构正确，不保证所引内容的原文准确性。
3. 涉及具体数据、本地政策口径的内容，本技能会使用占位符标注，**不会编造**。请使用者以本单位实际数据填充。
4. 涉密公文的处理须严格遵守《中华人民共和国保守国家秘密法》及本单位保密规定。

---

## English

### What it does

A writing skill for Chinese Party and government organs. Covers the 15 statutory
official-document types defined by the *Regulations on the Handling of Official
Documents of Party and Government Organs*, plus research reports, work summaries,
performance reviews, meeting speeches, leader speeches, meeting moderation scripts,
and ceremonial documents. Ships with GB/T 9704-2012 formatting parameters and a
self-check script.

### Triggers

official document, government writing, 公文, 讲话稿, 调研报告, 工作总结, 述职报告,
会议发言, 主持词, 公文格式, 润色

### Usage

```
Draft a 请示 (request for instructions) on ...
Write a 40-minute leader speech for the rural revitalization conference
Polish this work summary to make it more vivid
Check whether this 通知 complies with GB/T 9704-2012
```

### Bundled script

```bash
python scripts/check_gongwen.py draft.md
python scripts/check_gongwen.py draft.md --ignore 文采   # skip style checks
python scripts/check_gongwen.py draft.md --json
```

Checks 10 categories: document numbers, dates, hierarchical numbering, punctuation,
numerals, typos and misused idioms, politically sensitive wording, grammar,
generic filler words, and stylistic quality. Exit codes: 0 = no errors,
1 = errors found, 2 = file read failure.

### Disclaimer

This skill provides writing methods and formatting standards only. It does not
replace your organization's review and approval process. Quotations from leaders'
speeches, laws and regulations must always be verified against the original text.
The skill never fabricates data or quotations — placeholders are used where facts
are unknown.

---

## Changelog

| Version | Changes |
| --- | --- |
| 1.0.0 | 初版：9份参考文件（法规规范、法定公文、调研报告、综合材料、会议发言、领导讲话、语言规范、句式素材、文采锤炼）+ 自检脚本 + 19类空白骨架模板 |
| 1.1.0 | 新增 `scripts/md_to_docx.py`：Markdown → GB/T 9704 规范 .docx（标题方正小标宋_GBK 二号、正文方正仿宋_GBK 三号、一/二/三级标题黑体/楷体/仿宋加粗、数字字母 Times New Roman、行距固定值28磅、页边距上3.7/下3.5/左2.8/右2.6cm、首行缩进2字符、落款右对齐），纯标准库实现 |
| 1.2.0 | `md_to_docx.py` 增加红头与页码：--redhead 生成红色发文机关标志+红色分隔线、--docno 追加居中发文字号；页码默认开启（单页右空一字、双页左空一字，四号半角宋体「— N —」），--no-page 关闭 |
| 1.3.0 | `md_to_docx.py` 优化排版：① 源文件空行全部丢弃，正文段落完全连续、不夹空行；② 层级小标题与同行说明文字分字体（"一、/（一）/1." 用标题字体，其后说明文字改用正文仿宋），修正整行误用标题字体的问题；段前段后间距显式置 0 |
| 1.4.0 | `md_to_docx.py` 小标题版式优化（依据图示「开头缩进 2 个字格」）：二级「（一）」、三级「1.」标题标记**独占一行**且首行缩进 2 字，其后的说明文字**另起一行**改用正文仿宋并缩进 2 字；一级「一、」保持顶格独占一行；正文每段开头均缩进 2 字 |
| 1.5.0 | `md_to_docx.py` 细节修正（对照公文图示）：① 各层级小标题**末尾不再加点号**（如「（一）广告内容」而非「（一）广告内容。」）；② **大标题（文档标题）之后自动空一行**再排主送机关/正文；③ 一级标题保持**顶格不缩进** |
| 1.6.0 | `md_to_docx.py` 版式修正（依据用户图示/意见）：① **一级标题「一、」改为首行缩进 2 字**（此前为顶格），与二/三级标题、正文保持一致；② 修复**期请语「妥否，请批示。」被误判为右对齐落款**的 bug——`post_process` 的落款回溯原本会把日期前若干行中匹配机构名正则的文字标成 sign，期请语恰好命中正则而被右对齐；现于回溯中排除含「妥否/当否/可否」的段落，使其回归独立正文段、左对齐且缩进 2 字 |
