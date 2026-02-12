# NVIDIA Models Build

🚀 从 NVIDIA Build 网站抓取 AI 模型数据并生成静态展示页面的工具集

## 功能特性

- 🌐 从 https://build.nvidia.com/models 抓取最新模型数据
- 📊 提取 210+ 个模型的完整信息
- 🎨 生成美观的静态 HTML 表格页面
- 🔄 支持按更新时间、热度排序
- 📋 表格式展示，可展开查看详细信息

## 在线预览

👉 [查看模型列表](https://clipdalle.github.io/nvidia-models-build/)

## 快速开始

### 1. 安装依赖

```bash
pip install jinja2
```

### 2. 抓取数据

```bash
# 抓取网页
python fetch_nvidia_models_page.py

# 提取数据
python extract_from_complete_list.py

# 生成 HTML
python generate_html.py
```

### 3. 查看结果

打开 `result/index.html` 即可查看。

## 目录结构

```
nvidia-models-build/
├── fetch_nvidia_models_page.py      # 抓取网页脚本
├── extract_from_complete_list.py    # 提取数据脚本
├── generate_html.py                 # 生成 HTML 脚本
└── result/
    ├── models_complete.json         # 模型数据
    └── index.html                   # 展示页面
```

## 数据格式

每个模型包含以下信息：

- 模型 ID 和名称
- 发布商
- 描述
- 标签（分类）
- 创建/更新时间
- 热度值
- NVIDIA Build 链接
- API 端点信息

## 技术细节

### 数据提取

NVIDIA Build 使用 Next.js SSR，数据以 escaped JSON 格式嵌入在 HTML 中。提取步骤：

1. 搜索 `"resources":[` 标记
2. 使用括号计数算法找到匹配的 `]`
3. Unescape JSON 并解析

### HTML 生成

使用 Jinja2 模板生成纯静态 HTML，无需 JavaScript 框架，支持离线使用。

## 许可证

MIT License

## 相关链接

- [NVIDIA Build](https://build.nvidia.com/models)
- [NVIDIA API Catalog](https://build.nvidia.com/explore/discover)
