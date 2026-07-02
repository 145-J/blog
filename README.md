# BearBlog 风格极简静态博客

一个 Python 驱动的极简静态博客生成器，灵感来自 [BearBlog](https://bearblog.dev)。

白底黑字，无 JavaScript，无数据库，纯 HTML。

## 快速开始

### 1. 安装依赖

```bash
pip install markdown pyyaml jinja2
```

### 2. 写文章

在 `posts/` 目录下新建 `.md` 文件：

```markdown
---
title: 文章标题
date: 2024-07-01
categories: [技术, 生活]
---

正文内容，支持标准 Markdown 语法。
```

### 3. 配置站点

编辑 `blog.json`：

```json
{
  "title": "我的博客",
  "url": "https://example.com",
  "intro": "<p>个人简介...</p>"
}
```

### 4. 生成静态站点

```bash
python generate.py
```

### 5. 本地预览

**方式一：HTTP 服务器（推荐）**

```bash
# 先在项目根目录运行
cd 博客项目
python -m http.server 8787 -d output
```

浏览器打开 `http://localhost:8787`。


### 6. 部署上线

将 `output/` 文件夹的内容上传到服务器即可。支持任意静态托管：

- 自建服务器（Nginx / Caddy / Apache）
- GitHub Pages
- Vercel / Netlify

## 目录结构

```
├── blog.json          # 站点配置
├── generate.py        # 生成脚本
├── posts/             # Markdown 源文件
│   ├── hello-world.md
│   └── ...
├── templates/         # Jinja2 页面模板
│   ├── base.html
│   ├── index.html
│   ├── post.html
│   └── category.html
├── output/            # 生成的静态网站（部署这个目录）
│   ├── index.html
│   ├── feed.xml
│   ├── css/style.css
│   ├── posts/
│   └── categories/
└── requirements.txt   # Python 依赖
```

## 功能

- Markdown 渲染（代码高亮 / 表格 / 引用）
- 分类管理与自动导航
- RSS 订阅
- 响应式设计
- 零 JavaScript 依赖
