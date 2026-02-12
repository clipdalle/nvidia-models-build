"""
抓取 NVIDIA Build 模型列表页面
"""
import requests
from pathlib import Path

url = "https://build.nvidia.com/models"

print(f"正在抓取: {url}")
print("请稍候...")

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

response = requests.get(url, headers=headers, timeout=30)

print(f"状态码: {response.status_code}")
print(f"响应大小: {len(response.text)} 字符")

if response.status_code == 200:
    # 保存到文件
    output_path = Path('nvidia_models/_models_list_page_dump.txt')
    output_path.write_text(response.text, encoding='utf-8')
    print(f"\n✅ 已保存到: {output_path}")
    print(f"文件大小: {output_path.stat().st_size} 字节")
    
    # 显示前500字符
    print(f"\n前500字符预览:")
    print(response.text[:500])
else:
    print(f"\n❌ 请求失败: {response.status_code}")
    print(response.text[:500])
