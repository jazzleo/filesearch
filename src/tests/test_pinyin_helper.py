from core.pinyin_helper import get_pinyin_full as get_full,get_pinyin_head as get_head

def test_get_full():
    assert get_full('大学物理课件')=='daxuewulikejian'

def test_get_head():
    assert get_head('高数课件')=='gskj'

def test_get_full_empty():
    assert get_full('')==''

def test_get_head_empty():
    assert get_head('')==''

def test_get_full_en():
    assert get_full('English')=='english'

def test_get_full_num():
    assert get_full('123')=='123'

def test_get_head_en():
    assert get_head('English')=='english'

def test_get_head_num():
    assert get_head('123')=='123'

def test_get_full_mixed():
    assert get_full('数据结构DataStructure1')=='shujujiegoudatastructure1'

def test_get_head_mixed():
    assert get_head('数据结构DataStructure1')=='sjjgdatastructure1'