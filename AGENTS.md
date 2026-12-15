# Repository Instructions

## Purpose

This repository publishes `zhouxianzhong.cn`, a personal academic site and course hub. The public site runs as a Cloudflare Worker using static assets from `dist/`.

## Source Of Truth

| Concern | Authoritative location |
| --- | --- |
| Public homepage shell | `website/index.html`, `website/styles.css`, `website/script.js` |
| Reference code, experimental inputs and results | Root-level `<course-slug>/` directories |
| Editable course sources | `website/content/<course-slug>/` |
| Publishable course snapshots | `website/public/courses/<course-slug>/` |
| Cloudflare build output | `dist/` (generated, do not edit) |
| VLSI private reference archive | `website/content/vlsi-testing-technology/reference/` (local-only, ignored) |

Never edit generated files in `dist/` or generated presentation HTML in `website/public/courses/*/presentation/`. Fix the source in `website/content/`, rebuild it, and replace the corresponding published snapshot.

Keep website writing and presentation sources in `website/content/`. Put examples, scripts, data, simulations and results under each root-level course directory. Never copy a whole course project or private archive into the website. Keep raw simulation runs together with their relative paths. The SiC JBS project is in `microelectronic-device-modeling/sic-jbs-1200v/`.

## Course Mapping And References

| Course | Public path | Source or examples | Course references |
| --- | --- | --- | --- |
| Python 编程基础 | `/courses/python-basic/` | `python-basic/` | Notebook and Python examples under day1 through day6 |
| Python 数据分析 | `/courses/python-data-analysis/` | `python-data-analysis/` | data/, scripts/, results/run_all.ps1 and requirements.txt |
| FPGA 系统设计 | `/courses/fpga-system-design/` | `fpga-system-design/` | verilog/, course-design/ and FPGA-Program/ |
| 嵌入式系统设计 | `/courses/embedded-system-design/` | `website/content/embedded-system-design/` | Slides and project descriptions here. Code and license in `embedded-system-design/` |
| 深度学习基础 | `/courses/deep-learning-fundamentals/` | `website/content/deep-learning-fundamentals/` | presentation/, syllabus.pptx and LICENSE-Ascend310B |
| VLSI 测试技术 | `/courses/vlsi-testing-technology/` | `website/content/vlsi-testing-technology/` | `src/references/README.md`; `src/plan/README.md`; `PRESENTATION.md`; `src/presentation/`; private archive indexed in `website/content/vlsi-testing-technology/REFERENCE_INDEX.md` |
| 微电子器件建模与仿真 | `/courses/microelectronic-device-modeling/` | `website/content/microelectronic-device-modeling/` | `src/README.md`, `src/plan/README.md`, `PRESENTATION.md`, `src/presentation/` |
| 强化学习学习笔记 | `/courses/reinforcement-learning/` | `reinforcement-learning/` | reinforcement_learning.ipynb and accompanying images |
| Python 科学计算中文译本 | `/courses/python-scientific-computing/` | `python-scientific-computing/` | Readme.md, book/, LICENSE and LICENSE.TXT |

The five legacy courses with examples only have frozen snapshots. Restore their full editable sources from commit `6861600` before regenerating them. Root builds map legacy code links to current paths.

The public course index is `website/public/courses/index.html`; `website/public/courses/README.md` records the published-path mapping.

## VLSI Reference Boundary

The complete local reference archive is:

```text
website/content/vlsi-testing-technology/reference/
```

It is private, Git-ignored, and must not be copied into `website/public/courses/`, `dist/`, or any public asset directory. It contains copyrighted books and unpublished course material.

The authoritative public bibliography is:

```text
website/content/vlsi-testing-technology/src/references/README.md
```

The archive index and evidence-use rules are in:

```text
website/content/vlsi-testing-technology/REFERENCE_INDEX.md
```

Historical `reference/presentation-v1/` files are not the current presentation source. They document the first version that failed the coverage audit. The current slides are the numbered Markdown files under `website/content/vlsi-testing-technology/src/presentation/`.

## VLSI Presentation Rules

- Keep exactly 8 numbered Marp sources, one for each chapter.
- Each chapter must contain three continuous 45-minute theory sections. Most chapters currently use 32-33 slides; chapters 5 through 8 use 90 slides each so every session has an independent story, foundational concepts, diagrams, worked examples, limitations, and a transfer task.
- The chapter 5 design template and its GitHub inspiration boundaries are documented in `website/content/vlsi-testing-technology/PRESENTATION.md`.
- Do not reintroduce experiments, EDA operation walkthroughs, instrument measurements, or course projects into this pure-theory course.
- Keep the central question of each chapter visible and connect all three sections to it.
- Distinguish verified results, material claims, and unresolved evidence. Never infer measured performance, yield, reliability, or test coverage from a layout photograph alone.
- Cite the main textbook as `[1]`. Use the current bibliography in `src/references/README.md` for modern books, standards, open course archives, and tools.
- Treat 2006 textbook content as a historical baseline when discussing current standards, process nodes, or tools.
- `reference/presentation-v1/` is historical evidence only; never publish or copy it as the current deck.
- `reference/第1章.pptx` through `第12章.pptx` are source material, not current public slides.

## Updating A VuePress Course

For VLSI:

```powershell
Set-Location website/content/vlsi-testing-technology
pnpm run docs:build
node scripts/check_deck_layout.mjs
```

Then replace `website/public/courses/vlsi-testing-technology/` with the generated `website/content/vlsi-testing-technology/src/.vuepress/dist/` directory. Preserve the course base path:

```text
/courses/vlsi-testing-technology/
```

For the device-modeling course:

```powershell
Set-Location website/content/microelectronic-device-modeling
pnpm run docs:build
```

Replace `website/public/courses/microelectronic-device-modeling/` with the generated `src/.vuepress/dist/` from that course. Its published base path is:

```text
/courses/microelectronic-device-modeling/
```

For other course types, follow the build notes in the course source and then replace only the matching directory under `website/public/courses/`.

## Publishing And Verification

From the repository root:

```powershell
npm test
```

This builds `dist/` and verifies every generated HTML page's local resources and duplicate IDs. Before publishing:

1. Confirm every changed course has been rebuilt from `website/content/`.
2. Confirm no old `zhouxzh.github.io/<course>/` links remain in the corresponding `website/public/courses/` snapshot.
3. Confirm private reference files are absent from Git and `dist/`.
4. Run `npm test`.
5. Inspect `git diff --stat` and ensure no generated cache or dependency directory is staged.
6. Push to `main`; Cloudflare deploys the Worker from `dist/`.

## Content And Copyright Rules

- Do not commit textbooks, papers, paid standards, student personal data, or unpublished measurement records.
- Public pages may contain original explanations, short attributed quotations, bibliographic references, links, and instructor-owned diagrams cleared for publication.
- Keep the source, license, and attribution files with translated or third-party material.
- Do not link from public pages to the private VLSI reference directory.
- If a source cannot be verified, label it as pending or unresolved rather than filling the gap with invented data.
