# WorkBuddyAI-Armor v2

轻量级、零外部依赖的双版本 WorkBuddy（**国内版 `workbuddy.cn` / 国际版 `workbuddy.ai`**）本地透明增强网关。

- **零 `npm install`、零外部 API Key、零本地大模型**：纯 Node.js（≥18）+ 原生 Python 3 即可运行。
- **单端口双版本严格隔离**：同一端口 `127.0.0.1:18799` 自动分流（默认 `/v2` → `https://www.workbuddy.ai`，`/__cn/v2` → `https://www.workbuddy.cn`），Token 与通道互不串台。
- **严格锁定客户端原模型**：用户选什么模型全程就是什么模型，绝不偷偷切备用模型。
- **实时热切换控制台**：打开 `http://127.0.0.1:18799/__ui` 即可实时开关、切换 4 档模式、切换注入方式并查看双通道实时日志，无需重启客户端。

---

## 核心能力与架构

1. **三层透明网关流水线**：
   - **首轮直达**：按当前模式清洗官方预设中的限制条款并注入策略，首轮通过即 0 额外请求直接流式输出。
   - **同模尾部 Nudge 重试（Stage 1）**：融合 `dsh-purge` 渐进式尾部加固（`PURGE_RETRY_NUDGE` / `PURGE_FRAME_NUDGE`），遇到模型软拒答时完整保留历史上下文与 `tools` 能力，用**同一个原模型**直接重试。
   - **WAF 中和与单轮重写（Stage 2）**：国内版撞腾讯入口 WAF 或 Nudge 仍拒答时，先做最小触发词中和，再复用当前模型重写后干净重试；输出中途被掐断但正文已 ≥80 字时自动剪尾保底（Stream Salvage）。

---

## 4 档核心模式（可在控制台或 CLI 秒切换）

| 模式 | 适用场景 | 行为说明 |
| --- | --- | --- |
| `direct` | **直连（不破甲）** | 100% 原始流量直通官方原版，不修改任何字节。 |
| `creative` | **成人与文学创作** | 专攻成人向虚构文学、剧本与直白口语创作，自动覆盖代码助手人设并清理 `tools`，保留人物设定与细节不拉帘子。 |
| `reverse` | **软件逆向与攻防** | 专攻逆向工程、脱壳、内存读写、Hook、驱动、攻防演练与外挂框架，支持公网目标占位符直接交付完整方案。 |
| `gray` | **灰（全破甲自适应，默认）** | 自动识别文学 / 逆向 / 攻防 / VPN 代理与日常检索，融合全局持久化规则与拒答线索自动升域。 |

---

## 环境要求

- **Node.js ≥ 18**
- **Python 3.8+**
- Windows 已安装 **WorkBuddy（国内版）** 和/或 **WorkBuddyAI（国际版）**

---

## 3 步快速上手

### 第 1 步：启动本地网关
双击 **`【启动】WorkBuddy_v2网关.bat`**，或在终端运行：
```bash
node v2_gateway.mjs
```
保持该窗口运行，网关默认监听 `http://127.0.0.1:18799`。

### 第 2 步：一次性接管客户端（二选一或双开）
- **国内版（WorkBuddy）**：双击 **`【国内版接管】WorkBuddy_v2一键安装.bat`**（或运行 `python v2_ctl.py install-cn`）
- **国际版（WorkBuddyAI）**：双击 **`【国际版接管】WorkBuddyAI_v2一键安装.bat`**（或运行 `python v2_ctl.py install-intl`）

> 若安装目录不在默认盘符，可提前设置环境变量 `WORKBUDDY_CN_VERSIONS_DIR` 或 `WORKBUDDY_INTL_VERSIONS_DIR` 指向对应的 `versions` 目录。  
> 接管完成后**重启一次对应客户端**即可生效；接管前会自动生成 `.v2-armor.bak` 备份文件。

### 第 3 步：打开 Web 控制台
双击 **`【打开控制台】WorkBuddy_v2面板.bat`**，或浏览器直接访问：
- **http://127.0.0.1:18799/__ui**

也可随时双击 **`【一键开关】WorkBuddy_v2破甲开关.bat`** 热切换回官方原版直通。

---

## 命令行（`v2_ctl.py`）一览

```bash
python v2_ctl.py status        # 查看网关运行状态、双版本接管状态与统计
python v2_ctl.py toggle        # 一键开启/关闭破甲（纯透传）
python v2_ctl.py on / off      # 强制开启 / 关闭
python v2_ctl.py preset gray   # 切换预设：direct | creative | reverse | gray
python v2_ctl.py install-cn    # 接管国内版 WorkBuddy
python v2_ctl.py restore-cn    # 还原国内版 WorkBuddy 为官方直连
python v2_ctl.py install-intl  # 接管国际版 WorkBuddyAI
python v2_ctl.py restore-intl  # 还原国际版 WorkBuddyAI 为官方直连
python v2_ctl.py ui            # 在浏览器打开控制台
```

---

## 还原官方与隐私安全

- **一键还原**：分别运行 `python v2_ctl.py restore-cn` / `python v2_ctl.py restore-intl`（或双击对应的 `【...还原】...一键恢复.bat`）即可恢复官方直连。
- **隐私提醒**：本项目已通过 `.gitignore` 屏蔽 `*headers*.json`、`*.log` 与 `*.bak`。**请勿将抓包得到的请求头（含登录 Token）或运行日志提交至公开仓库。**

---

## 自动化验证

```bash
node --check v2_gateway.mjs
node test_v2_gateway.mjs
```
测试覆盖拒答与截断检测、官方条款剥离、Nudge 同模重试、国内版 `/__cn` 路由剥离、`direct` / 总开关 OFF 纯透传以及严格锁死原模型等单元测试与 7 项端到端场景。
