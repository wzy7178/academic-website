# Zhi-Yuan Wei · academic website

## 本地预览

在项目目录运行 `python3 build.py`，打开 `dist/index.html`。也可以运行 `python3 -m http.server 8000 --bind 127.0.0.1 --directory dist`，访问 http://127.0.0.1:8000/ 。修改内容后重新构建，再刷新浏览器。构建仅使用 Python 3 标准库；网页可在禁用 JavaScript 时浏览。

## 内容维护

- `content/papers.json` 保存题名、作者和贡献标记、发表状态、年份、原文链接。每篇论文有稳定 ID。同年论文按从新到旧维护，Publications 先列 arXiv 预印本，再按年份倒序列出已发表论文。新论文插到同年份最前面，正式发表时更新原记录。精选文章的 note 和 figure 分别是结果说明与配图，标题直接引用完整书名。
- `content/workflow.json` 控制流程图、精选论文和 Research 小主题。每个小主题的 papers 数组按显示顺序列出论文 ID。
- `content/research.json` 按论文 ID 保存结果、图和图注，Research 和 Publications 共用。段落和图注允许可信的科学上下标 HTML。
- `content/news.json` 按事件日期倒序维护。可以链接 paper ID 或外部报道。首页展示带有 home: true 标记的精选事件，其余事件可在首页原位展开。本人为通讯或共同通讯作者的预印本各写一条，简述结果并关联 paper ID。报告按实际形式记录，另可收录奖项与报道。
- 替换 `public/cv.pdf` 即可更新 CV。研究配图放在 `public/figures/`。站点文字模板在 `build.py`，样式在 `public/style.css`。
- 修改或删除静态素材时，可以在全新的输出目录中构建以复核最终产物。GitHub 的每次部署都从干净的检出构建。

## 首次发布与域名迁移

1. 本地审阅后，把源码提交到 GitHub 仓库的 main 分支。在 Settings → Pages → Build and deployment 选择 GitHub Actions，运行 Publish site。先用部署给出的 github.io 地址验收。资源链接支持仓库子路径。
2. 保存原 Google Sites 的域名记录，保留原站。先在 GitHub 验证域名所有权。在 Pages 设置中添加选定的主域名（建议延续 www.zhiyuan-wei.com），然后在域名服务商设置 www 的 CNAME，目标为 GitHub 账户的 USERNAME.github.io，根域按 GitHub 文档配置 A 或 ALIAS。只修改网站相关记录。
3. 证书就绪后开启 Enforce HTTPS，测试根域、www、/home、/research 及 CV。旧 /home 通过静态 HTML 跳到首页。需要回切时恢复保存的 Google Sites 记录。
4. 此后在本地编辑、构建预览，再提交并 push 到 main。工作流只发布 dist。需要回退内容时，revert 对应提交后 push。

[GitHub Pages 自定义域名文档](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)

### 从本地接入仓库

首次发布时，在自己的 GitHub 账号下创建空仓库（例如 personal-website），在本机配置该账号的 Git 推送权限。在当前项目目录执行下列命令，将 OWNER 和 REPO 换成实际值：

```sh
git init -b main
git add .gitignore .github README.md build.py content public
git commit -m "Add academic website"
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin main
```

首次推送后按上述步骤开启 Pages 并手动运行一次 Publish site。日常更新时，用 `python3 build.py` 预览，检查 `git diff`，提交这次改动并推送到 main。在 Actions 中核对部署的提交和结果，再打开正式网址验证改动。给 AI 的发布指令可以写成“把这次本地改动发布到个人主页，等部署完成后核对正式页面”。
