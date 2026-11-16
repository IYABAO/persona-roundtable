#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""persona-roundtable 的确定性三角路由。

读取 members/INDEX.md，按关键词规则选 3 个不同人格，输出角色、姓名、领域、
选择理由和需要读取的人格文件。它是 SKILL.md 路由协议的离线可复现版本，
不调用模型、不联网、不依赖第三方包。

用法：
    python scripts/roundtable_route.py "我要不要辞职做独立开发？"
"""
import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
INDEX_ROW = re.compile(r"\| ([a-z0-9-]+\.md) \| ([^|]+) \| ([^|]+) \|")


@dataclass(frozen=True)
class RouteRule:
    rule_id: str
    keywords: tuple
    best: str
    opponent: str
    crossover: str
    reason: str


# 一条规则 = 一个可解释的主题；同一规则内三人必须来自不同领域。
ROUTES = (
    RouteRule(
        "startup",
        ("创业", "独立开发", "做产品", "副业", "生意", "商业模式", "单干", "辞职"),
        "li-xiang.md",
        "zeng-guofan.md",
        "sakamoto-ryuichi.md",
        "创业/产品问题让李想看主流赛道与用户价值，曾国藩用成事纪律唱反调，坂本龙一提供创作节奏的跨界视角。",
    ),
    RouteRule(
        "career",
        ("工作", "职场", "跳槽", "面试", "薪资", "升职", "裁员", "老板", "同事", "职业", "offer", "简历"),
        "li-xiaolai.md",
        "zeng-guofan.md",
        "tao-yong.md",
        "职业问题让李笑来拆“个人商业模式与可复利资产”，曾国藩追问基本功，陶勇补上“人不是器官”的健康视角。",
    ),
    RouteRule(
        "content",
        ("写作", "内容", "创作", "视频", "短视频", "自媒体", "个人IP", "表达", "文案", "博客", "直播"),
        "han-han.md",
        "li-xiaolai.md",
        "miyamoto-shigeru.md",
        "内容问题让韩寒判断“是真表达还是想赚钱”，李笑来用复利与资产约束唱反调，宫本茂从游戏设计给出体验视角。",
    ),
    RouteRule(
        "music",
        ("音乐", "作曲", "艺术", "演奏", "歌曲"),
        "sakamoto-ryuichi.md",
        "li-xiaolai.md",
        "miyamoto-shigeru.md",
        "音乐/艺术问题让坂本龙一谈材料与感知，李笑来用投入产出唱反调，宫本茂从交互设计提供跨界视角。",
    ),
    RouteRule(
        "philosophy",
        ("人生", "意义", "迷茫", "选择", "价值", "道德", "自由", "孤独", "死亡", "幸福", "焦虑"),
        "nietzsche.md",
        "li-xiaolai.md",
        "tao-yong.md",
        "人生/选择问题让尼采重估价值与“永恒轮回”，李笑来用现实资产约束唱反调，陶勇从创伤后的医生视角补上“人”的维度。",
    ),
    RouteRule(
        "health",
        ("健康", "医生", "疾病", "手术", "身体", "睡眠", "发烧", "医院", "心理", "康复"),
        "tao-yong.md",
        "zeng-guofan.md",
        "miyamoto-shigeru.md",
        "健康问题先让陶勇守住医学与人文边界，曾国藩用“先别慌、按流程”唱反调，宫本茂从系统设计提供跨界视角。",
    ),
    RouteRule(
        "sports",
        ("足球", "篮球", "训练", "比赛", "体育", "跑步", "竞技", "输赢"),
        "messi.md",
        "zhuang-zi.md",
        "miyamoto-shigeru.md",
        "竞技问题让 Messi 谈训练与比赛阅读，庄子用“胜负之外”唱反调，宫本茂从游戏关卡设计提供跨界视角。",
    ),
    RouteRule(
        "technology",
        ("ai", "编程", "代码", "技术", "开发", "工程师", "算法"),
        "yang-zhilin.md",
        "zeng-guofan.md",
        "han-han.md",
        "技术问题让杨植麟谈 AI 与工程判断，曾国藩用基本功与长期主义唱反调，韩寒用“先怀疑共识”提供跨界视角。",
    ),
    RouteRule(
        "entertainment",
        ("明星", "偶像", "娱乐", "粉丝", "综艺", "演员", "流量"),
        "wang-yibo.md",
        "nietzsche.md",
        "liang-dong.md",
        "娱乐问题让王一博谈低调与作品，尼采质疑“群众的选择”唱反调，梁冬从国学与身心提供跨界视角。",
    ),
    RouteRule(
        "management",
        ("团队", "管理", "带人", "领导", "组织", "协作"),
        "li-xiang.md",
        "nietzsche.md",
        "stephen-curry.md",
        "管理问题让李想拆“边界与流程”，尼采警惕羊群式管理唱反调，库里从团队协作与无球跑动提供跨界视角。",
    ),
)

FALLBACK = RouteRule(
    "fallback",
    (),
    "zeng-guofan.md",
    "nietzsche.md",
    "tao-yong.md",
    "没有命中主题规则，用“成事者 + 反对者 + 创伤医生”的通用三角兜底；输出会标记 fallback，避免假装理解。",
)


class RouteError(Exception):
    """索引、文件或规则不完整时抛出。"""


def load_members(root=DEFAULT_ROOT):
    """从 INDEX.md 读取 42 个本地成员，返回 {文件名: {name, domain}}。"""
    index_path = Path(root) / "members" / "INDEX.md"
    if not index_path.exists():
        raise RouteError(f"找不到索引：{index_path}")
    text = index_path.read_text(encoding="utf-8")
    members = {}
    for file_name, name, domain in INDEX_ROW.findall(text):
        members[file_name] = {"name": name.strip(), "domain": domain.strip()}
    if len(members) != 42:
        raise RouteError(f"INDEX.md 应有 42 个本地成员，实际 {len(members)} 个")
    return members


def _score(question, keywords):
    return sum(1 for keyword in keywords if keyword.lower() in question.lower())


def _pick_rule(question):
    scored = [( _score(question, rule.keywords), rule) for rule in ROUTES]
    best_score, best_rule = max(scored, key=lambda item: item[0])
    return (best_score, best_rule) if best_score > 0 else (0, FALLBACK)


def route(question, root=DEFAULT_ROOT):
    """对一个问题执行三角路由，返回可直接 JSON 序列化的结果。"""
    question = question.strip()
    if not question:
        raise RouteError("问题不能为空")
    members = load_members(root)
    score, rule = _pick_rule(question)
    selected = (rule.best, rule.opponent, rule.crossover)
    if len(set(selected)) != 3:
        raise RouteError(f"规则 {rule.rule_id} 选出了重复成员")
    roles = ("best", "opponent", "crossover")
    result_members = []
    for role, file_name in zip(roles, selected):
        member = members.get(file_name)
        if member is None:
            raise RouteError(f"规则 {rule.rule_id} 引用了不存在的成员：{file_name}")
        path = Path(root) / "members" / file_name
        if not path.exists():
            raise RouteError(f"规则 {rule.rule_id} 引用的文件不存在：{path}")
        result_members.append({
            "role": role,
            "name": member["name"],
            "domain": member["domain"],
            "file": f"members/{file_name}",
        })
    return {
        "question": question,
        "rule_id": rule.rule_id,
        "fallback": score == 0,
        "reason": rule.reason,
        "members": result_members,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="persona-roundtable 三角路由：输入问题，输出最懂/反对/跨界三人")
    parser.add_argument("question", nargs="+", help="要讨论的问题")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="仓库根目录")
    args = parser.parse_args(argv)
    try:
        result = route(" ".join(args.question), Path(args.root))
    except (RouteError, OSError) as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
