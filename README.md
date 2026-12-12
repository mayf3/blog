# 博客与演示页

[博客](https://mayf3.github.io/)由 Hugo 构建。文章在 [content/post](content/post/)。以下演示只在本仓库 `master` 的 `static/` 下编辑。反馈和修订请提到[本仓库](https://github.com/mayf3/blog/issues)。

| 访问入口 | 维护目录 | 首次移入的版本 |
| --- | --- | --- |
| [标书检查](https://mayf3.github.io/bid-check-demo/) | [bid-check-demo](static/bid-check-demo/) | [原页面](https://github.com/mayf3/bid-check-demo/tree/c5fe12a06f6317c2d18d0a04918085da34d6c531) |
| [CS329A 课程](https://mayf3.github.io/cs329a-course-demo/) | [cs329a-course-demo](static/cs329a-course-demo/) | [原页面、封面和视频](https://github.com/mayf3/cs329a-course-demo/tree/979525b286b0508dd9cd3582535a8269c235bf39) |

## 本地验证

用 Python 3.10+ 在仓库根目录运行。无需联网。两页应分别显示“通过”。

```sh
python3 -IB tools/check_demos.py
python3 -IB tools/test_demos.py
```

部署前用全新检出、已初始化的两个[子模块](.gitmodules)和 Hugo Extended 0.111.3 复现[发布构建](.github/workflows/hugo.yml)。
[Netlify 预览](netlify.toml)使用相同的 Hugo 版本与检查命令，仅发布 `public/`。升级时请同步更新两处配置。

```sh
hugo --minify
python3 -IB tools/check_demos.py --output public
```

检查只覆盖这两个目录。页面须使用有效格式的 HTTPS 外链，课程播放器须引用同目录的封面和视频。更换媒体后，先复核发布范围、内容和播放，再更新[校验器](tools/check_demos.py)中的 SHA-256。缺件、额外文件或字节不符时停止发布，用干净检出重建，避免旧产物掩盖缺件。外站可用性和实际播放另验。

## 同步与撤回

博客工作流将构建结果写入 [mayf3.github.io 的 main 分支](https://github.com/mayf3/mayf3.github.io/tree/main)。两个原项目保留独立 Pages，兼容副本需分别同步。仅凭同一个网址能打开，无法判断是哪次部署在提供页面。

1. 从已合并并验证的博客提交检出对应目录，将其中的文件复制到原项目根目录。标书只复制 `index.html`，课程另含 `poster.png` 和 `cs329a-course-demo-v1.mp4`。保留原项目的 `.nojekyll` 和说明。
2. 在该博客提交下运行下列命令。把路径替换为对应的项目检出目录。只核对上述文件，命令不会写入或发布。

   ```sh
   python3 -IB tools/check_demos.py --mirror bid-check-demo ../bid-check-demo
   python3 -IB tools/check_demos.py --mirror cs329a-course-demo ../cs329a-course-demo
   ```

3. 在兼容仓的变更中记录博客完整提交号。分别核对 Pages 构建记录、原网址、封面和播放。同步失败时保留上次可用版本。撤回时在受影响的仓库回退对应变更，用干净检出重建，并按同一套检查复核恢复后的版本。
