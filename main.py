from pathlib import Path
from jieba import cut
from collections import defaultdict
from pypinyin import pinyin, Style
from functools import cache
import re


p = Path("docs")
queue = [p]
cnt = 0
d = defaultdict(int)
while queue:
    path = queue.pop()
    for file in path.iterdir():
        if file.is_dir():
            queue.append(file)
        elif file.suffix == ".md":
            s = file.read_text()
            lines = s.splitlines()
            for i, line_raw in enumerate(lines):
                chinese_chars = re.findall(r"[\u4e00-\u9fff]", line_raw)
                if chinese_chars:
                    line = "".join(chinese_chars)
                    words = cut(line)
                    for word in words:
                        if len(word) < 2:
                            continue
                        cnt += 1
                        d[word] += 1
print(f"Total Chinese words: {cnt}")
save_path = Path("dictionaries")
save_path.mkdir(exist_ok=True)

style = [
    ("NORMAL", Style.NORMAL),
    ("TONE", Style.TONE),
    ("TONE2", Style.TONE2),
    ("TONE3", Style.TONE3),
    ("INITIALS", Style.INITIALS),
    ("FIRST_LETTER", Style.FIRST_LETTER),
    ("FINALS", Style.FINALS),
    ("FINALS_TONE", Style.FINALS_TONE),
    ("FINALS_TONE2", Style.FINALS_TONE2),
    ("FINALS_TONE3", Style.FINALS_TONE3),
    ("BOPOMOFO", Style.BOPOMOFO),
    ("BOPOMOFO_FIRST", Style.BOPOMOFO_FIRST),
    ("CYRILLIC", Style.CYRILLIC),
    ("CYRILLIC_FIRST", Style.CYRILLIC_FIRST),
]


@cache
def get_pinyin(word: str, style_enum: Style) -> str:
    return pinyin(word, style=style_enum, neutral_tone_with_five=True)


def write(name: str, template: str, space="'", style_enum=Style.TONE):
    with (save_path / name).open("w", encoding="utf-8") as f:
        print("Writing", name, "...")
        for k, v in sorted(d.items(), key=lambda x: x[1], reverse=True):
            pinyins = get_pinyin(k, style_enum)
            pinyin_str = space.join(item[0] for item in pinyins)
            f.write(template.format(word=k, pinyin=pinyin_str, count=v) + "\n")


for style_name, style_enum in style:
    write(
        f"word_pinyin_freq-{style_name}-tab.txt",
        "{word}\t{pinyin}\t{count}",
        style_enum=style_enum,
    )
    write(
        f"word_pinyin_freq-{style_name}-space.txt",
        "{word} {pinyin} {count}",
        style_enum=style_enum,
    )
    write(
        f"word_pinyin_freq-{style_name}-csv.csv",
        '{word},"{pinyin}",{count}',
        style_enum=style_enum,
    )
write("word_freq-tab.txt", "{word}\t{count}")
write("word_freq-space.txt", "{word} {count}")
write("word_freq-csv.csv", "{word},{count}")
write("word-tab.txt", "{word}")
write("word-space.txt", "{word}")
write("word-csv.csv", "{word}")
