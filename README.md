# Ruidong Li 个人主页维护指南

[官网](https://li-ruidong.com/) · [源码](https://github.com/li-ruidong/li-ruidong.github.io) · [编辑数据](_content/) · [GitHub Actions](https://github.com/li-ruidong/li-ruidong.github.io/actions)

**平时只改 `_content/` 里的资料和 `assets/` 里的附件。** 运行生成命令后，将数据、附件和生成的 HTML 一起提交到 `main`。网站仍是静态页面，原网址和论文链接保持不变。

> 仅在 GitHub 在线编辑 JSON 不会自动改动官网。`build.py` 负责生成页面，原有的 Scholar 工作流负责更新引用，两者独立运行。仓库是公开的，不要放入密钥、未公开的个人资料或未获公开授权的文件。

## 1. 每次更新的操作

1. 从最新的 `main` 开始。已有 Git 工作副本时，先用 `git status` 检查本地修改，再用 `git pull --ff-only` 同步。用 ZIP 时，先解压整个文件夹。
2. 用支持 UTF-8 的编辑器改对应 JSON。复制一条类似记录最省事。键名和文字用英文双引号，记录之间用英文逗号，最后一条后面不加逗号。年月写成 `"2027-03"`，不写 `"2027.3"`。
3. 在包含 `build.py` 的目录打开终端，按下表操作。需要 Python 3.10 或以上，无需安装第三方库。Windows 也可以双击 `update.cmd` 生成网页。

| 操作 | Windows PowerShell | macOS / Linux |
|---|---|---|
| 先预览，不写入 HTML | `.\update.cmd --preview` | `python3 build.py --preview` |
| 生成或更新页面 | `.\update.cmd` | `python3 build.py` |
| 核对数据和 HTML 是否一致 | `.\update.cmd --check` | `python3 build.py --check` |

预览启动后打开 [本地首页](http://127.0.0.1:8000/)。按 `Ctrl+C` 退出。修改 JSON 后重新启动预览。端口占用时加 `--port 8080`。直接双击 `index.html` 会使以 `/` 开头的样式和链接失效。预览不需要密钥，字体和引用统计可能需要网络。

4. 核对生成结果。`0 changed` 表示再次生成不会产生差异。只替换同名 PDF 时，HTML 可能没有变化，仍需提交 PDF。
5. 用 Git 或 GitHub Desktop 提交并推送。只勾选本次相关文件，包括 `_content/`、对应的 `index.html` 和新增或替换的附件。推送前检查有没有误加临时文件。发布后打开实际网址，检查电脑和手机显示、链接及附件。缓存未刷新时可用 `Ctrl+F5`。

例如，新增一篇论文并同步一条新闻时，可以执行以下命令。将文件名改为自己的真实文件名，未改动的文件可以省略。

```powershell
.\update.cmd
.\update.cmd --check
git status --short
git diff --stat
git add -- _content/publications.json _content/news.json publications/index.html news/index.html assets/pdf/2027_cg1.pdf
git diff --cached --stat
git commit -m "Add a publication and its news entry"
git push origin main
```

使用 ZIP 且没有 Git 仓库时，可以在 GitHub 的 **Add file → Upload files** 中按相同目录结构上传当前修改，核对文件路径后提交。避免把解压后的外层文件夹也传到仓库。

## 2. 改哪里

| 想改的内容 | 数据文件 | 会更新的页面 |
|---|---|---|
| 姓名、职位、专业、单位、导师、邮箱、头像、社交链接、简历路径 | [profile.json](_content/profile.json) | 七页公共区域、About 和 CV 现职 |
| 首页个人简介、搜索摘要 | [about.json](_content/about.json) | About |
| 研究方向标题、顺序、简介、配图 | [research.json](_content/research.json) | Research，标题、顺序和链接同步到 About |
| 论文、作者、通讯作者、期刊、年份、摘要、DOI、PDF、BibTeX | [publications.json](_content/publications.json) | Publications，已关联新闻的期刊名一并更新 |
| 重要动态、一作论文消息 | [news.json](_content/news.json) | News |
| 工作、教育、荣誉、经费 | [cv.json](_content/cv.json) | 网页 CV，博士记录也供 About 使用 |
| 报告、海报、审稿期刊 | [activities.json](_content/activities.json) | Activities |
| 课程、指导项目、学生 | [teaching.json](_content/teaching.json) | Teaching |

`index.html` 和六个子目录下的 `index.html` 都是生成文件。手改的内容下次生成时可能被覆盖。原有的 `id` 是公开链接的一部分，改标题时保留原 `id`。

## 3. 新增一篇期刊论文

在 `publications.json` 数组里加一条记录。以下为格式示例，全部示范值都应换成论文原文信息。论文页按年份、J 编号从新到旧排列，已有编号保持不变。

```json
{
  "id": "example-particle-tracking",
  "number": 20,
  "year": 2027,
  "title": "Example article title",
  "authors": ["@self", "Example Author*", "Second Author"],
  "journal": "Example Journal",
  "volume": "12",
  "issue": "3",
  "pages": "100123",
  "doi": "10.0000/example.2027.100123",
  "pdf": "/assets/pdf/2027_cg1.pdf",
  "bibkey": "Li2027Tracking",
  "abstract": "Replace with the original English abstract."
}
```

- `id` 只用英文字母、数字、短横线或下划线，须唯一。上例的永久链接为 `/publications/#example-particle-tracking`。`number` 写整数 20，页面显示 J20。`year` 写正式卷期年份。例如 J19 是 2027，已有 PDF 文件名仍保留 2026。
- 严格保留作者顺序。本人写 `@self`，自动显示姓名并加粗、下划线。通讯作者姓名末尾加 `*`，本人兼通讯写 `@self*`，可有多位通讯作者。是否为一作由顺序决定。
- DOI 只写 `10....`，不带网址前缀。卷、期、页码或文章号用字符串，缺少的可选字段直接省略。页码范围可写 `"10–25"`。
- 将可公开的 PDF 放入 [assets/pdf/](assets/pdf/)，沿用 `年份_期刊缩写序号.pdf`，如 `2027_cg1.pdf`、`2027_cg2.pdf`。同名会覆盖旧论文。也可填正式 HTTPS 全文链接，暂无 PDF 时删掉 `pdf` 和 `pdf_title` 字段。
- `abstract` 填英文原文，点 Abstract 原地展开。可用成对的 `<sub>`、`<sup>`、`<i>` 表示科学符号。不要把整段网页源码粘进去。
- `bibkey` 是唯一引用键。BibTeX 由同一份数据生成。复姓或索引拼法特殊时加 `"bib_names": {"@self": "Li, Rui-Dong"}`，只影响 BibTeX。可选 `highlight` 为额外说明。
- 论文、筛选数量、年份选项和 BibTeX 一起生成。论文新闻单独选发，避免所有合著自动进入 News。

## 4. 新闻和会议名

在 `news.json` 数组新增记录。系统按年月倒排，同月维持文件顺序，自动计算三类数量和时间线。`note` 可作为日期提示，不需要时省略。

**重要消息**使用 `text`。`**文字**` 显示为重点色，`*文字*` 显示为斜体。

```json
{
  "id": "news-example-award",
  "date": "2027-03",
  "text": "I received the **Example Award** at the *{events.dem10}*."
}
```

**一作期刊论文**使用 `paper` 对应论文的 `id`。`topic` 写在 “My paper on” 之后的简短描述。期刊名、论文链接会自动填入。日期是新闻发生时间，可与卷期年份不同。

```json
{
  "id": "news-example-tracking",
  "date": "2027-03",
  "paper": "example-particle-tracking",
  "topic": "particle tracking in granular materials"
}
```

会议论文不进入期刊列表。已有 IACMAG 消息使用 `doi`、`proceedings` 和 `topic` 保留独立链接。此形式不会自动判断作者顺序，请先核实一作。

同一会议在多页出现时，统一维护 `profile.json` 中的 `events`。例如 `dem10` 的全称和括号缩写改一次，News 的 `{events.dem10}`、CV 和 Activities 的 `"event": "dem10"` 同步更新。历史新闻中的 `{schools.polyu}` 指当时的单位，不跟随现职变化。

## 5. 更换工作单位或导师

- 改 `profile.json` 的 `role`、`field`、`institution`、`email`、`supervisor` 及 `supervisor_url`。导师姓名不加 `Prof.`，无导师时后两项填空字符串。`portrait` 和 `cv_pdf` 都是从网站根目录开始的路径。
- 网页 CV 中 `"use_profile": true` 表示现职。只是修正现职名称时改一次资料即可。**真正换工作时**，先把上一段工作经历固定为历史记录，避免旧职位跟着变。
  1. 在 `cv.json → work` 原记录中删去 `use_profile`，将旧职位、单位、导师分别写入 `title`、`institution`、`supervisor`，把 `end` 改为实际年月。可参照 Research Assistant 记录。
  2. 在 `work` 最前面新增一条 `{"start":"2027-09","end":"Present","location":"Example City","use_profile":true}`，再修改 `profile.json`。
  3. 查看首页首段、CV 两段任职、个人资料栏、联系方式和旧新闻。若教学单位也变动，请单独检查 Teaching，避免改写以前的授课经历。
- `about.json` 支持 `{position}`、`{institution}`、`{collaboration}` 和 `{doctorate}`。博士信息取自 `cv.json → education` 中 `"id": "phd"` 的记录。现任导师或机构改变后仍引用原博士信息。个人介绍可以自行重写，注意英文冠词和称谓。

## 6. CV、研究配图、学术活动和教学

**网页 CV 与下载版 PDF 独立维护。** 下载版直接替换 [Ruidong-Li-CV-English.pdf](assets/cv/Ruidong-Li-CV-English.pdf)，保留大小写。改文件名时同步改 `profile.json → cv_pdf`。生成器不会修改 PDF 内容。

- `cv.json` 的 `work`、`education`、`funding` 按数组顺序显示。`awards` 按日期倒排，最近四项直接显示，其余自动折叠。新增荣誉示例为 `{"date":"2027-03","title":"Example Award","issuer":"Example Society"}`。
- `research.json` 的 `topics` 按数组顺序自动编号。`title` 同步到首页，`description` 为研究介绍，`icon` 指向 `_sitegen/icons.json`。将来的配图或透明 GIF 可自行放入 `assets/img/research/`，然后在对应记录加 `"image": "/assets/img/research/example.gif", "alt": "Description of the experiment"`。无图时省略两项。
- `activities.json` 的 `talks`、`posters` 依次填写 `date`、`location`、`title`，以及 `venue` 或 `event`。可选 `links` 存放 PDF、ResearchGate 等链接。`reviews` 只写期刊名，自动按字母排序，重复名称会报错。
- `teaching.json` 的 `courses` 存放 `years`、`title`、`role`、`code`。指导项目写在 `supervision`，学生姓名写入 `students` 数组。

## 7. 引用、检查和故障排除

[Scholar 工作流](.github/workflows/scholar.yml) 每天香港时间 06:23 定时触发，也会在推送论文页变动后触发。它读取生成后的论文页，使用 GitHub Actions 中的 `SERPAPI_KEY`，把公开快照写到 `scholar-data` 分支。不要把密钥写入 JSON、脚本或提交记录。新增论文尚未被收录或匹配时，可能暂时没有逐篇数据。

| 现象 | 处理 |
|---|---|
| JSON 报行号或列号 | 检查该行和上一行的英文双引号、逗号、方括号。双引号字符可写成 `\"` |
| `Missing asset` / `Check asset letter case` | 检查文件是否放入指定目录、大小写和扩展名是否完全一致 |
| `duplicate` / `unknown publication` | 检查论文 ID、编号、DOI、引用键、新闻指向或重复审稿期刊 |
| `first-author` | 核实作者顺序。合著保留论文记录，移除与之关联的一作新闻 |
| `Outdated HTML` | 重新生成，核对变动，将所有受影响的 HTML 一起提交 |
| 官网还是旧版 | 先检查 `main` 提交和 Pages 部署是否成功，再刷新缓存。引用更新另看 Actions |
| 发布后发现错误 | 在 GitHub Desktop 撤销对应提交并推送，或对该次提交执行 `git revert <提交号>`，再推送 |

**给维护代码的人** 入口为 [build.py](build.py)，公共骨架在 [_sitegen/layout.html](_sitegen/layout.html)，页面生成逻辑在 [_sitegen/](_sitegen/)，样式和浏览器交互在 [assets/](assets/)。模板或生成器变更后运行 `python -B -m unittest _sitegen.test_site`，再生成并检查。自动测试只在内存中使用示范数据。保留 [CNAME](CNAME)、原有论文锚点、[引用脚本](.github/scripts/scholar.py) 及 [工作流](.github/workflows/scholar.yml)。
