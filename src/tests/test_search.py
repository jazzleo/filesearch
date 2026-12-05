from datetime import datetime
from pathlib import Path
from core.models import FileRecord
from core.search import search

EXACT='exact'
SUBSTR='substr'
PINYIN='pinyin'
PREFIX='prefix'

def make_record(name,pinyin_full='',pinyin_head=''):
    return FileRecord(
        path=Path('D:/files')/name,
        name=name,
        size=1024,
        datetime=datetime(2026,12,5),
        fmt=name.rsplit('.',1)[-1].lower(),
        pinyin_full=pinyin_full,
        pinyin_head=pinyin_head
    )

def test_exact_match():
    records=[make_record('第一章高数.pdf')]
    results=search(records,'第一章高数.pdf')

    assert results
    assert results[0].match==EXACT

def test_substr_match():
    records=[make_record('高数第三章课件.pdf')]
    results=search(records,'第三章')

    assert results
    assert results[0].match==SUBSTR

def test_head_match():
    records=[make_record('大学物理课件.pdf','daxuewulikejian','dxwlkj')]
    results=search(records,'dxwlkj')

    assert results
    assert results[0].match==PINYIN

def test_empty_query():
    assert search([make_record('a.pdf')],'')==[]

def test_empty_result():
    assert search([make_record('a.pdf')],'none')==[]

def test_format_filter():
    records=[
        make_record('第一章作业.docx'),
        make_record('第一章课件.pdf')
    ]
    results=search(records,'第一章',filters={'format':'docx'})

    assert len(results)==1
    assert results[0].record.fmt=='docx'

def test_order_results():
    records=[
        make_record('高数_第三章.docx'),
        make_record('第三章课件.pdf'),
        make_record('第三章')
    ]
    results=search(records,'第三章')

    assert len(results)==3
    assert results[0].match==EXACT
    assert results[1].match==PREFIX
    assert results[2].match==SUBSTR