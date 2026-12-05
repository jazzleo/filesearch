import json
from pathlib import Path
from datetime import datetime
from core.models import FileRecord

def save_index(records,path):
    data=[]
    for record in records:
        item={
            'path':str(record.path),
            'name':record.name,
            'datetime':record.datetime.isoformat(),
            'size':record.size,
            'fmt':record.fmt,
            'pinyin_full':record.pinyin_full,
            'pinyin_head':record.pinyin_head
        }
        data.append(item)

    with open(path,'w',encoding='utf-8') as f:
        json.dump(data,f,ensure_ascii=False,indent=4)

def load_index(path):
    path=Path(path)

    if not path.exists():
        raise FileNotFoundError(f'索引文件{path}不存在')

    with open(path,'r',encoding='utf-8') as f:
        data=json.load(f)

    records=[]
    for item in data:
        record=FileRecord(
            path=Path(item['path']),
            name=item['name'],
            datetime=datetime.fromisoformat(item['datetime']),
            size=item['size'],
            fmt=item['fmt'],
            pinyin_full=item['pinyin_full'],
            pinyin_head=item['pinyin_head']
        )
        records.append(record)

    return records