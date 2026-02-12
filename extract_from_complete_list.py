"""
提取转义的 JSON 数据
数据格式: \"resources\":[{\"orgName\":...}]
"""
import json
import re
from pathlib import Path


def _safe_id(s: str) -> str:
    """将 ID 转换为安全的文件名"""
    s = s.strip()
    s = s.replace('/', '__')
    s = s.replace('\\', '__')
    s = s.replace(':', '_')
    s = s.replace('?', '_')
    s = s.replace('&', '_')
    s = s.replace('=', '_')
    s = s.replace('"', '')
    s = re.sub(r"\s+", "_", s)
    return s


def extract_escaped_resources(text: str):
    """提取转义的 resources 数组"""
    # 查找 \"resources\":[ 的位置
    start_pattern = r'\\"resources\\":\['
    match = re.search(start_pattern, text)
    
    if not match:
        print("未找到转义的 resources 数组")
        return []
    
    start = match.end() - 1  # 包含 [
    
    # 从这里开始，找到匹配的 ]
    # 注意：需要处理转义的括号
    bracket_count = 0
    in_string = False
    escape_next = False
    end = start
    
    for i in range(start, len(text)):
        char = text[i]
        
        # 处理转义
        if escape_next:
            escape_next = False
            continue
        
        if char == '\\':
            escape_next = True
            continue
        
        # 处理字符串
        if char == '"':
            in_string = not in_string
            continue
        
        if in_string:
            continue
        
        # 处理括号
        if char == '[':
            bracket_count += 1
        elif char == ']':
            bracket_count -= 1
            if bracket_count == 0:
                end = i + 1
                break
    
    # 提取数组（转义格式）
    escaped_array = text[start:end]
    
    # 反转义
    unescaped = escaped_array.replace('\\"', '"')
    
    # 解析 JSON
    try:
        resources = json.loads(unescaped)
        return resources
    except json.JSONDecodeError as e:
        print(f"JSON 解析失败: {e}")
        print(f"前500字符: {unescaped[:500]}")
        print(f"后500字符: {unescaped[-500:]}")
        return []


def parse_labels(labels_list):
    """解析 labels 为字典"""
    result = {}
    for label in labels_list or []:
        key = label.get('key')
        values = label.get('values', [])
        if key and values:
            result[key] = values
    return result


def parse_attributes(attrs_list):
    """解析 attributes 为字典"""
    result = {}
    for attr in attrs_list or []:
        key = attr.get('key')
        value = attr.get('value')
        if key is not None:
            result[key] = value
    return result


def build_model_record(raw_obj):
    """构建标准化的模型记录"""
    resource_id = raw_obj.get('resourceId', '')
    org_name = raw_obj.get('orgName', '')
    name = raw_obj.get('name', '')
    display_name = raw_obj.get('displayName', name)
    
    # 解析 labels 和 attributes
    labels = parse_labels(raw_obj.get('labels', []))
    attributes = parse_attributes(raw_obj.get('attributes', []))
    
    # 从 labels 中提取 publisher
    publisher_list = labels.get('publisher', [])
    publisher = publisher_list[0] if publisher_list else org_name
    
    # 从 labels 中提取 general tags
    general_tags = labels.get('general', [])
    
    # 构建模型 ID
    model_id = f"{publisher}/{display_name}" if publisher else display_name
    
    record = {
        'id': model_id,
        'publisher': publisher,
        'name': name,
        'displayName': display_name,
        'resourceId': resource_id,
        'orgName': org_name,
        'resourceType': raw_obj.get('resourceType'),
        'description': raw_obj.get('description'),
        'shortDescription': raw_obj.get('shortDescription'),
        'labels': labels,
        'generalTags': general_tags,
        'attributes': attributes,
        'logo': attributes.get('logo'),
        'guestAccess': raw_obj.get('guestAccess'),
        'isPublic': raw_obj.get('isPublic'),
        'dateCreated': raw_obj.get('dateCreated'),
        'dateModified': raw_obj.get('dateModified'),
        'updatedDate': raw_obj.get('updatedDate'),
        'msgTimestamp': raw_obj.get('msgTimestamp'),
        'weightPopular': raw_obj.get('weightPopular'),
        'buildUrl': f"https://build.nvidia.com/{publisher}/{name}" if publisher and name else None,
        'invoke': {
            'baseUrl': 'https://integrate.api.nvidia.com/v1',
            'chatCompletions': '/chat/completions'
        }
    }
    
    # 清理空值
    record = {k: v for k, v in record.items() if v not in (None, '', [], {})}
    
    return record


def main():
    dump_path = Path('nvidia_models/_models_list_page_dump.txt')
    out_dir = Path('nvidia_models')
    by_id_dir = out_dir / 'by_id_complete'
    by_id_dir.mkdir(parents=True, exist_ok=True)
    
    print("读取 dump 文件...")
    text = dump_path.read_text(encoding='utf-8', errors='ignore')
    
    print("提取转义的 resources 数组...")
    resources = extract_escaped_resources(text)
    
    if not resources:
        print("❌ 提取失败")
        return
    
    print(f"✅ 成功提取 {len(resources)} 个资源")
    
    # 过滤出 ENDPOINT 类型
    endpoints = [r for r in resources if r.get('resourceType') == 'ENDPOINT']
    print(f"其中 ENDPOINT 类型: {len(endpoints)} 个")
    
    # 构建模型记录
    print("\n构建模型记录...")
    models = []
    for raw in endpoints:
        record = build_model_record(raw)
        models.append(record)
        
        # 保存单个文件
        model_id = record.get('id', record.get('resourceId', 'unknown'))
        safe = _safe_id(model_id)
        file_path = by_id_dir / f"{safe}.json"
        file_path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2),
            encoding='utf-8'
        )
    
    # 按 publisher 排序
    models.sort(key=lambda x: (x.get('publisher', ''), x.get('name', '')))
    
    # 保存汇总文件
    (out_dir / 'models_complete.json').write_text(
        json.dumps(models, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    
    # 统计信息
    print(f"\n✅ 完成！")
    print(f"- 总共提取: {len(models)} 个模型")
    print(f"- 输出目录: {by_id_dir}")
    print(f"- 汇总文件: models_complete.json")
    
    # 统计
    all_label_keys = set()
    all_general_tags = set()
    publishers = set()
    
    for model in models:
        all_label_keys.update(model.get('labels', {}).keys())
        all_general_tags.update(model.get('generalTags', []))
        if model.get('publisher'):
            publishers.add(model['publisher'])
    
    print(f"\n📊 统计信息:")
    print(f"- Publishers: {len(publishers)} 个")
    print(f"  {sorted(publishers)[:10]}")
    print(f"- Labels 类型: {sorted(all_label_keys)}")
    print(f"- General Tags: {len(all_general_tags)} 个")
    print(f"  示例: {sorted(list(all_general_tags))[:15]}")
    
    # 显示前3个模型
    print("\n📝 前3个模型示例:")
    for i, model in enumerate(models[:3], 1):
        print(f"\n{i}. {model.get('id')}")
        print(f"   Name: {model.get('name')}")
        print(f"   Publisher: {model.get('publisher')}")
        print(f"   Tags: {', '.join(model.get('generalTags', [])[:5])}")
        desc = model.get('description', '')
        if desc:
            print(f"   Description: {desc[:80]}...")


if __name__ == '__main__':
    main()
