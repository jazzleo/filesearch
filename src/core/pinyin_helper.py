from pypinyin import lazy_pinyin,Style

def get_pinyin_full(query):
    return ''.join(
        lazy_pinyin(query,style=Style.NORMAL)
    ).lower()

def get_pinyin_head(query):
    return ''.join(
        lazy_pinyin(query,style=Style.FIRST_LETTER)
    ).lower()