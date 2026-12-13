// snowsight-injection-probe.js
//
// 在 Snowsight Worksheet 页面的 MAIN world 中运行的验证探针。它通常经由
// background-register.example.js 用 chrome.scripting 以 world:"MAIN" +
// allFrames: true 注入到 app.snowflake.com 的所有 frame（含 Worksheet 所在的
// workspaces-wave2 iframe）。也可以在已登录 Snowsight 的 DevTools 控制台里
// 手工粘贴执行（注意控制台的执行上下文要选到 wave2 iframe，否则拦不到请求）。
//
// 它做三件事：
//   1. 包一层 window.fetch，截获页面自己发往 apps-api 的 SubmitAsyncQuery 请求，
//      只记录脱敏元数据（有无 sessionToken、其长度、SQL 头部、header 名称列表）；
//   2. 把最近一次成功解析的请求原件（url/method/headers/body）暂存在页面内存里，
//      供 replay(sql) 用同一套头与会话字段重新发一条我们指定的 SQL；
//   3. restore() 摘掉钩子、恢复原始 fetch，并清掉暂存原件。
//
// 安全约定（这条贯穿全文件）：
//   - token 的值永远不回显、不落盘、不出页面：capture 记录里只有
//     hasSessionToken（布尔）和 sessionTokenLen（长度）；lastInit 只存在于
//     页面内存变量中，restore() 时清空；
//   - 钩子逻辑全部包在 try/catch 里且最终一定 fall through 到原始 fetch，
//     探针出任何异常都不能影响页面自身的请求——它是个观测者，不是干预者。
//
// 为什么必须 MAIN world：Snowsight 的 sessionToken 只存在于页面 JS 内存里
// （实测扫过 localStorage/sessionStorage，只有 csrfToken 等无关项，没有会话
// JWT）。isolated world 的 content script 读不到页面内存，所以拿不到它；
// MAIN world 与页面自身 JS 同处一个执行环境，这是唯一能截获原件的注入面。
//
// 为什么必须装进 iframe：Worksheet 的编辑器与执行逻辑跑在同源 iframe
// (app.snowflake.com/static/workspaces/workspaces-wave2.html) 里，顶层窗的
// fetch 钩子拦不到 iframe 内部的请求。实测：只装在顶层时截获数为 0。
//
// 本文件是《用 Chrome Extension 做一个本机 Snowflake Workbench》§8.1 的
// 实测验证代码，仅用于理解边界，不构成产品集成建议。正式集成应走本机服务 +
// Snowflake SQL API（Bearer/OAuth），凭据不进浏览器。

