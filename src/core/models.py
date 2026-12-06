from dataclasses import dataclass,field
from datetime import datetime
from pathlib import Path

@dataclass
class FileRecord:
    path:Path
    name:str
    datetime:datetime
    size:int
    fmt:str
    pinyin_full:str=''
    pinyin_head:str=''

@dataclass
class SearchResult:
    record:FileRecord
    match:str

@dataclass
class Index:
    count:int
    cost:float