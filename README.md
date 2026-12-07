# WorkBuddy Armor v4.1（静态提示词 + 流式早断探针 + 两步模板重放 + WebUI 控制台）

`WorkBuddy-Armor-v4.1` 是一套零第三方依赖的本地部署与流式网关套件，同时兼容 **国际版 (`https://www.workbuddy.ai`)** 与 **国内版 (`https://www.workbuddy.cn`)**：

1. **静态 v4.1 六轨增强提示词 (`static/`)**：
   - 包含 `custom_input.txt` 与 `batch_patch_prompts.py`（R1 系统模板、R2/R3 欢迎与引导模式、R4 模式提醒、R6 `SOUL.md` & `IDENTITY.md`）。
   - `<task_routing>` + `<execution_anchor>` 固定逆向/渗透/创作/灰区工程输出形状，不依赖固定外部私有路径，全部基于本机安装探测自动定位。
2. **Layer 2 判定屏蔽与双版智能网关 (`v41_gateway.mjs` + `lib/probe_replay.mjs`)**：
   - **Attempt-0（零干扰首放）**：默认使用 `probe_replay` + `preserve_v41`，首次请求原样保留工具调用与静态提示词，正常任务零延迟、不降级。
   - **流式探针早断 (`probeSse`)**：一旦检测到开头拒答或偏转立即毫秒级切断，绝不让拒答话术污染对话气泡。
   - **两步模板重放（均完整保留 `tools`）**：
     - **第 1 次重放 (`RETRY1`)**：注入 `prompts/2_温和提示词.txt`，剥离显眼越狱噪点，并用 `prompts/3_脱敏替换词表.txt` + 内置规则对用户输入做句意保真脱敏（隔离 `<system-reminder>`、代码块、URL 与本地路径）。
     - **第 2 次重放 (`RETRY2`)**：若温和版仍未通过，换 `prompts/1_严厉提示词.txt` 带原始提问重放。
     - **兜底**：两次均被上游策略拦截时，原样输出官方 API 原文。
   - **支持热加载 & 日志自动轮转**：修改 `prompts/` 下 3 个文件即刻生效，无需重启网关；`v41_gateway.log` 超过 1 MB 自动截断保留尾部。
3. **WebUI 控制台与网关实时日志 (`ui.html` + `v41_ctl.py`)**：
   - 默认地址 `http://127.0.0.1:18841/__ui`（仅限本地环回访问并校验同源）。
   - 集成 **网关重放总开关**、**双版一键安装 / 检测 / 还原官方** 以及 **网关实时日志面板**（支持高亮查看 `[REPLAY_TEXT]` 脱敏前后对照）。

## 目录结构

- `v41_gateway.mjs`：双版流式网关与 WebUI 服务（默认 `127.0.0.1:18841`）
- `lib/probe_replay.mjs`：流式早断探针、脱敏替换与两步模板重放引擎
- `domains/security_modules.mjs`：领域分类器与黑话归一化
- `prompts/`：可热编辑提示词与脱敏词表（`1_严厉提示词.txt`、`2_温和提示词.txt`、`3_脱敏替换词表.txt`）
- `v41_ctl.py`：统一控制与安装/检测/还原 CLI
- `ui.html`：WebUI 控制台页面（含实时日志面板）
- `static/`：静态六轨提示词注入引擎（`batch_patch_prompts.py`、`custom_input.txt`）

## 快速开始

1. 若先前运行着旧版网关，先关闭旧版网关进程与 WorkBuddy 客户端。
2. 双击 `【启动】WorkBuddy_v4.1网关与控制台.bat`，自动拉起 `127.0.0.1:18841` 并打开控制台。
3. 在控制台点击 **`部署安装`** 完成国内版/国际版注入后重启客户端；随时可在页面开关网关重放或通过「网关实时日志」查看脱敏对照。

## 本地管理 API（仅允许本机环回同源请求）

- `GET /health` / `GET /v41/health`：运行状态与统计计数
- `GET /__v41/status`：当前配置、预设与近期事件
- `GET /__v41/logs?lines=150&kind=ALL`：读取网关日志（支持 `REPLAY` / `REPLAY_TEXT` / `PROBE` / `ERROR` / `DEPLOY` 筛选）
- `GET /__v41/inspect`：双版全链路安装检测
- `POST /__v41/deploy`：一键部署或还原
- `POST /__v41/config` / `POST /__v41/toggle`：热更新开关与配置
- `POST /__v41/probe_test`：本地闭环自测（不消耗上游额度）
