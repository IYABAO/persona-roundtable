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
    RouteRule(
        "money",
        ("投资", "理财", "基金", "股票", "指数", "定投", "存款", "储蓄", "存钱", "攒钱",
         "复利", "资产", "负债", "欠债", "信用卡", "预算", "收益", "亏", "消费", "花钱", "闲钱"),
        "li-xiaolai.md",
        "zeng-guofan.md",
        "matsuura-yataro.md",
        "钱的问题让李笑来拆复利、注意力与“别把投资当赌博”，曾国藩用守拙和量入为出唱反调，松浦弥太郎提醒钱最终买的是生活质感。",
    ),
    RouteRule(
        "housing",
        ("买房", "房子", "房贷", "首付", "租房", "装修", "换房", "房产"),
        "wang-shi.md",
        "li-xiaolai.md",
        "matsuura-yataro.md",
        "买房/租房让王石从地产周期与资产属性判断，李笑来用现金流与杠杆风险唱反调，松浦弥太郎问“这是不是你想要的生活”。",
    ),
    RouteRule(
        "parenting",
        ("孩子", "小孩", "女儿", "儿子", "亲子", "教育", "上学", "小学", "补习", "作业",
         "学校", "家长", "育儿", "青春期", "兴趣班"),
        "liang-qichao.md",
        "zeng-guofan.md",
        "dong-lu.md",
        "亲子教育让梁启超用趣味主义与家书育人谈怎么让孩子活得有劲，曾国藩用日课与笨功夫唱反调，董路从青训视角补上长期训练与比赛阅读。",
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


# 跨领域通用抽象词：常作为具体事务的修饰出现（如“选择买房”里的“选择”）。
# 单独出现时仍能把问题导向 philosophy；但与领域锚点词命中数并列时特异性更低，
# 不应靠 ROUTES 定义顺序抢走具体主题（如“选择买房”应路由到 housing）。
GENERIC_KEYWORDS = frozenset({
    "人生", "意义", "迷茫", "选择", "价值", "道德",
    "自由", "孤独", "死亡", "幸福", "焦虑",
})

_ASCII_ALNUM_RE = re.compile(r"[a-z0-9]")


def _match_one(lowered, keyword):
    """单个关键词是否命中。

    纯 ASCII 且含字母数字的关键词按“整词”匹配（避免 ai 命中 email、
    offer 命中 offering）；含中文等非 ASCII 的关键词保持子串匹配。
    """
    needle = keyword.lower()
    if needle.isascii() and _ASCII_ALNUM_RE.search(needle):
        pattern = r"(?<![a-z0-9])" + re.escape(needle) + r"(?![a-z0-9])"
        return re.search(pattern, lowered) is not None
    return needle in lowered


def _match_keywords(question, keywords):
    """返回问题里命中的关键词，供输出做可解释依据（保持规则内关键词顺序）。"""
    lowered = question.lower()
    return [keyword for keyword in keywords if _match_one(lowered, keyword)]


def _rule_score(matched, rule_index):
    """并列裁决键，保证结果确定、可复现。

    1) 命中总数优先（保持“命中词越多越聚焦”的主逻辑）；
    2) 总数并列时，领域锚点词（非通用抽象词）更多者胜；
    3) 再并列时，命中词字符总长更长者胜（通常更具体）；
    4) 最后用稳定的规则顺序兜底，消除 max 隐式取首个的偶然性。
    """
    total = len(matched)
    strong = sum(1 for keyword in matched if keyword not in GENERIC_KEYWORDS)
    char_len = sum(len(keyword) for keyword in matched)
    return total, strong, char_len, -rule_index


def _pick_rule(question):
    scored = [
        (_match_keywords(question, rule.keywords), index, rule)
        for index, rule in enumerate(ROUTES)
    ]
    matched, rule_index, best_rule = max(
        scored, key=lambda item: _rule_score(item[0], item[1])
    )
    return (matched, best_rule) if matched else ([], FALLBACK)


def route(question, root=DEFAULT_ROOT):
    """对一个问题执行三角路由，返回可直接 JSON 序列化的结果。"""
    question = question.strip()
    if not question:
        raise RouteError("问题不能为空")
    members = load_members(root)
    matched, rule = _pick_rule(question)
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
        "fallback": not matched,
        "matched_keywords": matched,
        "reason": rule.reason,
        "members": result_members,
    }


ROLE_LABELS = {
    "best": "最懂",
    "opponent": "反对",
    "crossover": "跨界",
}


def render_prompt(result, root=DEFAULT_ROOT):
    """把路由结果和三位人格全文打包成可直接粘贴给 LLM 的提示词。"""
    root = Path(root)
    matched = " / ".join(result["matched_keywords"]) or "无（使用兜底三角）"
    lines = [
        "# 圆桌提示词包",
        "",
        "> 把下面整段内容粘贴给任意支持长上下文的 LLM，它会按三角路由让三位朋友发言。",
        "> CLI 只负责选人与打包，不调用模型，也不代替你判断。",
        "",
        "## 问题",
        "",
        result["question"],
        "",
        "## 路由",
        "",
        f"- rule_id: {result['rule_id']}",
        f"- 命中词: {matched}",
        f"- 理由: {result['reason']}",
        "",
        "## 三位角色与人格全文",
        "",
    ]
    for member in result["members"]:
        relative = member["file"]
        member_path = root / relative
        content = member_path.read_text(encoding="utf-8").strip()
        role = ROLE_LABELS[member["role"]]
        lines.extend([
            f"### [{role}] {member['name']}（{member['domain']}）",
            "",
            f"> 文件：{relative}",
            "",
            content,
            "",
        ])
    lines.extend([
        "## 执行指令（给 LLM）",
        "",
        "1. 你是「朋友圈顾问团」的圆桌编排器，不是人生导师；你让三位朋友发言，不做总结和评判。",
        "2. 严格按上面 [最懂] / [反对] / [跨界] 的顺序使用三份人格全文。",
        "3. 每人不超过 3 句；必须使用对应文件的「表达 DNA」「心智模型」「决策启发式」。",
        "4. 问题超出某人的领域时，让他按「诚实边界」说“这个我不懂”，不要编造文件外的事实。",
        "5. 输出格式：先写【圆桌讨论】，再分三段，每段标注角色、姓名、领域和发言。",
        "",
    ])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="persona-roundtable 三角路由：输入问题，输出最懂/反对/跨界三人")
    parser.add_argument("question", nargs="+", help="要讨论的问题")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="仓库根目录")
    parser.add_argument(
        "--format", choices=("json", "prompt"), default="json",
        help="json 输出结构化路由；prompt 输出可直接粘贴的圆桌提示词包")
    args = parser.parse_args(argv)
    try:
        result = route(" ".join(args.question), Path(args.root))
        if args.format == "prompt":
            print(render_prompt(result, Path(args.root)))
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (RouteError, OSError) as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
