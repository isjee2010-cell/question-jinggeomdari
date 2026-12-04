"""과목별 교육과정 JSON + 질문 은행 JSON 생성과 검수.

python3 tools/build.py [과목키 ...]  →  site/data/<과목키>.json, 검수 보고 출력
과목키를 주지 않으면 content/ 에 질문 은행이 있는 모든 과목을 만든다.
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import qload  # noqa: E402
import figs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.environ.get("QJ_RAW", os.path.join(ROOT, "curriculum"))
OUT = os.path.join(ROOT, "site", "data")

PHASES = ["도입", "전개", "정리"]
ROLES = {
    "도입": ["선행지식 활성화", "예측·인지 갈등", "관련성", "목표 설정"],
    "전개": ["핵심 탐구", "점진적 분화", "점검(hinge)"],
    "정리": ["통합적 조정", "일반화", "전이", "성찰·가치", "큰 질문 잇기"],
}
KINDS = ["사실적", "개념적", "논쟁적"]
PAULS = ["명료화", "가정", "근거", "관점", "함의", "목적", "개념", "질문"]
CATS = ["지식·이해", "과정·기능", "가치·태도"]
MODES = ["동시 응답", "멈춤 후 지명", "짝 후 지명", "쓰기 후 공유"]

# 과목 범위 밖 용어 — note 필드는 검사하지 않음
BANNED_CALC1 = ["이계도함수", "변곡점", "오목", "볼록", "구분구적법", "합성함수의 미분", "연쇄법칙",
          "몫의 미분", "치환적분", "부분적분", "로피탈", "급수", "수열의 극한", "자연로그", "삼각함수의 미분"]
# 닫힌 꼬리 질문·형식적 확인 질문
CLOSED_TAILS = [r"맞지\?", r"그렇지\?", r"이지\?", r"알겠니\?", r"이해했니\?", r"질문 있니\?", r"알았지\?"]


def parse_index(path):
    text = open(path, encoding="utf-8").read()
    text = text.split("## 범위·수준·방법을 제한하는 조항 모음")[0] + "\n" + \
        "## 용어와 기호" + text.split("## 용어와 기호", 1)[1]
    domains, cur = [], None
    terms_dom = None
    for line in text.splitlines():
        m = re.match(r"^## \((\d)\) (.+?)\s+\(인쇄 (\d+)쪽\)", line)
        if m:
            cur = {"no": int(m.group(1)), "name": m.group(2), "page": int(m.group(3)),
                   "standards": [], "explanations": [], "considerations": [], "terms": [], "class_terms": []}
            domains.append(cur)
            continue
        m = re.match(r"^\| \[(12[가-힣ⅠⅡ]+-?\d\d-\d\d)\] \| (.+?) \|$", line)
        if m and cur:
            cur["standards"].append({"code": m.group(1), "text": m.group(2)})
            continue
        m = re.match(r"^\| (해설 \d-\d) \| (.+?) \| (.+?) \|$", line)
        if m and cur:
            codes = re.findall(r"12[가-힣ⅠⅡ]+-?\d\d-\d\d", m.group(2))
            cur["explanations"].append({"id": m.group(1), "codes": codes, "text": m.group(3)})
            continue
        m = re.match(r"^\| (고려 \d-\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", line)
        if m and cur:
            typ = m.group(3)
            if "용어" in typ:
                kind = "vocab"
            elif any(k in typ for k in ("제외", "범위 한정", "수준 제한")):
                kind = "hard"
            elif any(k in typ for k in ("방법", "중점")):
                kind = "soft"
            else:
                kind = "value"
            cur["considerations"].append({
                "id": m.group(1), "text": m.group(2), "type": typ, "kind": kind,
                "related": [c.strip() for c in m.group(4).split(",")], "gist": m.group(5)})
            continue
        m = re.match(r"^### \((\d)\) ", line)
        if m and "용어와 기호" in text and domains:
            terms_dom = domains[int(m.group(1)) - 1]
            continue
        m = re.match(r"^목록\(\d+개\): (.+)$", line)
        if m and terms_dom:
            terms_dom["terms"] = [t.strip() for t in m.group(1).split(" / ")]
            continue
        m = re.match(r"^교수⋅학습 상황에서만 쓸 수 있는 용어\(원문\): (.+)$", line)
        if m and terms_dom:
            terms_dom["class_terms"] = re.findall(r"‘(.+?)’", m.group(1))
    return domains


def kind_of(typ):
    if "용어" in typ or "기호" in typ:
        return "vocab"
    if any(k in typ for k in ("제외", "범위 한정", "수준 제한", "간단히", "해석 제한", "깊이 제한")):
        return "hard"
    if any(k in typ for k in ("방법", "중점", "공학", "순서")):
        return "soft"
    return "value"


def parse_index_list(path, section):
    """공통수학1·2처럼 목록형으로 정리한 색인(common12_index.md)에서 한 과목 부분을 읽는다."""
    text = open(path, encoding="utf-8").read()
    part = text.split(f"## {section}", 1)[1]
    part = re.split(r"\n## ", part, maxsplit=1)[0]
    domains, cur, blk = [], None, None
    last_ex = None
    lines = part.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^### \((\d)\) (.+)$", line)
        if m:
            cur = {"no": int(m.group(1)), "name": m.group(2).strip(), "page": None,
                   "standards": [], "explanations": [], "considerations": [], "terms": [], "class_terms": []}
            domains.append(cur)
            continue
        m = re.match(r"^#### (.+)$", line)
        if m:
            blk = m.group(1)
            continue
        if not cur:
            continue
        if blk == "성취기준":
            m = re.match(r"^- \[(.+?)\] (.+?)\s+〔p\.(\d+)〕", line)
            if m:
                cur["standards"].append({"code": m.group(1), "text": m.group(2).strip()})
                cur["page"] = cur["page"] or int(m.group(3))
        elif blk and blk.startswith("(가)"):
            m = re.match(r"^- 대상: (.+?) 〔", line)
            if m:
                last_ex = {"id": f"해설 {cur['no']}-{len(cur['explanations'])+1}",
                           "codes": re.findall(r"\[(.+?)\]", m.group(1)), "text": ""}
                cur["explanations"].append(last_ex)
                continue
            m = re.match(r"^  - 원문: (?:\[.+?\] )?(.+)$", line)
            if m and last_ex is not None:
                last_ex["text"] = m.group(1).strip()
                continue
            m = re.match(r"^    - (.+)$", line)
            if m and last_ex is not None:
                last_ex["text"] += (" " if last_ex["text"].endswith(".") else ", ") + m.group(1).strip()
        elif blk and blk.startswith("(나)"):
            m = re.match(r"^- \d-(\d)-C(\d+) 〔p\.\d+〕 (.+)$", line)
            if m:
                rel, typ = [], ""
                for nxt in lines[i + 1:i + 4]:
                    r = re.match(r"^  - 관련 성취기준\(분석\): (.+)$", nxt)
                    if r:
                        rel = re.findall(r"\d\d[^\s,()~]*-\d\d-\d\d", r.group(1))
                    t = re.match(r"^  - 표시: (.+)$", nxt)
                    if t:
                        typ = t.group(1)
                if not rel:
                    rel = [x["code"] for x in cur["standards"]]
                cur["considerations"].append({
                    "id": f"고려 {cur['no']}-{m.group(2)}", "text": m.group(3).strip(), "type": typ,
                    "kind": kind_of(typ), "related": rel, "gist": typ})
        elif blk == "용어와 기호":
            m = re.match(r"^- 공식 용어와 기호\(원문 목록 순서\): (.+)$", line)
            if m:
                cur["terms"] = [t.strip() for t in m.group(1).split(" / ")]
            m = re.match(r"^- 교수⋅학습 상황에서 사용할 수 있는 용어\(.+?\): (.+)$", line)
            if m:
                cur["class_terms"] = [t.strip() for t in m.group(1).split(" / ")]
    return domains


def parse_index_list2(path, pages):
    """확률과 통계처럼 ‘- [코드] 문장’, ‘- 해설 1-E1 → …’, ‘- 고려 1-N1 (…): • …’ 꼴로 정리한 색인을 읽는다.
    해설·고려 번호는 다른 과목과 같게 ‘해설 1-1’, ‘고려 1-1’로 바꾼다."""
    text = open(path, encoding="utf-8").read()
    body, rest = text.split("## 범위·깊이·방법을 제한하는 항목", 1)
    terms_part = rest.split("## 용어와 기호", 1)[1] if "## 용어와 기호" in rest else ""
    types = {}
    for m in re.finditer(r"^- (\d-[EN]\d+) \| 제한 유형: (.+?) \|", rest, re.M):
        types[m.group(1)] = m.group(2).strip()
    domains, cur = [], None
    for line in body.splitlines():
        m = re.match(r"^## \((\d)\) (.+)$", line)
        if m:
            no = int(m.group(1))
            cur = {"no": no, "name": m.group(2).strip(), "page": pages[no - 1],
                   "standards": [], "explanations": [], "considerations": [], "terms": [], "class_terms": []}
            domains.append(cur)
            continue
        if not cur:
            continue
        m = re.match(r"^- \[(12[^\]]+)\] (.+)$", line)
        if m:
            cur["standards"].append({"code": m.group(1), "text": m.group(2).strip()})
            continue
        m = re.match(r"^- 해설 (\d)-E(\d+) → 대상 코드 (.+?): • (?:\[.+?\] )?(.+)$", line)
        if m:
            cur["explanations"].append({"id": f"해설 {m.group(1)}-{m.group(2)}",
                                        "codes": re.findall(r"\[(.+?)\]", m.group(3)), "text": m.group(4).strip()})
            continue
        m = re.match(r"^- 고려 (\d)-N(\d+) \(관련 코드: (.+?);.*?\): • (.+)$", line)
        if m:
            typ = types.get(f"{m.group(1)}-N{m.group(2)}", "")
            cur["considerations"].append({
                "id": f"고려 {m.group(1)}-{m.group(2)}", "text": m.group(4).strip(), "type": typ,
                "kind": kind_of(typ), "related": re.findall(r"\[(.+?)\]", m.group(3)), "gist": typ or "지도 방향"})
    tdom = None
    for line in terms_part.splitlines():
        m = re.match(r"^### \((\d)\) ", line)
        if m:
            tdom = domains[int(m.group(1)) - 1]
            continue
        m = re.match(r"^- (용어|기호): (.+)$", line)
        if m and tdom is not None:
            tdom["terms"] += [t.strip() for t in m.group(2).split(" / ") if not re.match(r"^\(.*없음\)$", t.strip())]
        m = re.match(r"^- \((\d)\) .+?: (.+)$", line)
        if m:
            domains[int(m.group(1)) - 1]["class_terms"] = re.findall(r"‘(.+?)’", m.group(2))
    return domains


def expand_codes(txt):
    """‘12경수01-01~12경수01-05’ 같은 범위 표기를 코드 목록으로 바꾼다."""
    out = []
    for part in re.split(r",\s*", txt):
        m = re.match(r"^(12[가-힣]+)(\d\d)-(\d\d)~12[가-힣]+(\d\d)-(\d\d)", part.strip())
        if m and m.group(2) == m.group(4):
            out += [f"{m.group(1)}{m.group(2)}-{k:02d}" for k in range(int(m.group(3)), int(m.group(5)) + 1)]
            continue
        out += re.findall(r"12[가-힣]+\d\d-\d\d", part)
    return out


def parse_index_list3(path, pages):
    """경제 수학·인공지능 수학처럼 ‘- **[코드]** 문장’, ‘- 대상: [코드] / 원문: •’, 고려 사항 표 꼴로 정리한 색인을 읽는다."""
    text = open(path, encoding="utf-8").read()
    body = re.split(r"\n## 범위·깊이·방법 제한 모아 보기", text)[0]
    domains, cur, sub, pending = [], None, None, None
    for line in body.splitlines():
        m = re.match(r"^## \((\d)\) (.+)$", line)
        if m:
            no = int(m.group(1))
            cur = {"no": no, "name": m.group(2).strip(), "page": pages[no - 1],
                   "standards": [], "explanations": [], "considerations": [], "terms": [], "class_terms": []}
            domains.append(cur)
            sub = None
            continue
        if not cur:
            continue
        if line.startswith("### "):
            sub = line[4:].strip()
            continue
        m = re.match(r"^- \*\*\[(12[^\]]+)\]\*\* (.+)$", line)
        if m:
            cur["standards"].append({"code": m.group(1), "text": m.group(2).strip()})
            continue
        m = re.match(r"^- 대상: \[(.+?)\]", line)
        if m:
            pending = m.group(1)
            continue
        m = re.match(r"^\s+- 원문: • (?:\[.+?\] )?(.+)$", line)
        if m and pending:
            cur["explanations"].append({"id": f"해설 {cur['no']}-{len(cur['explanations']) + 1}",
                                        "codes": [pending], "text": m.group(1).strip()})
            pending = None
            continue
        m = re.match(r"^\| (\d+) \| • (.+?) \| (.+?) \| (.+?) \|$", line)
        if m and sub and sub.startswith("(나)"):
            typ = m.group(4).strip()
            kind = "value" if "가치" in typ else ("hard" if "범위 제한" in typ else kind_of(typ))
            cur["considerations"].append({
                "id": f"고려 {cur['no']}-{m.group(1)}", "text": m.group(2).strip(), "type": typ, "kind": kind,
                "related": expand_codes(m.group(3)), "gist": typ})
            continue
        if sub == "용어와 기호" and line.startswith("- "):
            cur["terms"] += re.findall(r"‘(.+?)’", line)
    return domains


def parse_index_list4(path, pages):
    """실용 통계·수학과 문화처럼 ‘- [코드] 문장’, ‘- 대상 코드: 코드 / • 문장’, 영역 단위 고려 사항(‘- • 문장’)과
    끝의 제한 표시 표·용어 목록으로 정리한 색인을 읽는다."""
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"\n## 범위·깊이·방법 제한 표시", text)
    body, tail = parts[0], (parts[1] if len(parts) > 1 else "")
    # 제한 표시 표: 고려 사항 원문 → (제한 유형, 주로 관련된 코드)
    limits = {}
    for line in tail.splitlines():
        m = re.match(r"^\| \(\d\) .+? \| • (.+?) \| (.+?) \| (.+?) \|$", line)
        if m:
            limits[m.group(1).strip()] = (m.group(2).strip(), expand_codes(m.group(3)))
    domains, cur, sub, pending, area_codes = [], None, None, None, []
    for line in body.splitlines():
        m = re.match(r"^## \((\d)\) (.+)$", line)
        if m:
            no = int(m.group(1))
            cur = {"no": no, "name": m.group(2).strip(), "page": pages[no - 1],
                   "standards": [], "explanations": [], "considerations": [], "terms": [], "class_terms": []}
            domains.append(cur)
            sub = None
            continue
        if not cur:
            continue
        if line.startswith("### "):
            sub = line[4:].strip()
            continue
        m = re.match(r"^- \[(12[^\]]+)\] (.+)$", line)
        if m and sub == "성취기준":
            cur["standards"].append({"code": m.group(1), "text": m.group(2).strip()})
            continue
        m = re.match(r"^- 대상 코드: (.+?)\s*$", line)
        if m:
            pending = expand_codes(m.group(1))
            continue
        m = re.match(r"^\s+• (?:\[.+?\] )?(.+)$", line)
        if m and pending:
            cur["explanations"].append({"id": f"해설 {cur['no']}-{len(cur['explanations']) + 1}",
                                        "codes": pending, "text": m.group(1).strip()})
            pending = None
            continue
        m = re.match(r"^해당 코드\(영역 전체\): (.+)$", line)
        if m:
            area_codes = expand_codes(m.group(1))
            continue
        m = re.match(r"^- • (.+)$", line)
        if m and sub and sub.startswith("(나)"):
            txt = m.group(1).strip()
            if txt == "없음":
                continue
            typ, rel = limits.get(txt, ("", area_codes))
            if "용어와 기호" in txt:
                kind = "vocab"
            elif typ.startswith("내용 제한"):
                kind = "hard"
            elif typ.startswith("가치") or any(k in txt for k in ("민주 시민", "생태전환", "윤리", "흥미", "태도")):
                kind = "value"
            else:
                kind = "soft"
            cur["considerations"].append({
                "id": f"고려 {cur['no']}-{len(cur['considerations']) + 1}", "text": txt, "type": typ or "적용 시 고려 사항",
                "kind": kind, "related": rel or area_codes, "gist": typ or "적용 시 고려 사항"})
            if kind == "vocab":
                cur["terms"] += re.findall(r"‘(.+?)’", txt.split("다룬다")[0])[-1].split(", ") if "‘" in txt else []
            continue
    return domains


def parse_content_system(path, section=None):
    out = {"ideas": [], "knowledge": {}, "skills": [], "values": []}
    sec, sub = None, None
    src = open(path, encoding="utf-8").read()
    if section:
        src = src.split(f"## {section}", 1)[1]
        src = re.split(r"\n## ", src, maxsplit=1)[0]
    for line in src.splitlines():
        line = line.rstrip()
        # 확률과 통계처럼 ‘### 지식⋅이해 / #### 영역’ 꼴로 정리한 파일도 같은 방식으로 읽는다
        m = re.match(r"^### (지식|과정|가치)", line)
        if m:
            line = "## 내용 요소 — " + m.group(1)
        m = re.match(r"^#### (.+)$", line)
        if m:
            line = "**" + m.group(1).strip() + "**"
        line = re.sub(r"^### ", "## ", line)
        line = re.sub(r"^\d+\. ", "- ", line)
        if line.startswith("## 핵심 아이디어"):
            sec = "ideas"
        elif line.startswith("## 내용 요소 — 지식"):
            sec = "knowledge"
        elif line.startswith("## 내용 요소 — 과정"):
            sec = "skills"
        elif line.startswith("## 내용 요소 — 가치"):
            sec = "values"
        elif line.startswith("## "):
            sec = None
        elif sec == "knowledge" and re.match(r"^\| (?!영역|---)(.+?) \| (⋅.+) \|$", line):
            m2 = re.match(r"^\| (.+?) \| (⋅.+) \|$", line)
            out["knowledge"][m2.group(1).strip()] = [x.lstrip("⋅").strip() for x in m2.group(2).split("<br>")]
        elif line.startswith("**") and sec == "knowledge":
            sub = line.strip("*")
            out["knowledge"][sub] = []
        elif line.startswith("⋅") and sec in ("ideas", "skills", "values"):
            out[sec].append(line.lstrip("⋅").strip())
        elif line.startswith("- ") and sec:
            item = line[2:].lstrip("⋅").strip()
            if sec == "knowledge":
                out["knowledge"][sub].append(item)
            else:
                out[sec].append(item)
    return out


def ref(r):
    if not r:
        return None
    r = str(r)
    return {"id": r.rstrip("!"), "open": r.endswith("!")}


def merge_links(sets, domains, links, curri_knowledge):
    errs = []
    meta = links.pop("_domains")
    for dm in meta:
        dom = domains[dm["num"] - 1]
        dom["bq"] = dm["bq"]
        dom["phrases"] = dm["phrases"]
        dom["units"] = dm.get("units", [])
        kn = curri_knowledge.get(dom["name"], [])
        got = [c for u in dom["units"] for c in u["codes"]]
        if sorted(got) != sorted(x["code"] for x in dom["standards"]):
            errs.append(f"중단원 코드 배치 오류: {dom['name']}")
        for u in dom["units"]:
            if u["name"] not in kn:
                errs.append(f"중단원 이름이 내용 요소에 없음: {u['name']}")
        for ph in dm["phrases"]:
            if ph["match"] not in dom["idea"]:
                errs.append(f"핵심 아이디어 구절 불일치: {ph['id']}")
    for s in sets:
        L = links.get(s["code"])
        if not L:
            errs.append(f"[{s['code']}] 연결 데이터 없음")
            continue
        uid = re.sub(r"\D", "", s["code"])[-4:]
        s["focus"] = L["focus"]
        dom0 = next(d for d in domains if any(x["code"] == s["code"] for x in d["standards"]))
        s["unit"] = next((u["name"] for u in dom0.get("units", []) if s["code"] in u["codes"]), "")
        s["figures"] = [figs.build_figure(f, uid + f["id"]) for f in L.get("figures", [])]
        for q in s["questions"]:
            ql = L["q"].get(q["id"])
            if not ql:
                errs.append(f"[{s['code']}]{q['id']} 연결 없음")
                continue
            q["idea"], q["bridge"] = ql["idea"], ql["bridge"]
            if "miss" in ql:
                q["miss"] = q.get("miss", []) + ql["miss"]
            if "rebut" in ql:
                q["rebut"] = ql["rebut"]
            if ql.get("fig"):
                q["fig"] = ref(ql["fig"])
        if L.get("ladder_fig"):
            s["ladder"]["fig"] = ref(L["ladder_fig"])
        if L.get("basic_fig"):
            s["basic"]["fig"] = ref(L["basic_fig"])
        dom = next(d for d in domains if any(x["code"] == s["code"] for x in d["standards"]))
        s["questions"].append({
            "id": "CQ", "phase": "정리", "role": "큰 질문 잇기",
            "text": f"칠판 맨 위의 큰 질문 「{dom['bq']}」에 오늘 배운 것은 어떤 답을 하나 보탰을까? 한 문장으로 써 보자.",
            "kind": "개념적", "paul": "개념", "cat": "지식·이해", "wait": 60, "mode": "쓰기 후 공유",
            "expect": [L["bq"]], "idea": L["focus"][0]})
    return errs


def all_strings(obj, skip=("note",)):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip:
                continue
            yield from all_strings(v, skip)
    elif isinstance(obj, list):
        for v in obj:
            yield from all_strings(v, skip)
    elif isinstance(obj, (str, int, float)):
        yield str(obj)


def lint(sets, curri, banned):
    errs, warns = [], []
    codes = {s["code"] for d in curri["domains"] for s in d["standards"]}
    ids = {x["id"] for d in curri["domains"] for x in d["explanations"] + d["considerations"]}
    seen = set()
    for st in sets:
        c = st.get("code", "?")
        tag = f"[{c}]"
        if c not in codes:
            errs.append(f"{tag} 교육과정에 없는 코드")
        if c in seen:
            errs.append(f"{tag} 중복")
        seen.add(c)
        for k in ("title", "generalization", "problematic", "organizer", "questions", "ladder", "basic", "guard"):
            if k not in st:
                errs.append(f"{tag} 필드 없음: {k}")
        for g in st.get("guard", []):
            if g not in ids:
                errs.append(f"{tag} guard 항목 없음: {g}")
        qs = st.get("questions", [])
        qids = [q["id"] for q in qs]
        if len(set(qids)) != len(qids):
            errs.append(f"{tag} 질문 id 중복")
        for ph in PHASES:
            if not any(q["phase"] == ph for q in qs):
                errs.append(f"{tag} {ph} 단계 질문 없음")
        if not any(q["cat"] == "가치·태도" for q in qs):
            warns.append(f"{tag} 가치·태도 질문 없음")
        if not any(q["role"] == "점검(hinge)" for q in qs):
            warns.append(f"{tag} hinge 질문 없음")
        for q in qs:
            qt = f"{tag}{q['id']}"
            for k in ("phase", "role", "text", "kind", "paul", "cat", "wait", "mode"):
                if k not in q:
                    errs.append(f"{qt} 필드 없음: {k}")
            if q.get("role") not in ROLES.get(q.get("phase"), []):
                errs.append(f"{qt} 단계-역할 불일치: {q.get('phase')}/{q.get('role')}")
            for k, allowed in (("kind", KINDS), ("paul", PAULS), ("cat", CATS), ("mode", MODES)):
                if q.get(k) not in allowed:
                    errs.append(f"{qt} {k} 값 오류: {q.get(k)}")
            if not isinstance(q.get("wait"), int):
                errs.append(f"{qt} wait는 초 단위 정수")
            if "options" in q:
                n = len(q["options"])
                if not (1 <= q.get("answer", 0) <= n):
                    errs.append(f"{qt} answer 범위 오류")
                if len(q.get("why", [])) != n:
                    errs.append(f"{qt} why 개수 {len(q.get('why', []))} ≠ 선택지 {n}")
            if q.get("role") != "큰 질문 잇기" and not (q.get("idea") and q.get("bridge")):
                errs.append(f"{qt} 핵심 아이디어 연결(idea/bridge) 없음")
            dom_ph = {ph["id"] for d in curri["domains"] for ph in d.get("phrases", [])}
            if q.get("idea") and q["idea"] not in dom_ph:
                errs.append(f"{qt} idea 값 오류: {q['idea']}")
            if q.get("miss") and len(q.get("rebut", [])) != len(q["miss"]) and "options" not in q:
                errs.append(f"{qt} 오개념 {len(q['miss'])}개 ≠ 되묻기 {len(q.get('rebut', []))}개")
            if "options" in q and len(q.get("rebut", [])) != len(q["options"]):
                errs.append(f"{qt} hinge 되묻기 개수 ≠ 선택지")
            figids = {f["id"] for f in st.get("figures", [])}
            if q.get("fig") and q["fig"]["id"] not in figids:
                errs.append(f"{qt} 그림 없음: {q['fig']['id']}")
            for pat in CLOSED_TAILS:
                if re.search(pat, q.get("text", "")):
                    warns.append(f"{qt} 닫힌 꼬리 질문: {pat}")
        lad = st.get("ladder", {})
        if lad.get("target") not in qids:
            errs.append(f"{tag} ladder.target 없음")
        for k in ("l1", "l2", "l3", "back"):
            if not lad.get(k):
                errs.append(f"{tag} ladder.{k} 없음")
        figids = {f["id"] for f in st.get("figures", [])}
        for k, obj in (("ladder", lad), ("basic", st.get("basic", {}))):
            if obj.get("fig") and obj["fig"]["id"] not in figids:
                errs.append(f"{tag} {k} 그림 없음")
        b = st.get("basic", {})
        for k in ("text", "hints", "expect", "source"):
            if k not in b:
                errs.append(f"{tag} basic.{k} 없음")
        for s in all_strings(st):
            if s.count("$") % 2:
                errs.append(f"{tag} $ 짝 안 맞음: {s[:40]}")
            for w in banned:
                if w in s:
                    errs.append(f"{tag} 범위 밖 용어 '{w}': {s[:50]}")
    missing = codes - seen
    if missing:
        warns.append(f"질문 세트가 없는 성취기준: {sorted(missing)}")
    return errs, warns


STATUS = ("2026년 12월 기준 별책 8은 개정되지 않았다(국가교육위원회 고시 제2024-3호·제2026-1호의 개정 대상 아님, 간접 근거). ")
BASIC_SRC = {
    "common": "한국교육과정평가원 「최소 성취수준 보장지도 자료 — 공통수학1, 공통수학2」(ORM 2024-79-2)",
    "kice25": "한국교육과정평가원 「최소 성취수준 보장지도 자료 — 대수, 미적분Ⅰ, 확률과 통계」(ORM 2025-11-2)",
}
SUBJECTS = {
    "calculus1": dict(
        name="미적분Ⅰ", type="일반 선택", fmt="table", index="calculus1_index.md", cs="calculus1_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 인쇄 111–124쪽",
        status=STATUS + "단, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다.",
        idea_map=None, banned=BANNED_CALC1),
    "algebra": dict(
        name="대수", type="일반 선택", fmt="table", index="algebra_index.md", cs="algebra_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「대수」 인쇄 99–110쪽",
        status=STATUS + "단, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다.",
        idea_map=[0, 0, 1],
        banned=["자연로그", "덧셈정리", "배각의 공식", "반각의 공식", "삼각함수의 합성", "시컨트", "코시컨트", "코탄젠트",
                "역삼각함수", "일반해", "점화식", "계차수열", "급수", "수렴", "발산", "극한", "미분", "도함수",
                "부정적분", "정적분", "행렬"]),
    "calculus2": dict(
        name="미적분Ⅱ", type="진로 선택", fmt="list2", pages=[144, 145, 146],
        index="calculus2_index.md", cs="calculus2_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「미적분Ⅱ」 인쇄 141–154쪽",
        status=STATUS + "미적분Ⅱ는 진로 선택 과목이며, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다. 이 과목은 한국교육과정평가원의 최소 성취수준 보장지도 자료가 확인되지 않아 기초 질문은 자체 작성이다.",
        idea_map=[0, 1, 2],
        banned=["로피탈", "테일러", "매클로린", "편미분", "미분방정식", "역삼각함수", "arcsin", "쌍곡선함수", "곡률",
                "비교판정", "비판정", "적분판정", "벡터", "회전체", "이상적분", "특이적분"]),
    "econmath": dict(
        name="경제 수학", type="진로 선택", fmt="list3", pages=[172, 173, 174, 174],
        index="econmath_index.md", cs="econmath_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「경제 수학」 인쇄 169–182쪽",
        status=STATUS + "경제 수학은 진로 선택 과목이며, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다. 이 과목은 한국교육과정평가원의 최소 성취수준 보장지도 자료가 확인되지 않아 기초 질문은 자체 작성이다. 세율·물가·기준금리 같은 실제 자료는 출처의 발표 시점 값이며, 가상의 상황은 문장에 ‘~라고 하자’로 밝혔다.",
        idea_map=[0, 1, 2, 3],
        banned=["연속복리", "미분가능", "편미분", "라그랑주", "무차별곡선", "이계도함수", "변곡점", "볼록", "적분",
                "소비자 잉여", "생산자 잉여", "3×3"]),
    "aimath": dict(
        name="인공지능 수학", type="진로 선택", fmt="list3", pages=[186, 187, 188, 188, 189],
        index="aimath_index.md", cs="aimath_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「인공지능 수학」 인쇄 183–197쪽",
        status=STATUS + "인공지능 수학은 진로 선택 과목이며, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다. 이 과목은 한국교육과정평가원의 최소 성취수준 보장지도 자료가 확인되지 않아 기초 질문은 자체 작성이다. 실제 사례는 보도 시점을 밝혔고, 가상의 자료는 문장에 ‘~라고 하자’로 밝혔다.",
        idea_map=[0, 1, 1, 2, 3],
        banned=["조건부확률", "내적", "회전변환", "도함수", "편미분", "역전파", "시그모이드", "연쇄법칙", "행렬식", "역행렬"]),
    "practstat": dict(
        name="실용 통계", type="융합 선택", fmt="list4", pages=[233, 234, 235, 235],
        index="practstat_index.md", cs="practstat_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「실용 통계」 인쇄 230–243쪽",
        status=STATUS + "실용 통계는 융합 선택 과목이며, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다. 이 과목은 한국교육과정평가원의 최소 성취수준 보장지도 자료가 확인되지 않아 기초 질문은 자체 작성이다. 국가통계 같은 실제 자료는 기준 연도와 발표 기관·시점을 밝혔고(통계청은 2025년 10월 국가데이터처로 바뀌었다), 가상의 자료는 문장에 ‘~라고 하자’로 밝혔다.",
        idea_map=[0, 1, 2, 3],
        banned=["중심극한정리", "카이제곱", "분산분석", "회귀", "상관계수", "베이즈", "포아송", "이항분포", "제1종 오류",
                "제2종 오류", "검정력", "확률밀도함수", "정적분", "표준오차"]),
    "mathculture": dict(
        name="수학과 문화", type="융합 선택", fmt="list4", pages=[218, 219, 220, 221],
        index="mathculture_index.md", cs="mathculture_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「수학과 문화」 인쇄 215–229쪽",
        status=STATUS + "수학과 문화는 융합 선택 과목이며, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다. 이 과목은 한국교육과정평가원의 최소 성취수준 보장지도 자료가 확인되지 않아 기초 질문은 자체 작성이다. 실제 자료와 사실은 기준 연도와 발표 기관·시점을 밝혔고, 가상의 자료는 문장에 ‘~라고 하자’로 밝혔다. 예술 작품과 문학 작품은 원문을 옮기지 않고 수학적 내용만 다루었다.",
        idea_map=[0, 1, 2, 3],
        banned=[]),
    "probstat": dict(
        name="확률과 통계", type="일반 선택", fmt="list2", pages=[128, 129, 130],
        index="probstat_index.md", cs="probstat_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「확률과 통계」 인쇄 125–138쪽",
        status=STATUS + "단, 2026학년도부터 선택과목의 이수 판정은 출석률만 반영하므로 각론의 최소 성취수준 조항은 예방지도·형성평가 지침으로 읽는다.",
        idea_map=[0, 1, 2],
        banned=["표본공간", "근원사건", "복원추출", "비복원추출", "다항정리", "중심극한정리", "베이즈", "포아송", "기하분포",
                "초기하분포", "가설검정", "귀무가설", "유의수준", "t분포", "카이제곱", "공분산", "정적분", "부정적분"]),
    "common1": dict(
        name="공통수학1", type="공통 과목", fmt="list", index="common12_index.md", section="[공통수학1]",
        cs="common12_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「공통수학1, 공통수학2」 인쇄 57–75쪽 중 공통수학1",
        status=STATUS + "공통수학1은 공통 과목이어서 2026학년도에도 출석률과 학업성취율(40%)을 함께 반영해 이수를 판정하므로, 최소 성취수준 보장지도의 직접 대상이다.",
        idea_map=[0, 0, 1, 2],
        banned=["중복순열", "원순열", "같은 것이 있는 순열", "중복조합", "이항정리", "역행렬", "행렬식", "케일리",
                "분수부등식", "무리부등식", "분수방정식", "무리방정식", "삼차부등식", "고차부등식", "복소평면", "극형식",
                "도함수", "미분계수", "벡터", "로그", "수학적 귀납법"]),
    "common2": dict(
        name="공통수학2", type="공통 과목", fmt="list", index="common12_index.md", section="[공통수학2]",
        cs="common12_content_system.md",
        source="교육부 고시 제2022-33호 [별책 8] 수학과 교육과정 (2022.12.22.), 「공통수학1, 공통수학2」 인쇄 57–75쪽 중 공통수학2",
        status=STATUS + "공통수학2는 공통 과목이어서 2026학년도에도 출석률과 학업성취율(40%)을 함께 반영해 이수를 판정하므로, 최소 성취수준 보장지도의 직접 대상이다.",
        idea_map=[0, 1, 2],
        banned=["외분", "좌표축의 평행이동", "한 점에 대한 대칭", "회전이동", "두 원의 위치", "멱집합", "수학적 귀납법",
                "코시", "분수함수", "삼각함수", "지수함수", "로그함수", "도함수", "미분계수", "극한값", "벡터"]),
}


def build(key):
    cfg = SUBJECTS[key]
    if cfg["fmt"] == "table":
        domains = parse_index(os.path.join(RAW, cfg["index"]))
        cs = parse_content_system(os.path.join(RAW, cfg["cs"]))
    elif cfg["fmt"] == "list3":
        domains = parse_index_list3(os.path.join(RAW, cfg["index"]), cfg["pages"])
        cs = parse_content_system(os.path.join(RAW, cfg["cs"]))
    elif cfg["fmt"] == "list4":
        domains = parse_index_list4(os.path.join(RAW, cfg["index"]), cfg["pages"])
        cs = parse_content_system(os.path.join(RAW, cfg["cs"]))
    elif cfg["fmt"] == "list2":
        domains = parse_index_list2(os.path.join(RAW, cfg["index"]), cfg["pages"])
        cs = parse_content_system(os.path.join(RAW, cfg["cs"]))
    else:
        domains = parse_index_list(os.path.join(RAW, cfg["index"]), cfg["section"])
        cs = parse_content_system(os.path.join(RAW, cfg["cs"]), cfg["section"])
    imap = cfg["idea_map"] or list(range(len(domains)))
    for d, k in zip(domains, imap):
        d["idea"] = cs["ideas"][k]
    curri = {
        "key": key,
        "subject": cfg["name"],
        "type": cfg["type"],
        "source": cfg["source"],
        "status_note": cfg["status"],
        "ideas": cs["ideas"],
        "knowledge": cs["knowledge"],
        "skills": cs["skills"],
        "values": cs["values"],
        "domains": domains,
    }
    sets = []
    for p in sorted(glob.glob(os.path.join(ROOT, "content", f"{key}_0*.yaml"))):
        sets.extend(qload.load(p))
    links = {"_domains": []}
    for p in sorted(glob.glob(os.path.join(ROOT, "content", f"{key}_links_*.yaml"))):
        part = qload.load(p)
        links["_domains"] += part.pop("_domains", [])
        links.update(part)
    order = [s["code"] for d in domains for s in d["standards"]]
    sets.sort(key=lambda s: order.index(s["code"]) if s["code"] in order else 99)
    merr = merge_links(sets, domains, links, cs["knowledge"])
    errs, warns = lint(sets, curri, cfg["banned"])
    errs = merr + errs
    nq = sum(len(s["questions"]) for s in sets)
    nf = sum(len(s.get("figures", [])) for s in sets)
    nr = sum(len([r for r in q.get("rebut", []) if r != "정답"]) for s in sets for q in s["questions"])
    print(f"== {cfg['name']} ({key})")
    print(f"그림 {nf}개 / 되묻기 {nr}개")
    print(f"성취기준 {len(order)}개 / 질문 세트 {len(sets)}개 / 질문 {nq}개 + 비계 {4*len(sets)}개 + 기초 질문 {len(sets)}개")
    for d in domains:
        print(f"  ({d['no']}) {d['name']}: 성취기준 {len(d['standards'])} 해설 {len(d['explanations'])} 고려 {len(d['considerations'])} 용어 {len(d['terms'])}")
    for e in errs:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, f"{key}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"curriculum": curri, "sets": sets}, f, ensure_ascii=False, separators=(",", ":"))
    print("written", os.path.getsize(out), "bytes")
    return len(errs)


def main():
    keys = sys.argv[1:] or [k for k in SUBJECTS if glob.glob(os.path.join(ROOT, "content", f"{k}_0*.yaml"))]
    return 1 if sum(build(k) for k in keys) else 0


if __name__ == "__main__":
    sys.exit(main())
