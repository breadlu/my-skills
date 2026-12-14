---
name: gov-work-summary-report
display_name: 机关工作总结汇报材料写作
display_name_en: Government Work Summary & Report Writer
description: 为机关、事业单位、国有企业工作人员撰写工作总结和汇报材料。根据用户提供的零散工作记录、数据、台账、往期材料，生成年度/半年/季度/月度工作总结、专项工作汇报、述职报告、迎检汇报材料，按"主要工作及成效—存在问题—下步打算"结构组织，可输出符合公文格式的 Word。触发词：工作总结、年终总结、半年总结、季度总结、工作汇报、汇报材料、述职报告、专项汇报、迎检材料、下步打算。
description_zh: 把零散的工作记录、数据和台账整理成结构规范、语言得体的工作总结与汇报材料，支持年度/半年/季度总结、专项汇报、述职报告，按"成效—问题—打算"框架成文，可直接导出公文格式 Word。仅供起草参考，请勿上传涉密材料。
description_en: Turns scattered work notes, figures and records into well-structured Chinese public-sector work summaries and briefing reports (annual, half-year, quarterly, special-topic, duty reports), organized as achievements – problems – next steps, with optional Word output in official document format. Drafting aid only; do not upload classified material.
examples_zh:
- "这是我们科室今年的工作记录和数据，帮我写一份年度工作总结，3000 字左右"
- "下周领导来调研，帮我把这些材料整理成一份 10 分钟的专项工作汇报"
- "根据这份上半年总结，写一份半年工作总结，突出亮点，问题和打算要具体"
examples_en:
- "Here are our section's work notes and figures for this year — write an annual summary of about 3,000 characters"
- "Leaders are visiting next week — turn these materials into a 10-minute briefing report"
- "Based on these notes, write a half-year summary that highlights achievements with concrete problems and next steps"
version: 1.0.0
author: "米晓兵"
---

# 机关工作总结汇报材料写作

当用户需要撰写工作总结、工作汇报、述职报告、迎检或调研汇报材料时，使用本技能。

## 安全与合规（必须遵守）

- 开始前提醒一次：**请勿上传涉密文件或内部敏感信息**；如用户提供的材料带有「秘密」「机密」「绝密」「内部」等密级或保密标识，停止处理并提示用户按本单位保密规定处理。
- **不编造事实和数据**：所有数字、案例、成效、排名、表彰只能来自用户提供的材料。缺少数据时用【待补充：××数据】占位，不要虚构。
- 不编造上级讲话原文、文件名称和文号；需要引用时用【待补充：文件名称/文号】占位，或使用用户提供的原文。
- 不涉及具体领导真实姓名、签发信息、公章；落款单位、日期用占位符。
- 成文末尾注明：「本稿为起草参考，须经本单位审核把关后使用」。

## 执行步骤

1. **明确写作要求**（信息不足时一次性问清，最多问 3 项，其余按默认）：
   - 材料类型：年度/半年/季度/月度总结、专项汇报、述职报告、迎检/调研汇报（见 @references/structure-guide.md）
   - 单位层级与报送对象：向上级报送、向本单位领导汇报、在会议上口头汇报
   - 篇幅：默认年度总结 3000–5000 字，半年/季度 2000–3000 字，专项汇报 1500–2500 字；口头汇报按每分钟约 250 字换算
2. **梳理素材**：把用户材料按工作条线归类，列出「工作事项—具体做法—量化成效」清单；标出缺数据、缺案例的地方。素材较多时，先把提纲给用户确认，再写全文。
3. **搭建结构**：按 @references/structure-guide.md 选择对应结构。正文一般为：
   - 开头：一段概述（时间段、总体情况、核心成效），不超过 200 字
   - 一、主要工作及成效（3–6 条，每条「小标题 + 做法 + 数据/案例」）
   - 二、存在的问题和不足（2–4 条，具体、可改进，不空泛）
   - 三、下步工作打算（与问题对应，写明举措，能量化的写明目标和时限）
4. **撰写正文**：按 @references/language-guide.md 的语言要求写作——
   - 小标题凝练、对仗或句式一致；
   - 成效用「做法 + 数据 + 对比」表述，如「同比增长 ×%」「较年初目标超额 ×个百分点」；
   - 问题写实，避免「认识不够深」「力度不够大」一类空话，落到具体环节；
   - 打算对应问题，一一回应。
5. **层级序号**：严格使用「一、」→「（一）」→「1.」→「（1）」四级序号，不跳级、不混用。
6. **输出**：
   - 默认在对话中输出全文（Markdown），先给提纲再给正文；
   - 用户需要 Word 时，按 @templates/docx-format.md 的公文排版要求生成 .docx；
   - 文末附「待补充清单」，列出所有【待补充】占位项。
7. **修改**：用户要求压缩/扩写/改口吻（书面报送 ↔ 口头汇报）时，保持事实不变，只调整篇幅和表达。

## 注意事项

- 同一份材料中，同一数据前后一致；百分比、金额、单位统一。
- 口头汇报稿语句要短、少用长定语，适当加「下面，我从三个方面汇报」这类过渡语。
- 述职报告用第一人称「本人」「我」，并包含德、能、勤、绩、廉等方面（按用户单位要求取舍）。
- 不对单位或个人作政治评价，不写与工作无关的内容。
