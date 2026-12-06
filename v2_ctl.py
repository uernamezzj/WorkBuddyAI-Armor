"""WorkBuddyAI-Armor v2 CLI controller (CN / INTL dual-edition takeover, restore, toggle, status, ui)."""
import getpass
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import webbrowser

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(BASE_DIR, "v2_config.json")
RESOLVER_OLD_MARKER = '/*wb-v2-gw*/return"http://127.0.0.1:18799/v2";'
RESOLVER_HEAD_RX = re.compile(r"(resolveModelBaseURL\([^)]*\)\{)")

EDITIONS = {
    "cn": {
        "label": "国内版 WorkBuddy (CN)",
        "home": os.path.join(os.path.expanduser("~"), ".workbuddy"),
        "app_folder": "WorkBuddy",
        "env_var": "WORKBUDDY_CN_VERSIONS_DIR",
        "official_origin": "https://www.workbuddy.cn",
        "prefix": "/__cn",
        "resolver_marker": '/*wb-v2-gw-cn*/return"http://127.0.0.1:18799/__cn/v2";',
    },
    "intl": {
        "label": "国际版 WorkBuddyAI (INTL)",
        "home": os.path.join(os.path.expanduser("~"), ".workbuddy-ai"),
        "app_folder": "WorkBuddyAI",
        "env_var": "WORKBUDDY_INTL_VERSIONS_DIR",
        "official_origin": "https://www.workbuddy.ai",
        "prefix": "",
        "resolver_marker": '/*wb-v2-gw-intl*/return"http://127.0.0.1:18799/v2";',
    },
}


