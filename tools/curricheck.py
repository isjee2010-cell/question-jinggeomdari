"""교육과정 원문 대조 검수.

site/data/<과목>.json 에 들어간 교육과정 문장(성취기준, 해설, 고려 사항, 핵심 아이디어, 내용 요소, 용어)을
교육부 고시 제2022-33호 [별책 8] 원본 PDF(SHA-256 ba7c7c63…)에서 뽑은 텍스트와 기계적으로 대조한다.
- 비교는 공백·줄바꿈을 모두 지우고, 가운뎃점(·, ⋅)과 따옴표 모양을 하나로 맞춘 뒤 부분 문자열로 한다.
- PDF에서 수식은 수학 글꼴(사용자 정의 영역 문자)로 들어 있어 텍스트로 빠지므로,
  데이터 쪽의 $…$ 수식과 원문 쪽의 사용자 정의 영역 문자는 지우고 비교한다(수식 자체는 따로 눈으로 확인).
- 쪽 번호: 영역(성취기준 목록)이 데이터에 적힌 인쇄 쪽에 실제로 있는지 PDF 쪽별 텍스트로 확인한다(인쇄 쪽 = PDF 쪽 − 6).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.environ.get("QJ_PDF", os.path.join(ROOT, "curriculum", "byeolchaek8.pdf"))
DATA = os.path.join(ROOT, "site", "data")
OFFSET = 6
RANGES = {  # 인쇄 쪽 범위
    "common1": (57, 75), "common2": (57, 75), "algebra": (99, 110), "calculus1": (111, 124),
    "probstat": (125, 138), "calculus2": (141, 154), "econmath": (169, 182), "aimath": (183, 197),
    "mathculture": (215, 229), "practstat": (230, 243),
}


def pdf_page(p):
    return subprocess.run(["pdftotext", "-f", str(p + OFFSET), "-l", str(p + OFFSET), "-layout", PDF, "-"],
                          capture_output=True, text=True).stdout


def norm(s):
    s = re.sub(r"\$[^$]*\$", "", s)
    s = unicodedata.normalize("NFKC", s)
    s = "".join(ch for ch in s if not (0xE000 <= ord(ch) <= 0xF8FF))
    s = s.replace("⋅", "·").replace("‧", "·").replace("ㆍ", "·").replace("・", "·")
    s = s.replace("“", "\"").replace("”", "\"").replace("‘", "'").replace("’", "'")
    s = s.replace("•", "")
    s = re.sub(r"\s+", "", s)
    return s


LABELS = ["핵심아이디어", "지식·이해", "과정·기능", "가치·태도", "범주", "내용요소"]


def strip_labels(s):
    for lb in LABELS:
        s = s.replace(lb, "")
    return s


def skeleton(s):
    """수식을 뺀 뼈대: 한글과 따옴표·쉼표·마침표·괄호만 남긴다."""
    s = norm(s)
    return "".join(ch for ch in s if "가" <= ch <= "힣" or ch in "',.()")


# 쪽 이미지를 눈으로 보고 수식·기호까지 원문과 같음을 확인한 항목(2026-12-04).
# 값은 확인 당시 데이터 문장의 sha1 앞 10자리이다. 문장이 바뀌면 다시 '확인 필요'로 돌아간다.
VISUAL_OK = {
    ("common1", "해설", "해설 1-1"): "0eac0e40cb",
    ("common1", "고려 사항", "고려 3-1"): "f15f0e3944",
    ("common1", "고려 사항", "고려 4-1"): "a45b9c5556",
    ("common2", "고려 사항", "고려 2-1"): "723a164939",
    ("common2", "고려 사항", "고려 3-1"): "d06d6c9f37",
    ("algebra", "고려 사항", "고려 1-1"): "5581210555",
    ("algebra", "고려 사항", "고려 2-1"): "028328d485",
    ("calculus1", "고려 사항", "고려 1-1"): "7c8010df3a",
    ("calculus1", "고려 사항", "고려 2-1"): "ded191b3d7",
    ("probstat", "고려 사항", "고려 1-1"): "05080362b6",
    ("probstat", "고려 사항", "고려 2-1"): "bdcc87a150",
    ("probstat", "고려 사항", "고려 3-1"): "129c3676ab",
    ("probstat", "고려 사항", "고려 3-3"): "74c6195e4b",
    ("calculus2", "고려 사항", "고려 1-1"): "2327b12187",
    ("calculus2", "고려 사항", "고려 1-6"): "58efd67b3f",
    ("calculus2", "해설", "해설 2-1"): "8c49c3d2d9",
    ("calculus2", "해설", "해설 2-2"): "e98d7d4c17",
    ("calculus2", "고려 사항", "고려 2-1"): "6fb874c719",
    ("econmath", "성취기준", "12경수03-02"): "f184cb3700",
    ("econmath", "해설", "해설 3-1"): "1afbce8547",
    ("practstat", "고려 사항", "고려 3-1"): "296aeafbb1",
    ("practstat", "용어", "(3)"): "072d5c12f1",
}


def h10(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]


def main(keys):
    report = {}
    pages = {}
    for key in keys:
        d = json.load(open(f"{DATA}/{key}.json", encoding="utf-8"))
        c = d["curriculum"]
        a, b = RANGES[key]
        for p in range(a, b + 1):
            if p not in pages:
                pages[p] = pdf_page(p)
        full = norm("".join(pages[p] for p in range(a, b + 1)))
        full2 = strip_labels(full)
        skel = skeleton("".join(pages[p] for p in range(a, b + 1)))
        skel2 = strip_labels(skel)
        probs, mathchk, n = [], [], 0

        def check(kind, label, text):
            nonlocal n
            n += 1
            t = norm(text)
            if not t or t in full or strip_labels(t) in full2:
                return
            k = skeleton(text)
            if k and (k in skel or k in skel2):
                mathchk.append((kind, label, text))
            else:
                probs.append((kind, label, text))

        for i, idea in enumerate(c["ideas"]):
            check("핵심 아이디어", str(i + 1), idea)
        for dom, items in c["knowledge"].items():
            check("내용 요소 영역", dom, dom)
            for it in items:
                check("지식·이해", dom, it)
        for it in c["skills"]:
            check("과정·기능", "", it)
        for it in c["values"]:
            check("가치·태도", "", it)
        codes_data = []
        for dm in c["domains"]:
            check("영역 이름", f"({dm['no']})", dm["name"])
            pg = norm(pages[dm["page"]])
            first = dm["standards"][0]["code"] if dm["standards"] else None
            n += 1
            if first and norm(f"[{first}]") not in pg:
                probs.append(("쪽 번호", f"({dm['no']}) 인쇄 {dm['page']}쪽", f"{first}이(가) 그 쪽에 없음"))
            for st in dm["standards"]:
                codes_data.append(st["code"])
                check("성취기준", st["code"], f"[{st['code']}] " + st["text"])
            for e in dm["explanations"]:
                check("해설", e["id"], e["text"])
            for g in dm["considerations"]:
                check("고려 사항", g["id"], g["text"])
            for t in dm.get("terms", []):
                check("용어", f"({dm['no']})", t)
        # 원문의 성취기준 코드 전수와 비교
        raw = "".join(pages[p] for p in range(a, b + 1))
        prefix = re.match(r"(12[^0-9]+?)\d\d-\d\d|(12[^0-9]+?)-\d\d-\d\d", codes_data[0])
        pat = re.escape(codes_data[0].rsplit("-", 2)[0].rstrip("0123456789")) if "-" in codes_data[0] else None
        code_re = re.compile(r"\[(" + re.escape(re.sub(r"\d\d-\d\d$", "", codes_data[0])) + r"\d\d-\d\d)\]")
        codes_src = sorted(set(code_re.findall(raw)))
        n += 1
        if sorted(set(codes_data)) != codes_src:
            probs.append(("성취기준 목록", "", f"원문 {len(codes_src)}개, 데이터 {len(set(codes_data))}개: "
                          f"빠짐 {sorted(set(codes_src) - set(codes_data))} 남음 {sorted(set(codes_data) - set(codes_src))}"))
        sets = {s["code"] for s in d["sets"]}
        n += 1
        if sets != set(codes_data):
            probs.append(("질문 세트", "", f"세트 없는 성취기준 {sorted(set(codes_data) - sets)}"))
        report[key] = (n, probs, mathchk)
    total = tm = tv = 0
    for key, (n, probs, mathchk) in report.items():
        seen = [x for x in probs + mathchk if VISUAL_OK.get((key, x[0], x[1])) == h10(x[2])]
        probs = [x for x in probs if x not in seen]
        mathchk = [x for x in mathchk if x not in seen]
        total += len(probs)
        tm += len(mathchk)
        tv += len(seen)
        print(f"== {key}: 대조 {n}건, 글자 일치 {n - len(probs) - len(mathchk) - len(seen)}건, "
              f"수식 눈 확인 완료 {len(seen)}건, 확인 필요 {len(mathchk)}건, 불일치 {len(probs)}건")
        for kind, label, text in probs:
            print(f"   불일치 [{kind}] {label} :: {text[:140]}")
        for kind, label, text in mathchk:
            print(f"   수식 확인 필요 [{kind}] {label} :: {text[:100]}")
        if "--dump" in sys.argv:
            for kind, label, text in probs + mathchk:
                print(f"DUMP\t{key}\t{kind}\t{label}\t{h10(text)}")
    print(f"불일치 {total}건 / 수식 확인 필요 {tm}건 / 눈 확인 완료 {tv}건")


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")] or list(RANGES))
