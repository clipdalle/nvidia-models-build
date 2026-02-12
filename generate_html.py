#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用 Jinja2 生成静态 HTML 页面
"""

import json
from pathlib import Path
from datetime import datetime

try:
    from jinja2 import Template
except ImportError:
    print("❌ 需要安装 jinja2: pip install jinja2")
    exit(1)

def load_models():
    """加载模型数据并按时间排序"""
    # 获取脚本所在目录
    script_dir = Path(__file__).parent
    json_path = script_dir / 'result' / 'models_complete.json'
    with open(json_path, 'r', encoding='utf-8') as f:
        models = json.load(f)
    
    # 按修改时间降序排序（最新的在前）
    models.sort(key=lambda x: x.get('dateModified', ''), reverse=True)
    return models

def format_date(date_str):
    """格式化日期"""
    if not date_str:
        return '未知'
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d')
    except:
        return date_str

def main():
    models = load_models()
    
    # 统计信息
    publishers = set(m['publisher'] for m in models)
    all_tags = set()
    for m in models:
        if m.get('labels', {}).get('general'):
            all_tags.update(m['labels']['general'])
    
    template_str = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NVIDIA Build Models - {{ models|length }} 个模型</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        
        header {
            background: linear-gradient(135deg, #76b900 0%, #5a8f00 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .stats {
            display: flex;
            justify-content: center;
            gap: 40px;
            margin-top: 20px;
            flex-wrap: wrap;
        }
        
        .stat-item {
            text-align: center;
        }
        
        .stat-number {
            font-size: 2em;
            font-weight: bold;
        }
        
        .stat-label {
            font-size: 0.9em;
            opacity: 0.9;
            margin-top: 5px;
        }
        
        .table-container {
            padding: 30px;
            overflow-x: auto;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
        }
        
        thead {
            background: #f8f9fa;
            position: sticky;
            top: 0;
            z-index: 10;
        }
        
        th {
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #333;
            border-bottom: 2px solid #76b900;
            white-space: nowrap;
        }
        
        td {
            padding: 12px 15px;
            border-bottom: 1px solid #e0e0e0;
            vertical-align: top;
        }
        
        tr:hover {
            background: #f8f9fa;
        }
        
        .model-id {
            font-weight: 600;
            color: #333;
            font-size: 0.95em;
        }
        
        .tags {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
            max-width: 400px;
        }
        
        .tag {
            background: #e8f5e9;
            color: #2e7d32;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: 500;
            white-space: nowrap;
        }
        
        .link-btn {
            display: inline-block;
            background: #76b900;
            color: white;
            padding: 6px 15px;
            border-radius: 5px;
            text-decoration: none;
            font-size: 0.9em;
            font-weight: 600;
            transition: all 0.3s;
        }
        
        .link-btn:hover {
            background: #5a8f00;
            transform: translateY(-1px);
        }
        
        .hidden-info {
            font-size: 0.85em;
            color: #666;
            line-height: 1.5;
        }
        
        .hidden-info strong {
            color: #333;
            display: inline-block;
            min-width: 80px;
        }
        
        .hidden-info div {
            margin-bottom: 5px;
        }
        
        .date-cell, .popularity-cell {
            white-space: nowrap;
            font-size: 0.9em;
            color: #666;
        }
        
        .popularity-cell {
            font-weight: 600;
            color: #76b900;
        }
        
        footer {
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            border-top: 1px solid #e0e0e0;
        }
        
        footer a {
            color: #76b900;
            text-decoration: none;
        }
        
        footer a:hover {
            text-decoration: underline;
        }
        
        .sort-note {
            padding: 15px 30px;
            background: #fff3cd;
            color: #856404;
            font-size: 0.9em;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚀 NVIDIA Build Models</h1>
            <p>探索 NVIDIA 提供的 AI 模型生态系统</p>
            <div class="stats">
                <div class="stat-item">
                    <div class="stat-number">{{ models|length }}</div>
                    <div class="stat-label">总模型数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{{ publishers|length }}</div>
                    <div class="stat-label">发布商</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{{ all_tags|length }}</div>
                    <div class="stat-label">标签类型</div>
                </div>
            </div>
        </header>
        
        <div class="sort-note">
            📌 默认按最新更新时间排序 | 点击表头可切换排序方式
        </div>
        
        <div class="table-container">
            <table id="modelsTable">
                <thead>
                    <tr>
                        <th style="width: 30%">模型 ID</th>
                        <th style="width: 35%">标签</th>
                        <th style="width: 12%">更新时间 ⬇️</th>
                        <th style="width: 10%">热度</th>
                        <th style="width: 13%">详情</th>
                    </tr>
                </thead>
                <tbody>
                    {% for model in models %}
                    <tr>
                        <td>
                            <div class="model-id">{{ model.id }}</div>
                            <details style="margin-top: 8px;">
                                <summary style="cursor: pointer; color: #76b900; font-size: 0.85em;">更多信息</summary>
                                <div class="hidden-info" style="margin-top: 10px; padding: 10px; background: #f8f9fa; border-radius: 5px;">
                                    <div><strong>发布商:</strong> {{ model.publisher }}</div>
                                    <div><strong>显示名:</strong> {{ model.displayName }}</div>
                                    {% if model.description %}
                                    <div><strong>描述:</strong> {{ model.description }}</div>
                                    {% endif %}
                                    <div><strong>资源类型:</strong> {{ model.resourceType }}</div>
                                    <div><strong>创建时间:</strong> {{ format_date(model.dateCreated) }}</div>
                                    {% if model.invoke %}
                                    <div><strong>API:</strong> {{ model.invoke.baseUrl }}</div>
                                    {% endif %}
                                </div>
                            </details>
                        </td>
                        <td>
                            {% if model.labels and model.labels.general %}
                            <div class="tags">
                                {% for tag in model.labels.general[:8] %}
                                <span class="tag">{{ tag }}</span>
                                {% endfor %}
                                {% if model.labels.general|length > 8 %}
                                <span class="tag" style="background: #e0e0e0; color: #666;">+{{ model.labels.general|length - 8 }}</span>
                                {% endif %}
                            </div>
                            {% else %}
                            <span style="color: #999;">-</span>
                            {% endif %}
                        </td>
                        <td class="date-cell">{{ format_date(model.dateModified) }}</td>
                        <td class="popularity-cell">
                            {% if model.weightPopular %}
                            {{ "%.1f"|format(model.weightPopular) }}
                            {% else %}
                            -
                            {% endif %}
                        </td>
                        <td>
                            <a class="link-btn" href="{{ model.buildUrl }}" target="_blank">查看 →</a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        
        <footer>
            <p>数据来源: <a href="https://build.nvidia.com/models" target="_blank">NVIDIA Build</a> | 
               共 {{ models|length }} 个模型 | 
               生成时间: {{ generation_time }}</p>
        </footer>
    </div>
    
    <script>
        // 简单的表格排序功能
        const table = document.getElementById('modelsTable');
        const headers = table.querySelectorAll('th');
        let currentSort = { column: 2, ascending: false }; // 默认按更新时间降序
        
        headers.forEach((header, index) => {
            if (index < 2 || index > 3) return; // 只允许时间和热度列排序
            
            header.style.cursor = 'pointer';
            header.addEventListener('click', () => {
                const tbody = table.querySelector('tbody');
                const rows = Array.from(tbody.querySelectorAll('tr'));
                
                const ascending = currentSort.column === index ? !currentSort.ascending : true;
                currentSort = { column: index, ascending };
                
                rows.sort((a, b) => {
                    const aVal = a.cells[index].textContent.trim();
                    const bVal = b.cells[index].textContent.trim();
                    
                    // 处理数字和日期
                    const aNum = parseFloat(aVal.replace(/[^0-9.-]/g, ''));
                    const bNum = parseFloat(bVal.replace(/[^0-9.-]/g, ''));
                    
                    if (!isNaN(aNum) && !isNaN(bNum)) {
                        return ascending ? aNum - bNum : bNum - aNum;
                    }
                    
                    // 字符串比较
                    return ascending ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal);
                });
                
                rows.forEach(row => tbody.appendChild(row));
                
                // 更新表头箭头
                headers.forEach((h, i) => {
                    if (i === index) {
                        h.textContent = h.textContent.split(' ')[0] + (ascending ? ' ⬆️' : ' ⬇️');
                    } else if (i >= 2 && i <= 3) {
                        h.textContent = h.textContent.split(' ')[0];
                    }
                });
            });
        });
    </script>
</body>
</html>
'''
    
    template = Template(template_str)
    html = template.render(
        models=models,
        publishers=publishers,
        all_tags=all_tags,
        format_date=format_date,
        generation_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )
    
    script_dir = Path(__file__).parent
    output_path = script_dir / 'result' / 'index.html'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f'✅ 成功生成 {output_path}')
    print(f'📊 包含 {len(models)} 个模型')
    print(f'👥 {len(publishers)} 个发布商')
    print(f'🏷️  {len(all_tags)} 种标签')

if __name__ == '__main__':
    main()
