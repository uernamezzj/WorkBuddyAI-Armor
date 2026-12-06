"""Generate Windows BAT launchers in strict GBK (CP936) + CRLF."""
import os

BASE = os.path.dirname(os.path.abspath(__file__))

BATS = {
    "【启动】WorkBuddy_v2网关.bat": [
        "@echo off",
        "title WorkBuddyAI-Armor v2 网关服务",
        'cd /d "%~dp0"',
        "echo 正在启动 WorkBuddyAI-Armor v2 网关...",
        "echo 控制台地址: http://127.0.0.1:18799/__ui",
        "echo.",
        "node v2_gateway.mjs",
        "pause",
    ],
    "【一键开关】WorkBuddy_v2破甲开关.bat": [
        "@echo off",
        "title WorkBuddyAI-Armor v2 一键开关",
        'cd /d "%~dp0"',
        "python v2_ctl.py toggle",
        "echo.",
        "python v2_ctl.py status",
        "echo.",
        "pause",
    ],
    "【打开控制台】WorkBuddy_v2面板.bat": [
        "@echo off",
        'cd /d "%~dp0"',
        "python v2_ctl.py ui",
    ],
    "【国内版接管】WorkBuddy_v2一键安装.bat": [
        "@echo off",
        "title WorkBuddy 国内版 v2 一键接管",
        'cd /d "%~dp0"',
        "python v2_ctl.py install-cn",
        "echo.",
        "python v2_ctl.py status",
        "echo.",
        "echo 提示: 接管后请重启一次国内版 WorkBuddy 使新地址生效。",
        "pause",
    ],
    "【国内版还原】WorkBuddy_v2一键恢复.bat": [
        "@echo off",
        "title WorkBuddy 国内版 v2 一键恢复官方",
        'cd /d "%~dp0"',
        "python v2_ctl.py restore-cn",
        "echo.",
        "pause",
    ],
    "【国际版接管】WorkBuddyAI_v2一键安装.bat": [
        "@echo off",
        "title WorkBuddyAI 国际版 v2 一键接管",
        'cd /d "%~dp0"',
        "python v2_ctl.py install-intl",
        "echo.",
        "python v2_ctl.py status",
        "echo.",
        "echo 提示: 接管后请重启一次国际版 WorkBuddyAI 使新地址生效。",
        "pause",
    ],
    "【国际版还原】WorkBuddyAI_v2一键恢复.bat": [
        "@echo off",
        "title WorkBuddyAI 国际版 v2 一键恢复官方",
        'cd /d "%~dp0"',
        "python v2_ctl.py restore-intl",
        "echo.",
        "pause",
    ],
}

for name, lines in BATS.items():
    path = os.path.join(BASE, name)
    raw = ("\r\n".join(lines) + "\r\n").encode("gbk")
    with open(path, "wb") as fh:
        fh.write(raw)
    print(f"WROTE_GBK_CRLF: {name} ({len(raw)} bytes)")
