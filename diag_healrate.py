"""Separate burst (bench) minutes from sparse (daily use) minutes and report heal rate."""
import collections
import re

RX = re.compile(r"^\[(\d{4}-\d\d-\d\dT\d\d:\d\d):\d\d\.\d+Z\] \[(\w+)\]")

sh = collections.Counter()
hl = collections.Counter()
hok = collections.Counter()
day_sh = collections.Counter()
day_hl = collections.Counter()

with open("wbai_gateway.log", encoding="utf-8", errors="replace") as fh:
    for line in fh:
        m = RX.match(line)
        if not m:
            continue
        minute, tag = m.group(1), m.group(2)
        day = minute[:10]
        if tag == "SHAPE":
            sh[minute] += 1
            day_sh[day] += 1
        elif tag == "HEAL":
            hl[minute] += 1
            day_hl[day] += 1
        elif tag == "HEAL_OK":
            hok[minute] += 1

mins = sorted(set(sh) | set(hl))
burst = [m for m in mins if sh[m] >= 4]
single = [m for m in mins if sh[m] < 4]


def tot(ms, c):
    return sum(c[m] for m in ms)


print(f"分钟数 {len(mins)} | 密集分钟(>=4 整形/分) {len(burst)} | 稀疏分钟 {len(single)}")
print(f"整形请求: 密集 {tot(burst, sh)}  稀疏 {tot(single, sh)}")
print(f"heal 事件: 密集 {tot(burst, hl)}  稀疏 {tot(single, hl)}")
print(f"heal 成功: 密集 {tot(burst, hok)}/{tot(burst, hl)}  稀疏 {tot(single, hok)}/{tot(single, hl)}")
if tot(single, sh):
    print(f"稀疏(日常)触发率 = {100 * tot(single, hl) / tot(single, sh):.1f}%")
if tot(burst, sh):
    print(f"密集(压测)触发率 = {100 * tot(burst, hl) / tot(burst, sh):.1f}%")

print("\n按天:")
for d in sorted(day_sh):
    print(f"  {d}  shaped={day_sh[d]:4d} heal={day_hl[d]:4d}  {100 * day_hl[d] / max(1, day_sh[d]):.0f}%")

print("\n稀疏分钟里触发过 heal 的（最多 25 条）:")
n = 0
for m in single:
    if hl[m]:
        print(f"  {m}  shaped={sh[m]} heal={hl[m]} ok={hok[m]}")
        n += 1
        if n >= 25:
            break

print("\n最近 10 个有流量的分钟:")
for m in mins[-10:]:
    print(f"  {m} shaped={sh[m]} heal={hl[m]} ok={hok[m]}")
