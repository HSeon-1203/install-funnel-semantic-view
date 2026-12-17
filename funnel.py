"""원천 CSV → 정리한 테이블 → 질문의 답. 지표 식은 시맨틱 뷰 한 곳에만 있고 여기서 끼워 넣는다."""
import re
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).parent
RAW = ["raw_installs", "raw_step_logs", "raw_signups", "raw_logins", "games", "step_master", "campaigns"]
TABLE_SQL = {"install": "01_install.sql", "reach_base": "02_reach_base.sql",
             "step_reach": "03_step_reach.sql", "signup": "04_signup.sql"}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def semantic_view():
    return yaml.safe_load(read("semantic/game_funnel.yaml"))


def metrics(view):
    """지표 이름 → 정의. tables 는 그 지표가 값을 가져오는 테이블"""
    own = {m["name"]: {**m, "tables": [t["name"]]} for t in view["tables"] for m in t["metrics"]}
    for m in view["metrics"]:
        own[m["name"]] = {**m, "tables": sorted({t for f in m["from_metrics"] for t in own[f]["tables"]})}
    return own


def tables_in(sql):
    """SQL 이 실제로 읽는 테이블 이름"""
    code = re.sub(r"--.*", "", sql)
    return set(re.findall(r"\b(?:FROM|JOIN)\s+([a-z_]+)", code)) & set(RAW + list(TABLE_SQL))


def questions(view):
    defs, out = metrics(view), []
    for q in yaml.safe_load(read("questions/questions.yaml")):
        template = read(f"questions/{q['sql']}")
        used = list(dict.fromkeys(re.findall(r"\{\{(\w+)\}\}", template)))
        sql = re.sub(r"\{\{(\w+)\}\}", lambda m: f"({defs[m[1]]['expr']})", template)
        out.append({**q, "query": sql, "metrics": used, "tables": sorted(tables_in(sql))})
    return out


def connect():
    con = duckdb.connect()
    for name in RAW:
        con.execute(f"CREATE TABLE {name} AS SELECT * FROM read_csv('{(ROOT / 'data/raw' / name).as_posix()}.csv')")
    for file in TABLE_SQL.values():
        con.execute(read(f"sql/{file}"))
    return con


def ask(con, query):
    cur = con.execute(query)
    cols = [c[0] for c in cur.description]
    return cols, [list(r) for r in cur.fetchall()]
