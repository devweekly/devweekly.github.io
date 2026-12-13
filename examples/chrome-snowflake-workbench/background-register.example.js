// background-register.example.js —— MV3 service worker 注册片段示例
//
// 职责只有一件：把 MAIN world 探针注入 app.snowflake.com 的所有 frame。
// 为什么不用 manifest 的 content_scripts 直接声明（踩坑点）：
//   1) manifest 里声明的 content script 默认跑在 isolated world，读不到页面
//      JS 内存里的 sessionToken——注入探针必须用 scripting 的 world:"MAIN"。
//   2) 声明式 content_scripts 很难限定只进 Worksheet 的 wave2 iframe 以外的
//      frame 行为一致，注册式 API + executeScript(allFrames) 更可控。
//
// 为什么需要两条注入路径（实测踩坑）：
//   - registerContentScripts 只对"注册之后加载的页面"生效，onInstalled 时
//     已经开着的 Snowsight 标签页不会自动被补注入——用户在旧标签页里跑 SQL
//     永远截获不到。解决方法是用 tabs.onUpdated 在每次页面加载完成后对
//     app.snowflake.com 标签补执行一次 executeScript。
//   - 两条路径并存时同一页面可能被注入两次，探针本身有防重入守卫
//     （window.__pocProbe?.installed），重复注入直接无操作，重复包装
//     window.fetch 的风险被守卫挡住（背景脚本的双保险见探针文件头）。
//
// 为什么 try/catch 吞掉 registerContentScripts 的重复注册错误：
// 扩展更新/重载时会再次走 onInstalled，id 相同的脚本重复注册会抛错，
// 这是预期内的良性错误，吞掉即可；生产实现应先 getRegisteredContentScripts
// 再决定注册或更新，不要靠吞异常长期运行（这里仅示例代码）。
//
// 正式产品不要用本片段向 Snowflake 发业务请求——它只演示注入面。
// 业务集成应走文章的本机服务 + 官方 SQL API 路线，见 §8.1 的结论。

const PROBE_FILE = "snowsight-injection-probe.js";

chrome.runtime.onInstalled.addListener(async () => {
  try {
    await chrome.scripting.registerContentScripts([
      {
        id: "snowflake-workbench-probe",
        // 只匹配 Snowsight 自家域名：注入面越小越好，不要扩到 *.snowflakecomputing.com
        // 或 <all_urls>——探针不需要读其他站点的内容。
        matches: ["https://app.snowflake.com/*"],
        js: [PROBE_FILE],
        // MAIN world：与页面同执行环境，才能截获页面内存里的会话原件（见探针文件头说明）。
        // 需要 Chrome 111+；低版本只能退回 DOM <script> 注入方式。
        world: "MAIN",
        // allFrames 必需：Worksheet 的编辑器与执行逻辑实际运行在同源的
        // workspaces-wave2.html iframe 里，只注入顶层 frame 时拦不到任何请求
        // （实测：顶层钩子装上后截获数为 0，装进 iframe 后立刻截到）。
        allFrames: true,
        runAt: "document_idle",
      },
    ]);
  } catch (e) {
    console.warn("[poc-probe] registerContentScripts:", e?.message || e);
  }
});

// 已打开的 Snowsight 标签页补注入：onInstalled 不覆盖它们，必须在每次页面
// 加载完成后用 executeScript 再推一次（此时探针的防重入守卫保证幂等）。
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  // 只处理主 frame 的完整加载（status complete），避免在 SPA 路由切换时反复注入；
  // SPA 内部跳转不换文档，钩子本来就还活着，重复注入也会被守卫短路。
  if (changeInfo.status !== "complete") return;
  if (!tab.url?.startsWith("https://app.snowflake.com/")) return;

  try {
    await chrome.scripting.executeScript({
      // allFrames 与 world 必须和注册时一致：少了 allFrames 就只进顶层 frame，
      // 恰好是实测中截获数为 0 的原因。
      target: { tabId, allFrames: true },
      files: [PROBE_FILE],
      world: "MAIN",
    });
  } catch (e) {
    console.warn("[poc-probe] executeScript:", e?.message || e);
  }
});

// 需要 "scripting" 权限（见 manifest.example.json）；tabs.onUpdated 只需声明
// host_permissions 即可拿到 tab.url，不需要额外 tabs 权限——保持最小权限面。
