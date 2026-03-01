# 裁判文书网判决书发布工具 (Wenshu WeChat Publisher)

一键完成从裁判文书网获取判决书 → 格式化为微信公众号样式 → 发布到草稿箱的完整 workflow。

## 功能特性

- ✅ 一键自动化：获取 → 格式化 → 发布
- ✅ 智能摘要生成（自动提取案由/案号/日期）
- ✅ 法律文书专用主题（wenshu-legal）
- ✅ 支持自定义作者和封面图
- ✅ 模拟运行模式（dry-run）测试流程

## 使用方法

### 基础用法

```bash
python publish_wenshu.py --url "https://wenshu.court.gov.cn/..."
```

### 指定作者

```bash
python publish_wenshu.py --url "..." --author "XX律师事务所"
```

### 使用自定义 Cookies

```bash
python publish_wenshu.py --url "..." --cookies "SESSION=xxx; wzws_reurl=xxx"
```

### 添加封面图

```bash
python publish_wenshu.py --url "..." --cover cover.png
```

### 模拟运行（测试流程）

```bash
python publish_wenshu.py --url "..." --dry-run
```

## 完整 Workflow

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  1. 获取判决书   │ ──▶ │  2. 格式化HTML   │ ──▶ │  3. 发布到微信   │
│                 │     │                 │     │                 │
│ wenshu-article- │     │ wechat-article- │     │ wechat-draft-   │
│ fetcher/fetcher │     │ formatter/      │     │ publisher/      │
│    .py          │     │ markdown_to_    │     │ publisher.py    │
│                 │     │    html.py      │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## 输出文件

运行后会在 `../wenshu-article-fetcher/output/` 目录生成：

- `{案号}.md` - Markdown 格式的判决书
- `{案号}.json` - JSON 格式的原始数据
- `{案号}_formatted.html` - 格式化后的微信公众号 HTML

## 前置要求

1. **安装依赖**:
   ```bash
   pip install requests beautifulsoup4 markdown cssutils
   ```

2. **配置微信公众号**:
   - 创建配置文件 `~/.wechat-publisher/config.json`:
     ```json
     {
       "appid": "wx1234567890abcdef",
       "appsecret": "your_appsecret_here"
     }
     ```

3. **IP 白名单**:
   - 登录微信公众号后台
   - 设置与开发 → 基本配置 → IP 白名单
   - 添加当前服务器 IP

## 与 Claude Code 集成

此模块包含 `SKILL.md`，可作为 Claude Code 的 Skill 使用：

```
用户：帮我获取这个判决书并发布到公众号
      https://wenshu.court.gov.cn/...

Claude：好的，我来帮您完成...
       [自动执行完整 workflow]
```

## 错误处理

| 错误 | 解决方案 |
|-----|---------|
| 获取失败 | 检查 URL 是否正确，Cookie 是否过期 |
| 格式化失败 | 检查 markdown_to_html.py 是否存在 |
| 发布失败 | 检查微信配置和 IP 白名单 |

## 相关模块

- [wenshu-article-fetcher](../wenshu-article-fetcher/) - 判决书获取
- [wechat-article-formatter](../wechat-article-formatter/) - 文章格式化
- [wechat-draft-publisher](../wechat-draft-publisher/) - 草稿发布
