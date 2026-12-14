# Course Sites

Static course pages published beneath `zhouxianzhong.cn/courses/`.
The public directory is available at `/courses/`.

| Published path | Editable source in this repository |
| --- | --- |
| `/courses/ascend310b/` | [Ascend310B](https://github.com/zhouxzh/Ascend310B) 的 VuePress 发布快照 |
| `/courses/python-basic/` | `course-materials/python-basic/` |
| `/courses/python-data-analysis/` | `course-materials/python-data-analysis/` |
| `/courses/fpga-system-design/` | `course-materials/fpga-system-design/` |
| `/courses/embedded-system-design/` | `course-materials/embedded-system-design/` |
| `/courses/vlsi-testing-technology/` | `course-materials/vlsi-testing-technology/` |
| `/courses/microelectronic-device-modeling/` | `course-materials/microelectronic-device-modeling/` |
| `/courses/reinforcement-learning/` | `course-materials/reinforcement-learning/` |
| `/courses/python-scientific-computing/` | `course-materials/python-scientific-computing/` |

The `course-materials/` directories hold the migrated source files. The root
`build.mjs` copies the published pages from `courses/` to `dist/courses/`.

For VuePress courses, install dependencies in the source directory and run its
`docs:build` script. Copy the generated `.vuepress/dist/` directory into the
matching `courses/<slug>/` snapshot before running the root build. Python Basic
lesson pages are generated from the Markdown files with Pandoc. Keep book
licenses and attribution files with the translated material.

## 昇腾 310B 开发教程

向 Ascend310B 的 `main` 推送后，[同步工作流](https://github.com/zhouxzh/Ascend310B/actions/workflows/sync-personal-site.yml)
会按个人站的子目录构建教程，检查课件渲染，并对个人站运行 `npm test`。
检查通过后，工作流会把有变化的 `courses/ascend310b/` 快照提交到个人站的 `main`，
由 Cloudflare 发布。同步提交记录上游源码版本。
可在同一工作流页面通过 **Run workflow** 手动重试。