(() => {
  // 防重入：background 注册（onInstalled）和 tabs.onUpdated 两条路径都可能注入，
  // 重复包装 fetch 会让拦截逻辑叠加、restore 还回一个"套娃"的 fetch 状态。
  // 所以已装过就直接返回，第二次注入无操作。
  if (window.__pocProbe?.installed) return "already-armed";

  // 首次包装前保存真正的原始 fetch，之后每次重装/恢复都以它为准。
  // 踩坑记录：迭代过程中先后装过四版钩子，若 restore 时还回的是"上一版包装"，
  // 钩子就会层层嵌套、互相干扰（有的版本把空 body 的调用也算进截获里覆盖原件）。
  // 锚定真·原始 fetch 可以让重装行为可预期。
  if (!window.__pocTrueFetch) window.__pocTrueFetch = window.fetch.bind(window);
  const origFetch = window.__pocTrueFetch;

  const probe = {
    installed: true,
    // 脱敏截获记录：只有布尔/长度/SQL 头部/header 名，见下方 push 处。
    capture: [],
    // 最近一次重放的结果摘要（http 状态、服务端 summary、queryId、结果头部）。
    replayResult: null,
    // 最近一次成功解析请求（带 sessionToken 且带 sqlText）的原件暂存。
    // 只在页面内存里，restore() 时清空，绝不写 storage/网络。
    lastInit: null,
    restore,
    replay,
  };
  window.__pocProbe = probe;

  // ---- 读取请求 body：为什么需要四种分支 -------------------------------
  // 踩坑记录：同一端点在不同调用路径下 body 形态并不统一——实测遇到过三种：
  //   1) init.body 是普通 JSON 字符串（最常见）；
  //   2) init.body 是 Uint8Array / ArrayBuffer（ConnectRPC 字节编码路径）；
  //   3) 调用方传 Request 对象、init 为空，body 在 Request 的流里，
  //      只能 clone() 后读副本（直接读原文会把流消费掉，破坏页面请求本身；
  //      clone 得到的副本与原请求互不干扰，这是唯一安全读法）。
  // 任何一条分支读不到都返回 ""，上层 JSON.parse 失败就按"未解析成功"处理，
  // 不抛错——宁可这条不记录，也不能让观测逻辑把页面请求搞坏。
  async function readBodyText(input, init) {
    try {
      if (init && typeof init.body === "string") return init.body;
      if (init && init.body instanceof Uint8Array) {
        return new TextDecoder().decode(init.body);
      }
      if (init && init.body instanceof ArrayBuffer) {
        return new TextDecoder().decode(new Uint8Array(init.body));
      }
      if (input && typeof input === "object" && input.clone) {
        return await input.clone().text();
      }
    } catch (e) {
      /* 读取失败就记空 body，捕获逻辑不受影响 */
    }
    return "";
  }

  // ---- 读取请求头：统一走 Headers 构造 --------------------------------
  // 为什么不直接 Object.keys(init.headers)：调用方可能传 Headers 实例、
  // 数组元组、或普通对象三种形态，统一用 new Headers(...) 归一化后再 entries()，
  // 顺带把 replay 需要的完整头集合快照下来（含 x-snowflake-context-encoded
  // 这类服务端做会话/上下文绑定的头——自己拼头几乎必然被拒，必须原样复用）。
  function headersToEntries(input, init) {
    try {
      const h = new Headers(
        (input && input.headers) || (init && init.headers) || {}
      );
      return [...h.entries()];
    } catch (e) {
      return [];
    }
  }

  window.fetch = async (...args) => {
    try {
      const [input, init] = args;
      const url =
        typeof input === "string" ? input : (input && input.url) || "";
      if (url.includes("SubmitAsyncQuery")) {
        const bodyText = await readBodyText(input, init);
        const headerEntries = headersToEntries(input, init);
        let parsed = null;
        try {
          parsed = JSON.parse(bodyText);
        } catch (e) {
          /* 非 JSON body（字节体未成功解码等）：只记录长度类元数据 */
        }
        probe.capture.push({
          // 只记"有没有"，不记值；长度足够判断它是不是预期中的 typed session 串
          hasSessionToken: !!(parsed && parsed.sessionToken),
          sessionTokenLen:
            parsed && parsed.sessionToken
              ? String(parsed.sessionToken).length
              : 0,
          sqlTextHead:
            parsed && parsed.sqlText ? String(parsed.sqlText).slice(0, 80) : "",
          bodyLen: bodyText.length,
          headerNames: headerEntries.map(([k]) => k),
          // credentials 模式原样记录：实测页面用的是 "include"，
          // 重放时必须一致——改成默认 same-origin 会导致会话 Cookie 不随行，
          // 服务端会话校验直接失败。
          credentials: (init && init.credentials) || (input && input.credentials) || null,
        });
        // 只在解析出 sessionToken 且有 sqlText 时才存原件。
        // 踩坑记录：页面还会发一些没有 sqlText 的 SubmitAsyncQuery（内部调用），
        // 早期版本无条件覆盖暂存，结果被空 body 的调用冲掉、真正原件丢失。
        if (parsed && parsed.sessionToken && parsed.sqlText) {
          probe.lastInit = {
            url,
            method: (init && init.method) || (input && input.method) || "POST",
            headers: headerEntries,
            bodyText,
            credentials:
              (init && init.credentials) ||
              (input && input.credentials) ||
              "include",
          };
        }
      }
    } catch (e) {
      /* 钩子逻辑异常不能影响页面自身请求：吞掉异常，继续往下走 */
    }
    // 无论截获成败都放行原请求；读取 body 时用的是 clone 副本，不消费原流。
    return origFetch(...args);
  };

  // ---- 重放一条我们自己的 SQL ------------------------------------------
  // 原理：SubmitAsyncQuery 的响应对短查询直接内嵌最终状态与数据
  //（status.summary、queryId、result 元数据与行数据都在同一个 JSON 响应里，
  // 不需要像官方 SQL API 那样再轮询 handle）。重放时只替换 sqlText 与
  // requestId，其余字段（sessionToken、computeStats、desc、internal 等）
  // 原样保留——服务端对这个内部端点的校验很可能不止看 sessionToken，
  // 少带任何字段都可能被拒，最小变更是最稳妥的复用方式。
  // requestId 换新 UUID 是因为它在服务端承担请求关联/去重语义，
  // 用页面那次的原值可能撞上它自己的跟踪记录而返回缓存结果。
  // 局限：长查询的首次响应可能只是受理状态，后续要靠 MonitorQueries 轮询
  //（工作台页面自己的代码在做），本探针不实现轮询——它只证明"能执行"，
  // 并截取响应里的状态与结果头部。
  async function replay(sqlText) {
    if (!probe.lastInit) {
      throw new Error(
        "尚未截获到带 sessionToken 的 SubmitAsyncQuery，请先在页面里跑任意一条 SQL"
      );
    }
    // 在页内解析原件（token 只在内存中流转，不回显到调用方输出里）。
    const parsed = JSON.parse(probe.lastInit.bodyText);
    const body = JSON.stringify({
      ...parsed,
      sqlText,
      requestId: crypto.randomUUID(),
    });
    const resp = await origFetch(probe.lastInit.url, {
      method: probe.lastInit.method,
      headers: probe.lastInit.headers,
      credentials: probe.lastInit.credentials,
      body,
    });
    const json = await resp.json().catch(() => null);
    probe.replayResult = {
      http: resp.status,
      summary: json?.status?.summary ?? null,
      errorCode: json?.status?.errorCode ?? null,
      errorMessage: json?.status?.errorMessage || "",
      queryId: json?.queryId ?? null,
      // 只保存结果头部供人工核对（行数据在 result.data，本探针截取前 600 字符）
      resultHead: JSON.stringify(json?.result || "").slice(0, 600),
    };
    return probe.replayResult;
  }

  // ---- 摘钩恢复 ----------------------------------------------------------
  // 还原到锚定的真·原始 fetch（而不是当时的 window.fetch，后者可能已是上一层钩子），
  // 并清掉内存中的暂存原件。已打开的页面不重载即可恢复干净状态。
  function restore() {
    window.fetch = origFetch;
    probe.installed = false;
    probe.lastInit = null;
  }

  return "armed";
})();
