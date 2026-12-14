# Course Sites

Static course pages published beneath `zhouxianzhong.cn/courses/`.
The public directory is available at `/courses/`.

| Published path | Editable source in this repository |
| --- | --- |
| `/courses/ascend310b/` | [Ascend310B](https://github.com/zhouxzh/Ascend310B) 的 VuePress 发布快照 |
| `/courses/python-basic/` | `course-materials/python-basic/` |
| `/courses/python-data-analysis/` | `course-materials/python-data-analysis/` |
| `/courses/deep-learning-fundamentals/` | `course-materials/deep-learning-fundamentals/` |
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

深度学习基础的课程首页、大纲和 Marp 课件源文件位于
`course-materials/deep-learning-fundamentals/`。在该目录运行以下命令生成网页课件，
再复制首页和大纲到对应快照，在仓库根目录运行 `npm test`。

```powershell
$snapshot = '../../courses/deep-learning-fundamentals'
npx --yes @marp-team/marp-cli@4.5.1 --input-dir presentation --html --output "$snapshot/presentation"
Copy-Item presentation/assets "$snapshot/presentation/" -Recurse -Force
Copy-Item index.html,syllabus.pptx,LICENSE-Ascend310B $snapshot
```

第 2 章改编自周贤中《昇腾 310B 实战》[附录 4 的 Marp 源稿](https://github.com/zhouxzh/Ascend310B/blob/a4b8fd869b61a7649bdfa024e38ed19e44978664/src/presentation/33-appendix4.md)，配图取自同一教材的 `src/appendix/img4/`。上游许可见 `LICENSE-Ascend310B`。

## 昇腾 310B 开发教程

当前快照基于 Ascend310B 的 `887649fb704d7fe28c3e8613bdbb5a6ac7ae1d19`。
更新时从上游已发布的提交创建独立构建目录，在其中设置
`VUEPRESS_BASE=/courses/ascend310b/`，将主题的 hostname 指向
`https://zhouxianzhong.cn`，并把教材与课件中指向 `310b.cn` 的站内链接
改到个人站的课程路径。同步 `scripts/sync_presentation_readme.mjs` 的链接前缀后，
运行 `pnpm run docs:slides:index:write` 和 `pnpm run docs:build`。
将生成站点和上游 `LICENSE` 复制到这里的 `ascend310b/`，
跳过独立域名的 `CNAME` 和站点根目录使用的 `robots.txt`，然后在个人站运行 `npm test`。
