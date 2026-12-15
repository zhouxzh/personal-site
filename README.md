# zhouxianzhong.cn

用于 `zhouxianzhong.cn` 的个人网站和课程入口，使用 Cloudflare Workers Static Assets 发布。

## 按任务找文件

| 要做的事 | 位置 |
|---|---|
| 修改网站主页 | [website](website/) 中的 index.html、styles.css、script.js 和 assets/ |
| 编写课件和网站正文 | [website/content](website/content/) 为在用课程原稿，请保留 |
| 更新课程发布页 | [website/public/courses](website/public/courses/README.md) 保存发布快照 |
| 查阅仿真工程 | [器件建模与仿真](microelectronic-device-modeling/sic-jbs-1200v/) 中的输入、脚本、图片及结果 |
| 查阅参考代码 | [嵌入式](embedded-system-design/) · [FPGA](fpga-system-design/) · [Python 编程](python-basic/) · [数据分析](python-data-analysis/) · [科学计算](python-scientific-computing/) · [强化学习](reinforcement-learning/) · [深度学习](deep-learning-fundamentals/) · [VLSI](vlsi-testing-technology/) |

网站的可编辑文件和发布快照都需要保留。根目录各课程的实验、数据和代码按课程独立管理。新项目直接放入对应课程的目录。只有 `dist/` 是站点构建时自动重建的部署目录。私有备课资料禁止上传。

## 本地预览

在仓库根目录执行以下命令，建议使用 Node.js 22 或更高版本。

```bash
npm test
python -m http.server 8000 --directory dist
```

访问 [本地首页](http://localhost:8000/) 或 [课程目录](http://localhost:8000/courses/)。构建只读取网站入口、公共资源和列出的课程快照。线上路径仍为 `/courses/<课程名>/`。

## 部署到 Cloudflare Workers

该站点已配置为 Cloudflare Workers Static Assets。`wrangler.jsonc` 将 Worker 静态资源目录固定为 `./dist`。

1. 将该仓库连接到 Cloudflare Worker `personal-site` 的 Git 集成。
2. 使用构建命令 `npm run build`。
3. 由 Cloudflare 的部署流程运行 `npx wrangler deploy`。

每次推送 main，Cloudflare 从仓库根目录构建并发布 dist/。

## 域名

`zhouxianzhong.cn` 和 `www.zhouxianzhong.cn` 均已绑定到 Worker。Cloudflare 的 **Always Use HTTPS** 规则应保持开启，确保 HTTP 请求自动跳转 HTTPS。

`_headers` 文件会在发布时设置基础安全响应头。首屏图形是本仓库生成和发布的本地资源，不依赖第三方图片服务。
