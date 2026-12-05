from core.models import SearchResult

EXACT='exact'
PREFIX='prefix'
SUBSTR='substr'
PINYIN='pinyin'

ORDER={'exact':0,'prefix':1,'substr':2,'pinyin':3}

def _match(record,query):
    name=record.name.lower()

    # 精准匹配
    if name==query:
        return EXACT

    # 前缀匹配
    if name.startswith(query):
        return PREFIX

    # 子串匹配
    if query in name:
        return SUBSTR

    # 拼音首字母匹配
    if record.pinyin_head and record.pinyin_head.startswith(query):
        return PINYIN

    # 拼音全拼匹配
    if record.pinyin_full and query in record.pinyin_full:
        return PINYIN

    return None

def search(records,query,filters=None,mode='fuzzy'):
    query=query.strip().lower()

    if not query:
        return []
    
    filters=filters or {}
    results=[]
    for r in records:
        if filters.get('format') and r.fmt!=filters['format'].lower():
            continue

        match=_match(r,query)
        if match:
            results.append(SearchResult(r,match=match))

    # 结果呈现优先级：精准匹配>前缀匹配>子串匹配>拼音匹配
    results.sort(key=lambda x:ORDER[x.match])
    return results