# Chrome Snowflake Workbench：Snowsight 注入探针示例

配套文章：`src/content/blog/chrome-snowflake-workbench-2026.md` §8.1
（用本机 Chrome + Playwright 实测验证"JS 注入复用 Snowsight 会话执行
查询是否可行"的过程与边界）。本目录只放验证探针，不构成产品集成方案。

## 文件

| 文件 | 作用 |
|---|---|
| `snowsight-injection-probe.js` | MAIN world 探针本体：包 fetch 截获页面自己的 SubmitAsyncQuery（脱敏记录）、页内暂存原件供 `replay(sql)` 重放、`restore()` 摘钩。注释里逐条写了每个实现决策背后的踩坑顺序 |
| `background-register.example.js` | MV3 service worker 注册片段：`registerContentScripts(world: "MAIN", allFrames: true)` + 对已打开标签页的补注入。注释解释了为什么需要两条路径、为什么必须 `allFrames` |
| `manifest.example.json` | 最小权限清单示例（`scripting` + 仅 `app.snowflake.com` 的 host_permissions）。JSON 不能写注释，权限取舍理由写在这里：注入面只限 Snowsight 自家域名，不开 `<all_urls>`、不需要 `tabs`/`activeTab` 宽权限，和正文 §6 的最小权限口径保持一致 |

## 手工验证步骤（复现实验）

1. 打包加载：在 Chrome 打开 `chrome://extensions`，开启开发者模式，
   "加载已解压的扩展程序"选择本目录；
2. 登录 Snowflake（Snowsight，`app.snowflake.com`），打开任意 Worksheet；
3. 在 Worksheet 里跑任意一条 SQL；
4. 打开 DevTools，执行上下文切到 `workspaces-wave2.html` iframe，在其
   Console 里查看 `window.__pocProbe.capture`（脱敏记录：`hasSessionToken`、
   `sessionTokenLen`、`sqlTextHead`、`headerNames`），token 的值不会出现在
   任何输出里；
5. 在同一上下文调用 `await window.__pocProbe.replay("SELECT CURRENT_USER()")`，
   返回摘要里应包含 `summary: "SUCCESS"` 与新的 `queryId`，即注入重放执行成功；
6. 调用 `window.__pocProbe.restore()` 摘掉钩子、恢复原始 fetch。

## 结论边界（与正文 §8.1 一致）

- 技术上成立（2026-12-13 在真实登录会话中端到端跑通）；
- 成立依赖内部协议 `pep.workspace.v1`、页面内存态的 `sessionToken`、
  MAIN world 注入面三重条件，任一页面改版都可能使探针失效；
- 这是凭据截获形态，不作为正式产品集成路径。正式方案仍是本机服务持
  凭据调用官方 SQL API（文章 §2/§3）。
