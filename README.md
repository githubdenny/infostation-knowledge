# InfoStation 今日一条

这里发布的是公开知识卡。出处链接可以在 [内容索引](https://githubdenny.github.io/infostation-knowledge/) 查看。

## 更新条目

在 `catalog.tsv` 末尾追加经核对的新条目。每行分别填主题、标题、摘要、补充说明、来源机构和原文 HTTPS 地址。用独立主题区分不同知识点。已发布的行保持原顺序和原编号。

本地可运行 `python3 tools/build.py` 预览。审核后的目录表合并到主分支后，GitHub Actions 检查已发布条目和编号，生成并部署 GitHub Pages 内容包。设备沿用原有 Wi-Fi，在已有联网时段下载内容包。

每周的 GitHub Actions 会从公开资料收集候选题及链接，结果留在对应运行的候选清单下载项。候选需要查阅原文、核对事实和主题后才加入目录表。只提交核对过的中文摘要。医疗内容限基础知识，不把选题清单当作个人诊疗建议。
