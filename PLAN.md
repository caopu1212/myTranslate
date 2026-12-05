# 划词翻译（selection-translator）开发计划

> 本文档是项目的唯一事实来源（Single Source of Truth）。每次开发前先读这里，开发后更新这里。

- **项目代号**：selection-translator
- **创建日期**：2026-10-10
- **最后更新**：2026-10-10
- **当前阶段**：Phase 1 完成（划词热键 → 浮窗译文），待用户实测；Phase 2（截图 OCR）未开始

## 1. 目标与成功标准

- 在任意程序中选中文字，按热键，光标附近浮窗流式显示译文
- 首字出现 < 1.5s；不破坏用户原剪贴板文本
- 最终目标：截图 + OCR 翻译（Phase 2）

## 2. 总体架构

```
热键线程(RegisterHotKey) ─► 工作线程: 等修饰键松开 → 模拟 Ctrl+C → 读剪贴板(并还原)
                                      └► DeepSeek 流式翻译 ─► Bridge 信号 ─► Popup 浮窗(主线程)
```

| 文件 | 职责 |
|---|---|
| main.py | 入口、托盘、线程/信号编排（gen 计数丢弃过期结果） |
| capture.py | 全局热键、抓取选中文字 |
| llm.py | 配置加载、DeepSeek 流式翻译 |
| popup.py | 浮窗 UI |

## 3. 技术选型（已定）

| 环节 | 选择 | 备注 |
|---|---|---|
| UI | Python + PySide6 | 原型快 |
| 热键 | Win32 RegisterHotKey（ctypes） | 无额外依赖，不需管理员 |
| 取词 | 模拟 Ctrl+C + 读剪贴板 | 通用性最好；UIAutomation 作为后备方案 |
| 翻译 | DeepSeek `deepseek-chat`，openai SDK | OCR 后续同样走文本通道 |

## 4. 分阶段计划

- [x] Phase 1：划词热键翻译 + 浮窗（默认 Ctrl+Alt+T）
- [ ] Phase 1.5：缓存（SQLite）、术语表、历史记录、开机自启、设置界面
- [ ] Phase 2：框选截图 + Windows OCR（备选 RapidOCR）+ 同一浮窗
- [ ] Phase 3：译文覆盖原位置；视觉模型备选模式

重新打包（在项目目录执行，用 spec，带图标）：

```
python -m PyInstaller --noconfirm 划词翻译.spec
```

旧命令行（不带图标，仅供参考）：

```
python -m PyInstaller --noconfirm --windowed --name 划词翻译 --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets --exclude-module PySide6.QtPdf --exclude-module PySide6.QtQml --exclude-module PySide6.QtQuick main.py
```

## 5. 决策日志

| 日期 | 决策 | 原因 |
|---|---|---|
| 2026-10-10 | 先做划词，再做截图 OCR | 划词不需要 OCR，最快验证翻译链路与浮窗 |
| 2026-10-10 | 文本模型 + OCR，不直传图片 | DeepSeek 官方 API 不支持图片输入（未联网复核）；省钱、快、可取坐标 |
| 2026-10-10 | 取词用 Ctrl+C 并还原剪贴板文本 | 通用；仅原剪贴板为非文本时会被覆盖 |
| 2026-10-10 | API Key 读环境变量 DEEPSEEK_API_KEY，其次 config.json（已 gitignore） | 避免入库 |

## 6. 开放问题 / 待确认

- 默认热键 Ctrl+Alt+T 是否与用户常用软件冲突？（可在 config.json 改 `hotkey`）
- 终端类程序 Ctrl+C 是中断而非复制，暂不支持
- 浮窗是否要改为不抢焦点？当前抢焦点以支持 Esc / 失焦关闭
- 目标语言策略：当前"原文已是目标语言则译英文"，是否够用？

## 7. 文档维护规则

**每个开发会话结束前，必须更新本文档**：至少追加一行变更记录；若涉及架构、选型、进度、决策或开放问题，同步修改对应章节。不要等用户提醒。

## 8. 变更记录

