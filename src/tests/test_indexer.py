import json
import pytest
from pathlib import Path
from datetime import datetime
from core.models import FileRecord
from core.indexer import save_index,load_index

def test_save_index(tmp_path):
    records=[
        FileRecord(
            path=Path('D:/files/大学物理课件.pdf'),
            name='大学物理课件.pdf',
            datetime=datetime(2026,12,5,17,28,22),
            size=1024,
            fmt='pdf',
            pinyin_full='daxuewulikejian',
            pinyin_head='dxwlkj'
        )
    ]

    index=tmp_path/'index.json'
    save_index(records,index)

    assert index.exists()

def test_load_index(tmp_path):
    index=tmp_path/'index.json'
    data=[
        {
            'path':'D:/files/大学物理课件.pdf',
            'name':'大学物理课件.pdf',
            'datetime':'2026-12-05T17:28:22',
            'size':1024,
            'fmt':'pdf',
            'pinyin_full':'daxuewulikejian',
            'pinyin_head':'dxwlkj'
        }
    ]
    index.write_text(json.dumps(data),encoding='utf-8')

    records=load_index(index)
    record=records[0]

    assert len(records)==1
    assert isinstance(record,FileRecord)
    assert record.name=='大学物理课件.pdf'
    assert record.path==Path('D:/files/大学物理课件.pdf')
    assert record.datetime==datetime(2026,12,5,17,28,22)
    assert record.size==1024
    assert record.fmt=='pdf'

def test_save_load(tmp_path):
    records=[
        FileRecord(
            path=Path('D:/documents/数据结构课件.pdf'),
            name='数据结构课件.pdf',
            datetime=datetime(2026,12,5,17,42,10),
            size=2048,
            fmt='pdf',
            pinyin_full='shujujiegoukejian',
            pinyin_head='sjjgkj'
        )
    ]

    index=tmp_path/'index.json'
    save_index(records,index)
    load=load_index(index)

    assert load==records

def test_savenone(tmp_path):
    index=tmp_path/'index.json'
    save_index([],index)

    assert load_index(index)==[]

def test_loadnone(tmp_path):
    index=tmp_path/'none.json'

    with pytest.raises(FileNotFoundError):
        load_index(index)