# 裁判文书网文章获取器 (Wenshu Article Fetcher)

从裁判文书网 (wenshu.court.gov.cn) 获取法院判决书并转换为 Markdown 格式的工具。

## 功能特性

- ✅ 自动提取判决书标题、案由、案号、发布日期、法院信息
- ✅ 解析正文内容为结构化 Markdown
- ✅ 智能随机延迟（100-500ms），避免触发反爬机制
- ✅ 支持自定义 Cookies 和请求头
- ✅ 自动保存为 Markdown 格式，可选 JSON 原始数据

## 安装依赖

```bash
pip install requests beautifulsoup4
```

## 使用方法

### 基础用法

```bash
python fetcher.py --url "https://wenshu.court.gov.cn/website/wenshu/..."
```

### 指定输出目录

```bash
python fetcher.py --url "https://wenshu.court.gov.cn/..." --output ./articles
```

### 自定义文件名

```bash
python fetcher.py --url "https://wenshu.court.gov.cn/..." --filename "case_001.md"
```

### 使用自定义 Cookies

```bash
python fetcher.py --url "..." --cookies "SESSION=xxx; wzws_reurl=xxx"
```

### 同时输出 JSON

```bash
python fetcher.py --url "..." --json
```

## 输出格式

获取的文章会保存为 Markdown 格式，包含：

```markdown
# 标题

## 案件信息

| 项目 | 内容 |
|------|------|
| **案由** | XXX |
| **案号** | XXX |
| **发布日期** | XXX |
| **审理法院** | XXX |

> 📎 **原文链接**: [链接](URL)

---

## 判决书正文

正文内容...
```

## Python API

```python
from fetcher import WenshuArticleFetcher

# 创建获取器
fetcher = WenshuArticleFetcher()

# 获取文章
article = fetcher.fetch_article("https://wenshu.court.gov.cn/...")

# 转换为 Markdown
markdown = fetcher.to_markdown(article)

# 保存到文件
fetcher.save_to_file(article, output_dir='./articles')
```

## 注意事项

1. **访问频率**: 默认 100-500ms 随机延迟，避免被限制
2. **Cookies**: 部分文书需要有效的 SESSION cookie 才能访问
3. **稳定性**: 网站结构可能变化，如遇到问题请检查更新

## 集成工作流

此工具设计为与 wechat-article-formatter 和 wechat-draft-publisher 配合使用：

```bash
# 1. 获取判决书
python fetcher.py --url "..." --output ./articles

# 2. 转换为 HTML（使用法律主题）
python ../wechat-article-formatter/scripts/markdown_to_html.py \
  --input ./articles/XXX.md \
  --theme wenshu-legal \
  --output ./articles/XXX.html

# 3. 发布到微信公众号
python ../wechat-draft-publisher/publisher.py \
  --title "XXX判决书" \
  --content ./articles/XXX.html
```