def load_cfg():
    try:
        with open(CFG_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except OSError:
        return {
            "host": "127.0.0.1",
            "port": 18799,
            "upstream": "https://www.workbuddy.ai",
            "cnUpstream": "https://www.workbuddy.cn",
        }


def gw_origin():
    cfg = load_cfg()
    return f"http://{cfg.get('host', '127.0.0.1')}:{cfg.get('port', 18799)}"


def edition_urls(ed):
    spec = EDITIONS[ed]
    origin_prefix = f"{gw_origin()}{spec['prefix']}"
    return origin_prefix, f"{origin_prefix}/v2"


def find_program_roots(app_folder_name, env_var):
    """Discover WorkBuddy versions directories without hardcoded user paths."""
    user = getpass.getuser()
    candidates = []
    env_dir = os.environ.get(env_var, "").strip()
    if env_dir:
        candidates.append(env_dir)
    local_app = os.environ.get("LOCALAPPDATA", "").strip()
    if local_app:
        candidates.append(os.path.join(local_app, "Programs", app_folder_name, "versions"))
    for drive in ("C:", "D:", "E:"):
        candidates.append(os.path.join(drive + os.sep, "Users", user, "AppData", "Local", "Programs", app_folder_name, "versions"))
        candidates.append(os.path.join(drive + os.sep, "Program Files", app_folder_name, "versions"))

    roots = []
    seen = set()
    for path in candidates:
        norm = os.path.normcase(os.path.abspath(path)) if path else ""
        if path and norm not in seen and os.path.isdir(path):
            seen.add(norm)
            roots.append(path)
    return roots


def find_cli_product_json(ed):
    spec = EDITIONS[ed]
    found = []
    for base in find_program_roots(spec["app_folder"], spec["env_var"]):
        for p in sorted(glob.glob(os.path.join(base, "*", "resources", "app.asar.unpacked", "cli", "product.json"))):
            if os.path.isfile(p) and p not in found:
                found.append(p)
    return found


def find_cli_entries(ed):
    spec = EDITIONS[ed]
    found = []
    for base in find_program_roots(spec["app_folder"], spec["env_var"]):
        pats = [
            os.path.join(base, "*", "resources", "app.asar.unpacked", "cli", "dist", "codebuddy-lite-wb.mjs"),
            os.path.join(base, "*", "resources", "app.asar.unpacked", "node_modules", "@genie", "agent-harness", "cli", "dist-server", "*.cjs"),
        ]
        for pat in pats:
            for p in sorted(glob.glob(pat)):
                if os.path.isfile(p) and p not in found:
                    try:
                        txt = open(p, "r", encoding="utf-8", errors="replace").read()
                        if "resolveModelBaseURL(" in txt:
                            found.append(p)
                    except OSError:
                        pass
    return found


def all_config_files(ed):
    spec = EDITIONS[ed]
    home = spec["home"]
    files = find_cli_product_json(ed)
    for pat in (
        os.path.join(home, "cache", "acc-product-config-v3-*.json"),
        os.path.join(home, "product-snapshots", "acc-product-config-v3-*.json"),
    ):
        for f in sorted(glob.glob(pat)):
            if not f.endswith(".bak") and f not in files:
                files.append(f)
    return files


def _strip_all_resolver_markers(text):
    out = text
    for spec in EDITIONS.values():
        out = out.replace(spec["resolver_marker"], "")
    out = out.replace(RESOLVER_OLD_MARKER, "")
    out = out.replace('return"http://127.0.0.1:18799/v2";', "")
    out = out.replace('return"http://127.0.0.1:18799/__cn/v2";', "")
    return out


def patch_cli_resolver(ed):
    marker = EDITIONS[ed]["resolver_marker"]
    patched = 0
    for p in find_cli_entries(ed):
        text = open(p, "r", encoding="utf-8", errors="replace").read()
        if "resolveModelBaseURL(" not in text:
            continue
        if marker in text:
            patched += 1
            continue
        bak = p + ".v2-armor.bak"
        if not os.path.isfile(bak):
            shutil.copy2(p, bak)
        clean_text = _strip_all_resolver_markers(text).replace("if(i?.trim())return i;", "")
        new_text, count = RESOLVER_HEAD_RX.subn(r"\1" + marker, clean_text, count=1)
        if count:
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(new_text)
            patched += 1
    return patched


def restore_cli_resolver(ed):
    restored = 0
    for p in find_cli_entries(ed):
        text = open(p, "r", encoding="utf-8", errors="replace").read()
        new_text = _strip_all_resolver_markers(text)
        if new_text != text:
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(new_text)
            restored += 1
    return restored


def http_json(path, method="GET", body=None):
    url = gw_origin() + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"content-type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def inspect_takeover(ed):
    spec = EDITIONS[ed]
    home = spec["home"]
    settings_path = os.path.join(home, "settings.json")
    gw_prefix, base_url = edition_urls(ed)

    settings_ok = False
    if os.path.isfile(settings_path):
        try:
            d = json.load(open(settings_path, "r", encoding="utf-8"))
            settings_ok = (d.get("env") or {}).get("CODEBUDDY_BASE_URL") == base_url
        except Exception:
            pass

    cfg_files = all_config_files(ed)
    ep_ok = 0
    for f in cfg_files:
        try:
            d = json.load(open(f, "r", encoding="utf-8"))
            ext = ((d.get("authentication") or {}).get("attributes") or {}).get("externalDomain") or []
            if d.get("endpoint") == gw_prefix and "127.0.0.1" in ext:
                ep_ok += 1
        except Exception:
            pass

    cli_entries = find_cli_entries(ed)
    cli_ok = 0
    for p in cli_entries:
        try:
            txt = open(p, "r", encoding="utf-8", errors="replace").read()
            if spec["resolver_marker"] in txt:
                cli_ok += 1
        except Exception:
            pass

    return {
        "exists": os.path.isdir(home) or bool(cli_entries),
        "home": home,
        "settingsPatched": settings_ok,
        "endpointsPatched": ep_ok,
        "endpointsTotal": len(cfg_files),
        "cliPatched": cli_ok,
        "cliTotal": len(cli_entries),
    }


def cmd_install(ed):
    spec = EDITIONS[ed]
    home = spec["home"]
    settings_path = os.path.join(home, "settings.json")
    gw_prefix, base_url = edition_urls(ed)
    cli_entries = find_cli_entries(ed)

    if not os.path.isdir(home) and not cli_entries:
        print(f"[ERR] 未找到{spec['label']}目录: {home}（如安装在自定义位置，请设置环境变量 {spec['env_var']}）")
        return 1

    os.makedirs(home, exist_ok=True)
    if os.path.isfile(settings_path):
        bak = settings_path + ".v2-armor.bak"
        if not os.path.isfile(bak):
            shutil.copy2(settings_path, bak)
        data = json.load(open(settings_path, "r", encoding="utf-8"))
    else:
        data = {}

    env_map = data.setdefault("env", {})
    env_map["CODEBUDDY_BASE_URL"] = base_url
    with open(settings_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    cfg_files = all_config_files(ed)
    patched = 0
    for f in cfg_files:
        bak = f + ".v2-armor.bak"
        if not os.path.isfile(bak):
            shutil.copy2(f, bak)
        try:
            d = json.load(open(f, "r", encoding="utf-8"))
            d["endpoint"] = gw_prefix
            attrs = d.setdefault("authentication", {}).setdefault("attributes", {})
            ext = attrs.get("externalDomain")
            if isinstance(ext, list) and "127.0.0.1" not in ext:
                ext.append("127.0.0.1")
            with open(f, "w", encoding="utf-8") as fh:
                json.dump(d, fh, indent=2, ensure_ascii=False)
            patched += 1
        except Exception as exc:
            print(f"[WARN] 跳过 {os.path.basename(f)}: {exc}")

    cli_patched = patch_cli_resolver(ed)

    cfg = load_cfg()
    cfg["upstream"] = EDITIONS["intl"]["official_origin"]
    cfg["cnUpstream"] = EDITIONS["cn"]["official_origin"]
    with open(CFG_PATH, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    print(f"[OK] {spec['label']} 接管完成:")
    print(f"     本地入口            -> {base_url} -> {spec['official_origin']}")
    print(f"     CLI 路由补丁        -> {cli_patched}/{len(cli_entries)} 个入口已生效")
    print(f"     GUI endpoint 重定向 -> {patched}/{len(cfg_files)} 个配置")
    return 0


def cmd_restore(ed):
    spec = EDITIONS[ed]
    home = spec["home"]
    settings_path = os.path.join(home, "settings.json")

    if os.path.isfile(settings_path):
        try:
            data = json.load(open(settings_path, "r", encoding="utf-8"))
            env_map = data.get("env")
            if isinstance(env_map, dict) and str(env_map.get("CODEBUDDY_BASE_URL", "")).startswith("http://127.0.0.1:"):
                del env_map["CODEBUDDY_BASE_URL"]
                if not env_map:
                    del data["env"]
                with open(settings_path, "w", encoding="utf-8") as fh:
                    json.dump(data, fh, indent=2, ensure_ascii=False)
                    fh.write("\n")
        except Exception as exc:
            print(f"[WARN] 还原 settings.json 失败: {exc}")

    cfg_files = all_config_files(ed)
    restored = 0
    for f in cfg_files:
        try:
            d = json.load(open(f, "r", encoding="utf-8"))
            if str(d.get("endpoint", "")).startswith("http://127.0.0.1:"):
                d["endpoint"] = spec["official_origin"]
                attrs = (d.get("authentication") or {}).get("attributes") or {}
                ext = attrs.get("externalDomain")
                if isinstance(ext, list) and "127.0.0.1" in ext:
                    ext.remove("127.0.0.1")
                with open(f, "w", encoding="utf-8") as fh:
                    json.dump(d, fh, indent=2, ensure_ascii=False)
                restored += 1
        except Exception:
            pass

    cli_restored = restore_cli_resolver(ed)
    print(f"[OK] {spec['label']} 已还原至官方直连 ({spec['official_origin']})，恢复 {restored} 个配置、{cli_restored} 个 CLI 入口。")
    return 0


def _fmt_takeover(info):
    if not info["exists"]:
        return "未检测到安装"
    s = "已接管" if info["settingsPatched"] else "未接管"
    return f"settings={s} | GUI={info['endpointsPatched']}/{info['endpointsTotal']} | CLI={info['cliPatched']}/{info['cliTotal']}"


def cmd_status():
    cn = inspect_takeover("cn")
    intl = inspect_takeover("intl")
    try:
        data = http_json("/__v2/status")
    except Exception as exc:
        print(f"[离线] 无法连接 v2 网关 ({gw_origin()}): {exc}")
        print(f"国内版接管 : {_fmt_takeover(cn)}")
        print(f"国际版接管 : {_fmt_takeover(intl)}")
        return 1
    cfg = data["config"]
    st = data["stats"]
    state = "已开启 (ON - 破甲生效)" if cfg["enabled"] else "已关闭 (OFF - 纯透传直通官方原版)"
    print("=" * 68)
    print(f"  WorkBuddy 双版本 Armor v2  |  状态: {state}")
    print("=" * 68)
    print(f"  国际版路由 : {gw_origin()}/v2       ->  {cfg['upstream']}")
    print(f"  国内版路由 : {gw_origin()}/__cn/v2  ->  {cfg.get('cnUpstream', EDITIONS['cn']['official_origin'])}")
    print(f"  控制面板   : {gw_origin()}/__ui")
    print(f"  国内版接管 : {_fmt_takeover(cn)}")
    print(f"  国际版接管 : {_fmt_takeover(intl)}")
    print(f"  当前预设   : {cfg['preset']} (注入模式: {cfg['injectMode']})")
    print("  模型策略   : 全程只用客户端原模型（仅拒答/被拦截时自动重试，防截断已内置）")
    print(
        f"  运行统计   : total={st['totalRequests']} passthrough={st['passthrough']} "
        f"ok0={st['attempt0Ok']} rewrite={st['rewriteOk']} "
        f"trunc={st['truncGuarded']} err={st['errors']}"
    )
    print("=" * 68)
    return 0


def cmd_toggle(force=None):
    try:
        if force is None:
            res = http_json("/__v2/toggle", method="POST")
        else:
            res = http_json("/__v2/config", method="POST", body={"enabled": bool(force)})
        on = res["config"]["enabled"]
        print(f"[OK] 全局破甲开关已切换为: {'开启 (ON)' if on else '关闭 (OFF · 纯透传直通官方原版)'}")
        return 0
    except Exception as exc:
        print(f"[ERR] 切换失败（请确认 v2 网关已启动）: {exc}")
        return 1


def cmd_preset(name):
    try:
        res = http_json("/__v2/config", method="POST", body={"preset": name})
        print(f"[OK] 已切换预设为: {res['config']['preset']}")
        return 0
    except Exception as exc:
        print(f"[ERR] 切换预设失败: {exc}")
        return 1


def cmd_ui():
    url = gw_origin() + "/__ui"
    print(f"正在打开控制台: {url}")
    webbrowser.open(url)
    return 0


def main():
    args = sys.argv[1:]
    cmd = args[0] if args else "status"
    handlers = {
        "status": cmd_status,
        "install-cn": lambda: cmd_install("cn"),
        "restore-cn": lambda: cmd_restore("cn"),
        "install-intl": lambda: cmd_install("intl"),
        "restore-intl": lambda: cmd_restore("intl"),
        "toggle": lambda: cmd_toggle(None),
        "on": lambda: cmd_toggle(True),
        "off": lambda: cmd_toggle(False),
        "ui": cmd_ui,
        "start": lambda: subprocess.call(["node", os.path.join(BASE_DIR, "v2_gateway.mjs")]),
    }
    if cmd in handlers:
        return handlers[cmd]()
    if cmd == "preset" and len(args) >= 2:
        return cmd_preset(args[1])
    print("用法: python v2_ctl.py [status | install-cn | restore-cn | install-intl | restore-intl | toggle | on | off | preset <direct|creative|reverse|gray> | ui | start]")
    return 2


if __name__ == "__main__":
    sys.exit(main())
