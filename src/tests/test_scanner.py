import pytest
from pathlib import Path
from datetime import datetime
from core.scanner import scan_dir
from core.models import FileRecord

def test_scan_emptydir(tmp_path):
    records=scan_dir(tmp_path)

    assert records==[]

def test_scan_file(tmp_path):
    file=tmp_path/'高数第一章课件.pdf'
    file.write_text('gaoshu',encoding='utf-8')
    records=scan_dir(tmp_path)
    record=records[0]

    assert len(records)==1
    assert isinstance(record,FileRecord)
    assert record.name=='高数第一章课件.pdf'
    assert record.path==file
    assert record.fmt=='pdf'
    assert record.size==6

def test_scan_subdir(tmp_path):
    sub_dir=tmp_path/'sub'
    sub_dir.mkdir()

    file1=tmp_path/'第一章作业.docx'
    file2=sub_dir/'第一章课件.pdf'
    file1.write_text('zuoye',encoding='utf-8')
    file2.write_text('kejian',encoding='utf-8')
    records=scan_dir(tmp_path)

    assert len(records)==2
    assert {r.name for r in records}=={'第一章作业.docx','第一章课件.pdf'}

def test_scan_nonedir(tmp_path):
    nonedir=tmp_path/'none'
    
    with pytest.raises(FileNotFoundError):
        scan_dir(nonedir)

def test_scan_filename(tmp_path):
    file=tmp_path/'第三章高数作业.docx'
    file.write_text('gaoshuzuoye',encoding='utf-8')

    with pytest.raises(NotADirectoryError):
        scan_dir(file)

def test_scan_fileformat(tmp_path):
    file=tmp_path/'第三章高数课件.pdf'
    file.write_text('kejian',encoding='utf-8')
    records=scan_dir(tmp_path)
    record=records[0]

    assert record.path==file
    assert record.name=='第三章高数课件.pdf'
    assert record.size==6
    assert record.fmt=='pdf'
    assert isinstance(record.datetime,datetime)