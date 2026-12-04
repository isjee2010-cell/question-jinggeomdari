"""질문 은행 YAML 로더.

작성 편의를 위해 expect/miss/why/hints 는 한 줄 `[a, b]` 형식으로 쓴다.
수식($...$) 안의 쉼표와 중괄호가 YAML flow 문법과 충돌하므로,
파싱 전에 이 줄들을 수식을 보호하며 쪼갠 블록 시퀀스로 바꾼다.
"""
import json
import re
import sys

import yaml

LIST_KEYS = ("expect", "miss", "why", "hints", "rebut")
LINE_RE = re.compile(r"^(\s*)(" + "|".join(LIST_KEYS) + r"): \[(.*)\]\s*$")


def split_items(body: str):
    items, buf, in_math = [], [], False
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == "$":
            in_math = not in_math
            buf.append(ch)
        elif not in_math and body.startswith(", ", i):
            items.append("".join(buf).strip())
            buf = []
            i += 2
            continue
        else:
            buf.append(ch)
        i += 1
    if buf:
        items.append("".join(buf).strip())
    if in_math:
        raise ValueError("닫히지 않은 $: " + body)
    return [x for x in items if x]


def preprocess(text: str) -> str:
    out = []
    for line in text.splitlines():
        m = LINE_RE.match(line)
        if m:
            indent, key, body = m.groups()
            out.append(f"{indent}{key}:")
            for it in split_items(body):
                out.append(f"{indent}  - {json.dumps(it, ensure_ascii=False)}")
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def load(path: str):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(preprocess(f.read()))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        data = load(p)
        print(p, len(data), "sets")
