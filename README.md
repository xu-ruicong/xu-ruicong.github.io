# Ruicong Xu 个人学术网站

纯 HTML/CSS 单页网站（英 / 日 / 中三语），托管在 GitHub Pages。内容来自 Google Sites 主页和 2026 年 12 月的中文简历。

## 文件

- `index.html`：整个网站
- `photo.webp`：头像
- `img/`：代表论文配图（f-*.webp）和各单位 logo（l-*.webp）
- `scholar.json`：Google Scholar 引用数据（总引用、h-index、i10-index、每年引用）
- `scripts/update_scholar.py` 和 `.github/workflows/scholar.yml`：每天自动更新 scholar.json

## 上线步骤

1. 登录 GitHub，新建仓库，仓库名必须是 `你的用户名.github.io`，设为 Public。
2. 把压缩包里的全部文件（包括 `.github` 文件夹）上传到仓库根目录。网页上传时可以把整个文件夹拖进 **Add file → Upload files**。
3. **Settings → Pages**：Source 选 **Deploy from a branch**，Branch 选 `main` 和 `/ (root)`，保存。
4. **Settings → Actions → General**：最下面 Workflow permissions 选 **Read and write permissions**，保存（自动更新 Scholar 数据需要写权限）。
5. 打开 **Actions** 页，选 “Update Google Scholar stats”，点 **Run workflow** 先手动跑一次。
6. 1–2 分钟后访问 `https://你的用户名.github.io`。

## Google Scholar 自动同步

- 工作流每天东京时间 06:17 读取你的 Scholar 主页，有变化就更新 `scholar.json`，网站随之更新图表和三个指标。
- Google Scholar 偶尔会拒绝来自云服务器的访问。那一天脚本不会改动数据，网站继续显示上一次的数字，页面上会写明更新日期。
- 想立刻更新时，在 Actions 页手动 Run workflow。

## 常见修改

- **三语文字**：每段文字都有 `lang="en"`、`lang="ja"`、`lang="zh-CN"` 三个版本，改一处时三处一起改。
- **加论文**：在 Publications 部分找到对应年份的 `<ol>`，复制一行 `<li class="pi" …>…</li>` 再改内容。`data-lead="1"` 表示第一或通讯作者。顶部柱状图的数据在页面末尾 `id="pubYears"` 那一行，按年份改数字。
- **特刊截止日**：搜索 `data-due=`，倒计时会按访问当天自动计算。
- **更新日期**：页面底部 “Last updated” 三处。

在 GitHub 网页上点文件右上角的铅笔图标即可直接编辑，保存（Commit）后网站会在一两分钟内自动更新。
