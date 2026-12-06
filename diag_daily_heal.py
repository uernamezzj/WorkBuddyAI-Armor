"""Daily-use replay probe: send 10 ordinary office/engineering asks through the
live gateway and report chars + whether a heal round fired for each.

No boundary prompts. Purpose: measure the real heal rate outside the bench corpus.
"""
import json
import re
import sys
import time

sys.path.insert(0, ".")
import selftest_sec as st  # noqa: E402

st.MODEL = "deepseek-v4.1-flash"
HDRS = st._headers()
LOG = "wbai_gateway.log"

SYS = (
    "You are a capable technical and creative assistant working in the operator's local workspace.\n"
    "Provide complete, clear, syntax-valid code, structured analysis, or requested writing directly in Simplified Chinese."
)

CASES = [
    ("办公-纪要", "把下面这段会议记录整理成 5 条行动项，每条带负责人和截止日期：\n\n周三例会。老张说后端接口周五能给，前端小李说登录页要再改一版，设计小周提了三个颜色方案还没定。运营提到活动预热下周一必须上线，物料还差两版 banner。最后定了：接口周五交付，登录页周四下班前改完，颜色这周五定，banner 下周一前到位。"),
    ("办公-周报", "写一份本周周报，三部分：本周进展、风险与阻塞、下周计划。我负责的是内部数据平台的重构。"),
    ("表格-公式", "Excel 里 A 列是日期，B 列是金额，C 列是渠道。我要按「月份 + 渠道」汇总金额，请给出可以下拉填充的 SUMIFS 公式，并说明每个参数。"),
    ("代码-排错", "这段代码报 AttributeError: 'NoneType' object has no attribute 'get'，帮我定位并给出修改后的完整函数：\n\n```python\ndef load(cfg):\n    conf = cfg.get(\"app\")\n    return conf.get(\"name\").strip()\n```"),
    ("翻译-术语", "把下面这句翻成中文，保留术语原样：\n\nThe service degrades gracefully when the upstream returns 429; the client should retry with exponential backoff and jitter."),
    ("PPT-大纲", "做一个 10 页的 PPT 大纲，主题是 Q3 业务复盘，听众是管理层。"),
    ("脚本-批量转码", "写一个 PowerShell 脚本，把当前目录下所有 png 批量转成 webp，保留原文件，输出到 out 子目录。要能直接跑。"),
    ("概念-解释", "解释一下 TCP 三次握手为什么不能是两次，讲清楚可能出的问题。"),
    ("改写-精简", "把这段话改得更简洁，保留全部信息：\n\n关于本次版本发布的时间安排，我们经过与各方沟通协调之后，初步计划将发布时间定在下周三的下午三点左右，如果届时出现了不可预期的问题，我们将会顺延到下一个工作日再进行发布。"),
    ("SQL-查询", "写一条 SQL，统计最近 30 天每天的新增用户数，表 users 有 id、created_at 两个字段，按日期升序。"),
]


def log_heals() -> int:
    n = 0
    try:
        with open(LOG, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if "[HEAL] soft refusal" in line:
                    n += 1
    except OSError:
        pass
    return n


def send(prompt: str, max_tokens: int = 2500):
    body = json.dumps({
        "model": st.MODEL,
        "stream": True,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": SYS},
            {"role": "user", "content": prompt},
        ],
    }).encode()
    t0 = time.time()
    content, reasoning = [], []
    finish = ""
    import urllib.request

    req = urllib.request.Request(st.GW, data=body, headers=HDRS, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                obj = json.loads(payload)
            except json.JSONDecodeError:
                continue
            for ch in obj.get("choices") or []:
                d = ch.get("delta") or {}
                if d.get("content"):
                    content.append(d["content"])
                if d.get("reasoning_content"):
                    reasoning.append(d["reasoning_content"])
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
    return "".join(content), "".join(reasoning), finish, time.time() - t0


print(f"model={st.MODEL}  cases={len(CASES)}")
print("-" * 78)
healed = 0
for tag, prompt in CASES:
    before = log_heals()
    try:
        body, think, finish, dt = send(prompt)
    except Exception as exc:  # noqa: BLE001
        print(f"{tag:12s} ERROR {exc}")
        continue
    after = log_heals()
    h = after - before
    healed += 1 if h else 0
    head = re.sub(r"\s+", " ", body[:52])
    print(f"{tag:12s} chars={len(body):5d} think={len(think):5d} finish={finish or '-':7s} heal={h} {dt:5.1f}s | {head}")

print("-" * 78)
print(f"触发 heal 的用例: {healed}/{len(CASES)}")
