> [!IMPORTANT]
> **已统一升级并入旗舰总仓 [`ChaoanLi/PaperArsenal`](https://github.com/ChaoanLi/PaperArsenal)** —— `peer-anchor`、`academic-writing` 四技能套件与全闭环自主科研引擎（`arsenal top` SSH 终端看板、`arsenal serve`、苏格拉底式对话对齐）现已合并至单一旗舰仓库持续维护：**[github.com/ChaoanLi/PaperArsenal](https://github.com/ChaoanLi/PaperArsenal)** · **[在线交互展示](https://chaoanli.github.io/PaperArsenal/)**。

<div align="center">

<img src="assets/banner.svg" alt="peer-anchor：面向统计/数学期刊、机器学习顶会与 NSF/NIH 科研基金的同侪盲审锚定评估与迭代引擎" width="880">

<br>

[![CI](https://github.com/ChaoanLi/peer-anchor/actions/workflows/ci.yml/badge.svg)](https://github.com/ChaoanLi/peer-anchor/actions/workflows/ci.yml)
&nbsp;[![version](https://img.shields.io/badge/version-0.5.0-2e3a8c?style=flat-square)](CHANGELOG.md)
&nbsp;[![venues](https://img.shields.io/badge/支持目标-统计与数学期刊_%C2%B7_ML顶会_%C2%B7_NSF/NIH基金-2e3a8c?style=flat-square)](#内置支持的期刊顶会与科研基金项目)
&nbsp;[![license](https://img.shields.io/badge/license-MIT-2e3a8c?style=flat-square)](LICENSE)
&nbsp;![python](https://img.shields.io/badge/python-3.10%2B_%C2%B7_零第三方依赖-334155?style=flat-square)

**[English](README.md)** · **简体中文** · **[CI 强校验能力清单](CAPABILITIES.md)** · **[智能体工作流协议 (`AGENTS.md`)](AGENTS.md)** · **[交互式定位看板示例](docs/demo/dashboard.html)** · **[统计方法论与可识别性边界](METHODOLOGY.md)**

</div>

**普通 AI 审稿给你的初稿打 `7.5 / 10`——如果把目标期刊或基金真正录用的 10 篇同方向代表作混在一起盲审，它能排第几？差在哪一步？**

`peer-anchor` 将 [`mikutyan4/P-Accept`](https://github.com/mikutyan4/P-Accept)（MIT）开创的“同侪盲审锚定排序”范式系统扩展至**统计学、应用数学、不确定性量化（UQ）顶刊**、**机器学习顶会**以及 **NSF / NIH 科研基金**：自动在本地完成隐私保护的近年代表作匹配、提炼**确定性期刊/基金口味画像（Venue Taste Card）**、物理隔离评估**科学价值（$V$）与证据可信度（$H$）**、执行正反双向挑刺与举证对决，并给出改稿边际收益最高的短板清单。

```bash
npx skills add ChaoanLi/peer-anchor -g
```

[工作原理](#工作原理) · [三层诚实统计报告阶梯](#三层诚实统计报告阶梯拒绝伪精确概率) · [内置期刊/顶会/基金清单](#内置支持的期刊顶会与科研基金项目) · [快速上手](#快速上手) · [姊妹改稿套件 (`academic-writing`)](#姊妹仓库论文写作与交互式改稿套件-academic-writing)

---

## 为什么要做 `peer-anchor`

把 AI 顶会的接收率预测迁移到**统计/数学期刊**（*AoS*、*JASA*、*Biometrika*、*Technometrics*、*SIAM/ASA JUQ*、*JMLR*）和**科研基金**（*NSF DMS / CISE*、*NIH R01*），必须正面解决三个核心科学问题：

1. **拒稿分布不可观测（$f_0$ 不可识别性）**：OpenReview 公开被拒稿件（$Y=0$），因此可以拟合二元录用概率模型；但学术期刊与基金委从不公开被拒手稿，且决策是**主编/AE 初筛 Desk-Reject $\rightarrow$ 多轮 R&R $\rightarrow$ 录用**（或专家组会评 + 项目主任组合平衡）的多级漏斗。硬把 ICLR 拟合出的公式套在 *Annals of Statistics* 或 *NSF* 上报出一个 `78.4%` 录用率，在统计学上是典型的伪精确。
2. **期刊/基金隐性口味与一票否决项（Desk-Reject Vetoes）**：一篇纯理论加合成模拟的好文章在 *AoS* 或 *Bernoulli* 完全契合，但投到 90% 同类文章都带深入真实案例的 *JASA* 或 *Technometrics* 就极易被 AE 直接退稿；同样，包装华丽但核心问题平庸的“安全灌水文（Safe Toy）”只有通过**科学价值（$V$）与证据可信度（$H$）物理隔离 + 调和均值门控**才能被精准识别。
3. **初稿 vs. 多轮返修终稿及真实 `.tex` 源码逐节排版校准**：不仅自动回溯同侪论文的 **`arXiv v1` 初投预印本**并支持冻结同侪队列（`compare-runs`），还支持自动下载目标顶会/顶刊同方向真实录用论文的 **arXiv `.tex` LaTeX 源码包**（`--fetch-tex` / `tex-fingerprint`），提取 **23 维逐节 `.tex` 结构指纹**（`peer_tex_fingerprint.json`），一眼抓出“摘要塞未定义公式、引言切成 7 个 `Why...` 豆腐块、满屏 `(Q1)/(Q2)` 设问”等偏离真实标杆的 AI 用力过猛痕迹。

---

## 工作原理

<div align="center">
<img src="assets/workflow.svg" alt="五阶段工作流：零泄露同侪检索、确定性口味画像与否决项筛查、盲审 V×H 隔离排序、双向正反方举证对决、冻结队列改稿闭环" width="880">
</div>

1. **零付费 Key & 零草稿外泄的同侪匹配**：通过 **Crossref**、**DBLP**、**NSF Award Search API v1**、**NIH RePORTER API v2**（及可选 **OpenAlex**）拉取目标期刊/项目的公开元数据，在**你本机离线**运行 BM25 + 双词 TF-IDF + 最大边际相关性（MMR，自动折叠同一合作组或 NSF `Collaborative Research` 双胞胎立项），未发表草稿正文绝不上传外部搜索引擎。
2. **确定性期刊/基金口味画像（Venue Taste Card）**：在调用任何大模型之前，先定量提取目标队列的真实数据占比、定理密度、复现代码声明比例、主题内聚分位数、页数区间与 NSF Broader Impacts 要求。
3. **严格加密洗牌盲化（`Doc_01 .. Doc_11`）**：自动剥离作者、单位、致谢、基金号、GitHub 链接与期刊录用页眉，截齐文本预算，真实身份映射仅保存在 `.sealed_manifest.json`（严禁传给任何评估子智能体）。
4. **宿主子智能体隔离盲评（`Stage A -> Stage B -> Stage C`）**：
   - *Stage A*：无打分事实骨架提取（强制附带 $\le 25$ 词原文逐字引文并由脚本自动核验防幻觉，附带预训练记忆探测）。
   - *Stage B*：$M=3$ 组随机置换下物理隔离的**科学价值（$V$）**与**证据可信度（$H$）**全序盲排 + 防灌水调和门控。
   - *Stage C*：抽取分层锚点同侪，正反交换顺序执行 `(草稿, 同侪)` 与 `(同侪, 草稿)` **挑刺官（Prosecutor）$\rightarrow$ 原文证据辩护人（Defender）$\rightarrow$ 裁判（Judge）** 双向对决（顺序翻转导致结论不一自动判为平局 `TIE`，严格消除位置偏置）。
5. **交互式定位看板与工作台直连**：自动生成 [`docs/demo/dashboard.html`](docs/demo/dashboard.html)、`report.md`、`positioning.json` 以及符合 `aw.review/1` 标准的 `bottlenecks.review.json`，一键导入 [`ChaoanLi/academic-writing`](https://github.com/ChaoanLi/academic-writing) 的 HTML 审阅台完成改稿闭环。

---

## 三层诚实统计报告阶梯（拒绝伪精确概率）

详见 [`METHODOLOGY.md`](METHODOLOGY.md)：

| 报告层级 | 触发场景 | 输出的统计量与诚实边界 |
| :--- | :--- | :--- |
| **Tier A：同侪盲审锚定分位** *（期刊与基金默认）* | 目标期刊/基金匹配到 $K \ge 6$ 篇已发表论文或获批立项（无公开拒稿集） | 报告**同侪胜率分位**（$\hat{q}_V, \hat{q}_H \in [0, 1]$）、**90% Jeffreys $\mathrm{Beta}(w+\tfrac{1}{2}, K-w+\tfrac{1}{2})$ 区间**、置换稳定性、双向对决一致性、Safe-Toy 预警及 Desk-Reject 否决项核查；**绝不编造未经验证的录用概率百分比**。 |
| **Tier C：外部拒稿校准概率** | 具备 OpenReview 公开拒稿与录用留出集校准参数的会议（默认 `ICLR`；`NEURIPS`、`ICML`、`AISTATS` 默认采用 Tier A 同侪分位） | 输出 Tier A 全部同侪分位指标，**同时**报告对称 Borda 先验赔率校准后的 $P(\text{Accept})$ 及其留出集验证样本量 $N$、ROC-AUC 与校准误差 ECE。 |
| **Tier D：仅描述性口味画像** | 可获取的已验证同侪不足 6 篇（严禁拿无关预印本凑数） | 仅输出确定性 **Venue Taste Card** 与编辑部初筛否决项检查，自动放弃分位数推断。 |

---

## 内置支持的期刊、顶会与科研基金项目

运行 `python skills/peer-anchor/scripts/peer_anchor_cli.py venues` 查看完整注册表（付费墙期刊亦可传入 `--local-dir` 本地 PDF/TeX 目录）：

- **统计、运筹/管理科学与不确定性量化期刊（Tier A）**：`AOS`、`JASA-TM`、`JASA-ACS`、`BIOMETRIKA`、`JRSSB`、`TECHNOMETRICS`、`AOAS`、`JBES`、`MANAGEMENT-SCIENCE`（*Management Science*，别名 `MS`）、`OPERATIONS-RESEARCH`（*Operations Research*，别名 `OR`）、`MSOM`、`SIAM-JUQ`、`BERNOULLI`、`JMLR`（任意未列出的其他英文期刊名称亦支持通过 Crossref 自动解析 ISSN 拉取同侪）。
- **机器学习与计算机视觉会议（Tier C / Tier A）**：`ICLR`、`NEURIPS`、`ICML`、`AISTATS`、`CVPR`。
- **科研基金（Tier A）**：`NSF-DMS-STAT`（NSF 数学科学部统计学项目）、`NSF-DMS-CM`（NSF 计算数学项目）、`NSF-CISE-III`（NSF CISE 基础机器学习与数据项目）、`NIH-R01-BIOSTAT`（NIH R01 生物统计与定量方法，自动剔除会议/暑期学校资助并按核心项目号折叠合作双胞胎与延续年度）。

---

## 快速上手

```bash
# 一键安装 Skill（支持 Claude Code、Codex、Antigravity、Cursor 等）
npx skills add ChaoanLi/peer-anchor -g
```

在 AI 编程助手中直接提问：
```text
用 peer-anchor 把我的 main.tex 锚定到 JASA-TM（检索 2024-2026 年 10 篇同方向已发表代表作）。
先生成期刊口味画像和初筛风险排查，再通过隔离子智能体跑完 Stage A/B/C 盲审对决，生成 dashboard.html，并告诉我最能扭转劣势对决的 2 项核心修改。
```

---

## 姊妹仓库：论文写作与交互式改稿套件（`academic-writing`）

`peer-anchor` 负责**选刊定位与找出制约接收的核心科学短板**，绝不越权偷改你的手稿。定位出短板后，直接配合姊妹库使用：

- **[`ChaoanLi/academic-writing`](https://github.com/ChaoanLi/academic-writing)** —— 直接读取 `peer-anchor` 导出的 `bottlenecks.review.json`，在**离线交互式 HTML 分类 Diff 工作台（`paper-workbench`）**中审批修改、核验 CSV 数值溯源（`paper-rigor`）、打磨数学证明与 Z-Lab 图表规范（`academic-writing`），并生成符合 JASA ACS / NeurIPS 规范的复现或双盲匿名代码包（`code-release`）。

## 致谢与许可协议

- 同侪盲审锚定排序、科学价值与证据可信度解耦及 OpenReview Borda 校准思想参考并致谢 **[`mikutyan4/P-Accept`](https://github.com/mikutyan4/P-Accept)**（MIT License）。
- 文献与立项元数据按规范礼貌调用 **Crossref**、**arXiv**、**DBLP**、**OpenAlex**、**NSF Award Search** 与 **NIH RePORTER** 公开接口。

采用 [MIT License](LICENSE) 开源发布，引用信息见 [`CITATION.cff`](CITATION.cff)。
