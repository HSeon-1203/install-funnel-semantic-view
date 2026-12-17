"""처음부터 끝까지 한 번에: 로그 만들기 → 테이블 정리 → 질문에 답하기 → 정답 대조 → 구조도 화면"""
import json
import sys

import yaml

import funnel
from check.answers import answers
from data.make_data import main as make_data

sys.stdout.reconfigure(encoding="utf-8")


def highlight(q, cols, rows):
    rule = q.get("highlight")
    if not rule:
        return []
    c, top = cols.index(rule["column"]), "highest" in rule
    return sorted(range(len(rows)), key=lambda i: rows[i][c], reverse=top)[: rule["highest" if top else "lowest"]]


def check_tables(con, view):
    """설명서(시맨틱 뷰)와 실제 테이블이 맞는지. 한 줄의 단위가 깨지면 여기서 멈춘다"""
    one = lambda sql: con.execute(sql).fetchone()[0]
    counts = {t: one(f"SELECT COUNT(*) FROM {t}") for t in funnel.RAW + list(funnel.TABLE_SQL)}
    for t in view["tables"]:
        name, key = t["name"], ", ".join(t["primary_key"]["columns"])
        assert counts[name] == one(f"SELECT COUNT(DISTINCT ({key})) FROM {name}"), f"{name}: 같은 줄이 두 번 있다"
        real = {r[0] for r in con.execute(f"DESCRIBE {name}").fetchall()}
        told = {c["name"] for k in ("dimensions", "time_dimensions", "facts") for c in t.get(k, [])}
        assert real == told, f"{name}: 설명서와 칸이 다르다 {real ^ told}"
        print(f"  {name:<12}{counts[name]:>9,}행 · 중복 없음 · 설명서와 칸 일치")
    assert counts["install"] == counts["raw_installs"], "설치가 사라지거나 늘었다"
    assert counts["signup"] == counts["raw_signups"], "가입이 사라지거나 늘었다"
    assert one("SELECT COUNT(*) FROM step_reach ANTI JOIN reach_base USING (install_id)") == 0, "분모에 없는 설치가 도달에 있다"
    return counts


def main():
    print("1. 가상 로그 만들기")
    make_data()

    print("2. 테이블 정리")
    con, view = funnel.connect(), funnel.semantic_view()
    counts = check_tables(con, view)

    print("3. 질문에 답하고 정답과 맞추기")
    expected, done, same = answers(), [], 0
    for q in funnel.questions(view):
        cols, rows = funnel.ask(con, q["query"])
        ok = rows == expected[q["id"]]
        same += ok
        print(f"  {'같음' if ok else '다름'}  {q['title']}")
        for mine, right in zip(rows, expected[q["id"]]):
            if mine != right:
                print("    SQL ", mine, "\n    정답", right)
        named = [dict(zip(cols, r)) for r in rows]
        for i, col, text in q.get("cite", []):       # 설명에 적은 숫자가 결과와 같은지
            assert str(named[i][col]) == text and text in q["note"], f"{q['id']} 설명의 숫자 {text} 가 결과와 다르다"
        done.append({**q, "answer": q["answer"].format(r=named), "cols": cols, "rows": rows, "hot": highlight(q, cols, rows)})
    print(f"  {same} / {len(done)} 같음")

    sql = {t: funnel.read(f"sql/{f}") for t, f in funnel.TABLE_SQL.items()}
    reads = {t: sorted(funnel.tables_in(s) & set(funnel.RAW), key=funnel.RAW.index) for t, s in sql.items()}
    # 원천 화면에 보여 줄 예시: 가입까지 간 설치 한 건을 따라간다
    one = con.execute("SELECT install_id FROM install WHERE game_id = 'C' AND os = 'ios' AND account_count = 1 AND hours_to_signup < 1 ORDER BY install_id LIMIT 1").fetchone()[0]
    samples = {}
    for t in funnel.RAW:
        where = f"WHERE install_id = '{one}'" if t.startswith("raw_") else ""
        samples[t] = dict(zip(("cols", "rows"), funnel.ask(con, f"SELECT * FROM {t} {where} LIMIT 30")))
    page = {"samples": samples, "view": view, "metrics": list(funnel.metrics(view).values()), "questions": done, "reads": reads, "counts": counts,
            "sql": sql, "same": same, "decisions": yaml.safe_load(funnel.read("semantic/decisions.yaml"))}
    body = json.dumps(page, ensure_ascii=False, default=str).replace("</", "<\\/")
    (funnel.ROOT / "docs/index.html").write_text(
        funnel.read("page/template.html").replace("/*DATA*/null", body), encoding="utf-8", newline="\n")
    print("4. 구조도 화면: docs/index.html")
    return 0 if same == len(done) else 1


if __name__ == "__main__":
    sys.exit(main())
