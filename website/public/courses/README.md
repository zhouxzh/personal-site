# Course Sites

Static course pages published beneath `zhouxianzhong.cn/courses/`.
The public directory is available at `/courses/`.

| Published path | Source or reference code |
| --- | --- |
| `/courses/ascend310b/` | [Ascend310B](https://github.com/zhouxzh/Ascend310B) 的 VuePress 发布快照 |
| `/courses/python-basic/` | `python-basic/` (examples only) |
| `/courses/python-data-analysis/` | `python-data-analysis/` (examples only) |
| `/courses/deep-learning-fundamentals/` | `website/content/deep-learning-fundamentals/` |
| `/courses/fpga-system-design/` | `fpga-system-design/` (examples only) |
| `/courses/embedded-system-design/` | `website/content/embedded-system-design/` |
| `/courses/vlsi-testing-technology/` | `website/content/vlsi-testing-technology/` |
| `/courses/microelectronic-device-modeling/` | `website/content/microelectronic-device-modeling/` |
| `/courses/reinforcement-learning/` | `reinforcement-learning/` (examples only) |
| `/courses/python-scientific-computing/` | `python-scientific-computing/` (examples only) |

网站正文和在用课件位于仓库的 `website/content/`。根目录的同名课程文件夹保存代码。五门标为 examples only 的课程保留历史网页，完整旧版源码可以从提交 `6861600` 恢复。构建脚本在发布时迁移旧网页中的代码链接。

VuePress 课程在源码目录运行 `pnpm install --frozen-lockfile` 和 `pnpm run docs:build`，再用 `src/.vuepress/dist/` 替换此处同名快照。网站在根目录运行 `npm test`。保留全部许可证及来源说明。

深度学习基础的课程首页、大纲和 Marp 课件源文件位于
`website/content/deep-learning-fundamentals/`。在该目录运行以下命令生成网页课件，
再复制首页和大纲到对应快照，在仓库根目录运行 `npm test`。

```powershell
$snapshot = '../../public/courses/deep-learning-fundamentals'
npx --yes @marp-team/marp-cli@4.5.1 --input-dir presentation --html --output "$snapshot/presentation"
Copy-Item presentation/assets "$snapshot/presentation/" -Recurse -Force
Copy-Item index.html,syllabus.pptx,LICENSE-Ascend310B $snapshot
```

第 2 章改编自周贤中《昇腾 310B 实战》[附录 4 的 Marp 源稿](https://github.com/zhouxzh/Ascend310B/blob/a4b8fd869b61a7649bdfa024e38ed19e44978664/src/presentation/33-appendix4.md)，配图取自同一教材的 `src/appendix/img4/`。上游许可见 `LICENSE-Ascend310B`。

## 昇腾 310B 开发教程

当前快照基于 Ascend310B 的 `b6d6bb8da28e280917afccea116650dc19574546`。
更新时从上游已发布的提交创建独立构建目录，在其中设置
`VUEPRESS_BASE=/courses/ascend310b/`，将主题的 hostname 指向
`https://zhouxianzhong.cn`，并把教材与课件中指向 `310b.cn` 的站内链接
或 `zhouxzh.github.io/Ascend310B` 的站内链接改到个人站的课程路径。同步
`scripts/sync_presentation_readme.mjs` 的链接前缀后，
运行 `pnpm run docs:slides:index:write` 和 `pnpm run docs:build`。
将生成站点和上游 `LICENSE` 复制到这里的 `ascend310b/`，
跳过独立域名的 `CNAME` 和站点根目录使用的 `robots.txt`，然后在个人站运行 `npm test`。
复制前还要确认子路径部署没有断链：案例 7 课件的原图链接应带
`/courses/ascend310b/` 前缀，`src/presentation/README.md` 中的
`catalog.mjs` 链接应指向 GitHub 仓库而不是站点内文件。
