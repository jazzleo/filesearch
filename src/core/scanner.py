from pathlib import Path
from datetime import datetime
from core.models import FileRecord

def scan_dir(dir):
    dir_path=Path(dir)

    # 空目录或非法目录，返回错误信息
    if not dir_path.exists():
        raise FileNotFoundError(f'目录{dir_path}不存在')

    if not dir_path.is_dir():
        raise NotADirectoryError(f'{dir_path}不是一个合法目录')

    records=[]

    # 扫描目录内所有文件，跳过文件夹
    for file in dir_path.rglob('*'):
        if not file.is_file():
            continue

        # 获取文件信息
        stat=file.stat()
        record=FileRecord(
            path=file,
            name=file.name,
            datetime=datetime.fromtimestamp(stat.st_atime),
            size=stat.st_size,
            fmt=file.suffix.lstrip('.').lower()
        )
        records.append(record)

    return records