| 日期 | 变更 |
|---|---|
| 2026-11-05 | 发布 GitHub Release v1.0.1（新图标）：https://github.com/caopu1212/myTranslate/releases/tag/v1.0.1 ，附件 `myTranslate-win64.zip`（111,182,456 字节，用 Python zipfile 打包以保证中文文件名为 UTF-8；PowerShell 5.1 的 Compress-Archive 会乱码）。同时强制推送了本地清理过的历史（去掉 Claude 共同作者署名；10/12 那次强推实际没成功，GitHub 上一直是旧历史），`v1.0.0` 标签移到干净的对应提交 a4e0feb |
| 2026-11-04 | exe 图标：新增 `make_icon.py`（Pillow，和托盘图标同款：蓝色 #1f6feb 圆角底 + 白色「译」，微软雅黑粗体）生成 `icon.ico`；`划词翻译.spec` 的 EXE 加 `icon='icon.ico'`，已重新打包并启动。桌面快捷方式 IconLocation 直接指向 `icon.ico`（Explorer 会按 exe 路径缓存旧图标，只换 exe 图标桌面不变）。今后打包用 `python -m PyInstaller --noconfirm 划词翻译.spec`，第 4 节那条旧命令行不带图标 |
| 2026-12-02 | 用户反馈：Steam 里双击 Ctrl+C 没反应，其他软件正常。诊断：Steam.exe 以管理员运行（token elevated=True，其父进程是第三方「Steam跨区助手」），划词翻译是普通权限（elevated=False）。Windows UIPI 不让低权限进程的低级键盘钩子收到高权限窗口的按键，所以钩子根本没触发（浮窗连报错都没有，与现象吻合）。未能在用户 Steam 里亲手复现，属高度可信的判断，待用户用「以管理员身份运行」验证。可选方案：A 以管理员运行本程序（每次启动 UAC；开机自启需改计划任务）；B 让 Steam 不以管理员运行（取决于跨区助手）。待用户选择后实现 |
| 2026-10-12 | 发布 GitHub Release v1.0.0：https://github.com/caopu1212/myTranslate/releases/tag/v1.0.0 ，附件 `myTranslate-win64.zip`（106.5MB，exe 开箱即用）。流程：本机用 winget 装 gh 2.102.0，`gh auth login --web` 由用户在浏览器授权；zip 超过仓库单文件 100MB 上限，只能走 Release。**踩坑**：GitHub 会把附件名里的非 ASCII 字符直接丢掉（「划词翻译-win64.zip」变成「-win64.zip」），所以附件必须用 ASCII 文件名；已删除错误命名的附件，下载链接实测 200 且大小一致。仓库为 PUBLIC，Release 说明里已提示 exe 未签名可能被拦截/误报。以后发新版：重新打包 → 复制成 ASCII 名 zip → `gh release create vX.Y.Z <zip> --notes-file ...` |
| 2026-10-12 | 新增 `README.md`（功能、快速开始[源码/打包]、配置表、本地模型用法、费用、已知限制、项目结构）并推送 |
| 2026-10-12 | 已推送到 GitHub：https://github.com/caopu1212/myTranslate （分支 main，提交作者用 noreply 邮箱 `caopu1212@users.noreply.github.com`，仅本仓库配置）。`.gitignore` 排除 config.json / usage.jsonl / build / dist / 发布 / *.zip；推送前扫描过源码文档无密钥。本机无 gh CLI，建库由用户在网页完成，推送走本机已有 Git 凭据。内网 IP 在 PLAN 中已脱敏 |
| 2026-10-11 | ①浮窗新增「总结」按钮（与「讲解」并列，对当前原文重跑）：`mode=summary`，用 target_lang 写「一句话总结 + 3～6 条要点」，temperature 0.3、max_tokens 2048，复用富文本渲染；`stream_translate(..., mode)` 取代原 learn 布尔参数（translate / learn / summary）。用 ICIJ 长文实测（本地 qwen）输出准确、截图验证排版。②每个模型服务各存一份配置：config 新增 `provider` + `profiles{服务名:{base_url,api_key,model}}`，设置窗口切换服务时先暂存当前填写、再载入该服务各自保存的内容（没有则用预设）；旧版顶层 base_url/api_key/model 自动迁移成一份 profile；用脚本模拟「DeepSeek↔本地」来回切换+保存，内容互不覆盖。**事故**：此前切到本地模型时界面直接覆盖了同一组 api_key/base_url 输入框，用户的 DeepSeek key 在 config 中被本地 key 顶掉（APPDATA 里现为 base_url=LAN、api_key=本地 key），无法恢复，需用户重填 DeepSeek key；我的测试脚本也因此读到错误 key 得到 401 |
| 2026-10-11 | 用户报「获取模型列表失败 WinError 10061（目标计算机积极拒绝）」，模型框显示 gpt-4o-mini。判断为：选了「本地 LM Studio」预设，其地址是 localhost:1234，而用户的模型在另一台机器（192.168.x.x），本机 1234 没服务→连接被拒；模型名是上一个预设（OpenAI）残留。未能亲眼确认用户填的地址。已改：获取失败时提示里带上实际访问的 URL 和排查建议（另一台电脑要填 IP 不能填 localhost）；切到本地预设时清掉上一个服务商的默认模型名 |
| 2026-10-10 | ①单次翻译字数上限可在设置里调（`max_chars`，默认 5000→10000）；超出时浮窗状态栏提示「原文 N 字，只翻译了前 M 字」；译文撞到输出上限（finish_reason=length）也会提示；DeepSeek 显式设 max_tokens（普通 8192 / 学习 4096）。②启动提示：启动后右下角弹出自己的浮窗（不用系统 Toast，免得被勿扰吞掉）说明用法，没填 key 时带警告；单实例：重复启动的新进程通过 QLocalSocket 通知已有实例弹「已经在运行」后退出（已验证）。③支持任意 OpenAI 兼容服务和本地模型：设置里新增「模型服务」预设（DeepSeek / OpenAI / 通义千问 / 本地 LM Studio / Ollama / 自定义）、「服务地址」、「获取列表」（GET /models）；本机/内网地址（`is_local`）不要求 API Key；环境变量 DEEPSEEK_API_KEY 只对 DeepSeek 生效；非 DeepSeek 不发 max_tokens，余额只支持 DeepSeek，费用改显示 token 数；过滤内联 `<think>…</think>`；`stream_options`/`extra_body` 被服务端拒绝时（400）逐级降级重试；本地模型默认通过 `chat_template_kwargs.enable_thinking=false` 关闭思考。已对用户的 LAN 模型（192.168.x.x:1234，qwen3.8-27b）实测：关思考后翻译首字 0.3s（开启时 13s+），学习模式约 17s 全部输出 |
| 2026-10-10 | 分发包 `发布\划词翻译_v3.zip`（106.5MB，含最新学习模式/设置窗口/断句与变形解析；不含 config/key；解压后可运行）。`划词翻译.zip`（旧）和 `划词翻译_v2.zip`（0MB 残缺文件）可忽略/删除。打包注意：Remove-Item 目录曾被工具拦截，改用 $env:TEMP 下新的临时目录做 staging |
| 2026-10-10 | 朋友反馈：新增「断句」与「变形解析」（学习模式）。断句：整句按文节用「／」切开（彩色分段卡片）+ 逐段列出成分/作用/修饰关系；变形解析：每个活用的动词/形容词写出变形步骤（如 決める → 被动形 決められる → た形 決められた）及每步作用、接续规则，最多 8 条，无活用语言则省略。取代原「句子结构」章节，现在每次都给。章节顺序：译文 / 断句 / 变形解析 / 重点词汇 / 语法点 / 例句 / 小提示。用长句实测内容准确、截图验证排版；单次输出约 1100 token（约 ¥0.004）。例句注音收紧为每句最多 1～2 个生词 |
| 2026-10-10 | 修复学习模式「语法点」章节空白：模型有时漏写「- 」前缀，渲染器只显示带前缀的条目，其余被丢掉（用同类句子重跑 3 次，模型每次都有语法内容，确认是渲染丢失而非模型没讲）。现在以 `**` 开头的行也算一条，两列表格/例句对无前缀行不再丢弃，空章节不再显示空标题 |
| 2026-10-10 | 学习模式排版重做（用户反馈很乱）：不再用 Qt 的 Markdown 渲染，新增 `render.py` 自己解析模型输出并生成富文本——译文放底色卡片；重点词汇/语法点做成两列表格（左：词加粗蓝色+读音黄色小字+接续灰色小字；右：说明），隔行底色；例句每条一张小卡（原文 + 灰色译文）；括号里的纯假名自动变黄色小字；章节标题改为蓝色小标题。已截图验证 |
| 2026-10-10 | 学习模式重设计（用户反馈：整句假名读音无用、输出太长，只要重要词汇注音）：去掉「读音」整节；改为 译文 / 句子结构（仅长句）/ 重点词汇≤6（词（读音）：词性与含义）/ 语法点≤4（接续、含义、语感、JLPT 难度）/ 地道例句 2～3 条（一行一条，仅重点词汇注音）/ 小提示≤2。新增 `learn_level`（设置窗口「学习者水平」，默认中级 N3～N2）：低于该水平的词汇语法不讲。用用户那句长商务日语实测，输出聚焦；浮窗 Markdown 条目换行处理修正 |
| 2026-10-10 | 三项新功能：①语言可选——托盘子菜单/设置窗口选「目标语言」与「原文已是目标语言时译成」（`target_lang`/`fallback_lang`，可手写任意语言名），`detect_lang()` 本地判 zh/ja/ko/en；②学习模式（`learn_mode`，托盘/设置里开关，浮窗「讲解」按钮可对当前原文一次性触发）：译文、读音（日语整句假名/韩语罗马音/中文拼音）、语法与词汇、地道例句（每条含读音+译文）、小提示，Markdown 渲染，浮窗更宽更高；③GUI 设置窗口 `settings.py`（API Key、模型、两种语言、学习模式、触发方式、开机自启[HKCU Run]、查询余额），托盘单击/「设置…」打开，改热键即时生效。已用真实 key 实测学习模式（日语例句含假名读音）；设置窗口与学习浮窗已截图验证；exe 已重新打包并启动。未做：未在 exe 里手点验证设置保存/开机自启；学习模式例句里 读音/译文 渲染成同级列表（Qt Markdown 限制），可接受 |
| 2026-10-10 | 修复日语被译成英语：原先 prompt 让模型自己判断"原文已是目标语言就改译英文"，短片段「ということのような」被误判。改为本地 `pick_target()` 按字符判断（含假名/谚文/英文为主 → 一律译成 target_lang；仅纯汉字文本才改译 `fallback_lang`，默认 English），prompt 不再含条件分支，并要求片段照实翻译不补全。已重新打包并重新生成 zip（需重发给对方） |
| 2026-10-10 | 分发包：`发布\划词翻译.zip`（约 106MB，含使用说明.txt，不含任何 config/key）；解压到别处可运行。分发流程：重新打包 → 复制 dist\划词翻译 到临时目录 + README_使用说明.txt 改名为 使用说明.txt → Compress-Archive。接收者自己填自己的 API Key |
| 2026-10-10 | 新增余额与用量：托盘「余额与用量」调用 `GET /user/balance` 显示账户余额；每次翻译用 `stream_options.include_usage` 取 token，按 config 的 `price_hit/price_miss/price_out`（元/百万 token，默认 0.2/2/3，未联网核对官网价）估算费用，浮窗右上角显示本次 ≈¥，并追加到 `%APPDATA%\划词翻译\usage.jsonl`（今日/本月汇总）。余额接口与用量记录已用真实 key 实测通过 |
| 2026-10-10 | 修复"填了 key 仍提示未配置"：配置只在启动时读取，改为每次触发都重新读（热键改动仍需重启）。用真实 key 实测 DeepSeek 流式翻译通过；已重新打包 |
| 2026-10-10 | 默认热键改为"双击 Ctrl+C"（`hotkey: "ctrl+c+c"`）：WH_KEYBOARD_LL 钩子检测 0.5s 内两次 Ctrl+C，不拦截按键，直接读剪贴板，不再模拟复制/不动剪贴板；组合键模式保留。已实测（快速双击触发一次，间隔 1.2s 不触发）。**事故**：重新打包会清空 dist，曾把存在 dist 里的用户 config.json（可能含 API Key）删掉；已改为 frozen 时配置存 `%APPDATA%\划词翻译\config.json`，今后重打包不会丢 |
| 2026-10-10 | PyInstaller 打包（onedir，`--windowed`，约 237MB）为 `dist\划词翻译\划词翻译.exe`，桌面建快捷方式；frozen 时 config.json 放 exe 同目录；托盘菜单新增"打开配置文件"（自动生成模板）。exe 已验证能启动；重打包命令见下 |
| 2026-10-10 | 创建项目；实现 Phase 1：热键、取词（已实测抓取+还原剪贴板）、流式翻译、浮窗、托盘。浮窗 UI 已截图验证；DeepSeek 调用未用真实 key 测试 |

| 2026-12-05 | 修复「总结」总提示超出长度：根因是 deepseek-flash 属思考型模型，隐藏的 reasoning_tokens 计入 completion_tokens、吃掉 max_tokens（总结上限 2048）。实测关思考后 3.0s/722 token → 0.9s/149 token。改动：llm.py 对 DeepSeek 发 extra_body={thinking:{type:disabled}}（模型名含 reasoner 则不关），本地模型仍用 chat_template_kwargs；「关闭思考模式」设置项改为对 DeepSeek 与本地都生效（默认开）；截断提示按模式区分（翻译提示分段，总结/讲解提示关思考）。实测 3100 字文本三种模式均 finish=stop。exe 已重建到临时目录，待用户退出以管理员运行的旧进程后替换 dist |
