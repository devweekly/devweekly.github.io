# 不解密浏览器 Cookie 的本机 Agent：Node.js、Microsoft Copilot SDK 与 Chrome 会话复用

> 研究日期：2026-12-20  
> 状态：技术方案与企业端点安全分析  
> 范围：yt-dlp 的 cookies-from-browser 实现、现有 Chrome Extension、Express.js 本机 API、Node.js + Microsoft Copilot SDK，以及企业端点安全边界

## 先说结论

本机 Agent 想使用用户已经登录的网站，不需要先把 Chrome 的 Cookie 取出来。更合适的做法是让 Chrome 继续持有登录会话，由已有 Extension 在浏览器内部执行操作，再把经过筛选的结果通过本机 Express.js API 交给 Node.js Agent。

结合现有条件：

- 已经有 Chrome Extension；
- Extension 已申请 chrome.debugger 和 chrome.scripting 权限；
- Extension 与本机 Node.js 通过 Express.js API 通讯；
- Node.js 侧运行 Microsoft Copilot SDK。

**不需要为了避免解密 Cookie 而把 Express.js API 改成 Native Messaging。** 现有的 Extension → loopback Express API 通道可以继续使用。需要补强的是本机 API 的边界控制，以及 Extension 到 Agent 的命令回传方式。

推荐的数据流：

1. 用户在正常 Chrome Profile 中登录网站，Chrome 自己维护 Cookie、SSO 和 MFA。
2. Copilot SDK 根据任务调用本机 browser_action Tool。
3. Node.js 将有限的浏览器动作放进 Express API 的命令通道。
4. Chrome Extension 收到命令后，按需用 scripting 操作 DOM，或用 debugger 执行受限的 CDP 操作。
5. 浏览器向目标站点发起正常请求，Cookie 由 Chrome 在内部附加。
6. Extension 只把页面结果、必要的文本或状态回传给 Express API；不读取、不导出 Cookie，也不回传 Authorization Header。

这里要划清一条重要界线：**chrome.debugger 能够访问很强的 CDP 能力，甚至可以在运行时读取浏览器会话数据。我们可以使用 debugger 做页面和网络调试，但不能调用 CDP 的 Cookie 读取接口。** 不从磁盘解密 Cookie，不代表不能在运行时把 Cookie 导出来；后一种做法同样违背了本方案的设计目标。

---

## 1. yt-dlp 的 --cookies-from-browser 到底做了什么

参考项目：[yt-dlp](https://github.com/yt-dlp/yt-dlp)，核心实现位于 [yt_dlp/cookies.py](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/cookies.py)，命令行参数定义见 [yt_dlp/options.py](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/options.py)。

这个参数解决的是一个很明确的问题：某些网站的下载接口需要登录态，yt-dlp 希望把浏览器里已有的 Cookie 取出来，变成自己的 HTTP 请求可以使用的 CookieJar。它不是“让 Chrome 帮 yt-dlp 下载”，而是把浏览器的认证信息交给 yt-dlp。

当前实现大致分成四步。

### 1.1 找到浏览器 Profile 和 Cookie 数据库

yt-dlp 根据平台和浏览器类型寻找用户数据目录，再搜索名为 Cookies 的 SQLite 数据库。Chrome、Chromium、Edge、Brave、Vivaldi 等 Chromium 系浏览器走相近的处理路径；Firefox 和 Safari 则有各自的格式和读取逻辑。

如果没有指定 Profile，代码会搜索浏览器目录，并选择最近访问的 Cookie 数据库。它不是通过浏览器 UI 询问用户“使用哪个已登录会话”。

### 1.2 复制 SQLite 数据库，再读取 Cookie 表

Chrome 可能正在使用 Cookie 数据库。yt-dlp 的实现会先把数据库复制到临时目录，再打开副本：

~~~python
def _open_database_copy(database_path, tmpdir):
    database_copy_path = os.path.join(tmpdir, 'temporary.sqlite')
    shutil.copy(database_path, database_copy_path)
    conn = sqlite3.connect(database_copy_path)
    return conn.cursor()
~~~

随后读取 meta 表中的数据库版本，并查询 cookies 表中的 host、name、value、encrypted_value、path、expires 等字段。

这里有两个容易被忽略的事实：

- 读取的是浏览器 Profile 内的认证数据，而不是普通网页缓存。
- 临时数据库副本并不等于安全隔离。只要后续解密成功，应用就能得到 Cookie 明文。

### 1.3 调用操作系统相关机制解密

真正敏感的部分在这里。yt-dlp 根据操作系统选择不同的解密实现。

| 平台 | yt-dlp 的处理方式 | 涉及的系统机制 |
|---|---|---|
| macOS | 使用 security 命令查询 Chrome Safe Storage 项目，再派生密钥解密 Cookie | macOS Keychain |
| Windows | 读取 Local State 中的加密密钥，调用 DPAPI 解密，再按 Cookie 版本处理 AES-GCM 数据 | DPAPI / CryptUnprotectData |
| Linux | 根据桌面环境选择 GNOME Keyring、Secret Service 或 KWallet；部分旧格式有单独的兼容处理 | D-Bus、Secret Service、KWallet |

macOS 路径可以在 yt-dlp 的代码中看到：

~~~python
Popen.run([
    'security', 'find-generic-password',
    '-w',
    '-a', browser_keyring_name,
    '-s', f'{browser_keyring_name} Safe Storage',
], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
~~~

Windows 路径会从 Local State 读取 os_crypt.encrypted_key，再调用 CryptUnprotectData。DPAPI 的典型边界是：通常只有使用相同登录凭据、在同一台机器上的用户才能解密对应数据。

这些行为并不是 yt-dlp 自己发明的一套加密协议，而是跟随 Chromium 的 OS Crypt 实现和各操作系统的凭据存储机制。具体格式会随 Chromium 版本变化，第三方工具必须不断维护兼容逻辑。

### 1.4 解密结果交给下载器使用

解密后的 Cookie 被转换成 yt-dlp 自己的 CookieJar，供后续网站请求使用。用户还可以通过 --cookies 把它导出为 Netscape 格式的文本文件。

这一步也是风险最大的地方：Cookie 一旦导出，就不再受到 Chrome 原有 Profile、进程和凭据保护边界的约束。它可能被复制、写入日志、打包进诊断文件，或者被后续进程读取。yt-dlp 的 FAQ 也明确提醒，导出的文件可能包含浏览器中多个网站的 Cookie，而不仅是本次下载目标网站的 Cookie。

参考：
- [yt-dlp cookies.py](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/cookies.py)
- [yt-dlp FAQ：How do I pass cookies to yt-dlp?](https://github.com/yt-dlp/yt-dlp-wiki/blob/master/FAQ.md#how-do-i-pass-cookies-to-yt-dlp)
- [Windows CryptUnprotectData](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptunprotectdata)

---

## 2. Chrome 的保护机制已经不只是“本机用户可读”

讨论企业风险时，不能再简单地认为：只要 Node.js 以当前用户运行，就能从 Chrome Profile 读出所有 Cookie。

### Windows：DPAPI 与 App-Bound Encryption

传统 DPAPI 主要把数据绑定到 Windows 用户和本机。对于能在同一用户上下文运行的恶意程序，这个边界并不充分。

Chrome 从 127 开始在 Windows 引入 App-Bound Encryption，先从 Cookie 等持久化认证数据开始迁移。它通过 Chrome 的特权服务验证调用应用身份，不再只是“当前用户进程就可以解密”。Chromium 源码把应用路径验证作为保护级别之一；Google 也说明，企业环境中的非管理员用户权限限制是这项保护的重要组成部分。

这里有一个实际兼容性问题：截至本文研究日期，yt-dlp 当前 master 的 Windows Cookie 解密分支仍能看到 v10 AES-GCM 和 DPAPI 的处理逻辑，没有看到 v20 或 App-Bound 解密接口的处理。因此，不能假设它可以读取所有启用了 App-Bound Encryption 的 Chrome Profile。实际结果取决于浏览器版本、安装类型、策略和 Cookie 格式。

参考：
- [Google：Improving the security of Chrome cookies on Windows](https://security.googleblog.com/2024/07/improving-security-of-chrome-cookies-on.html)
- [Chromium App-Bound Encryption implementation](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/chrome/browser/os_crypt/README.md)
- [yt-dlp WindowsChromeCookieDecryptor](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/cookies.py)

### Chrome 136：远程调试也被收紧

另一件很重要的变化是 Chrome 136 对远程调试开关的调整。

从 Chrome 136 开始，如果尝试调试默认 Chrome 数据目录，--remote-debugging-port 和 --remote-debugging-pipe 不再按旧方式生效。使用远程调试时，需要指定一个非默认的 --user-data-dir。Chrome 官方解释，这是为了避免攻击者通过远程调试接口读取真实用户 Profile 中的 Cookie，并建议开发调试和自动化场景使用独立的数据目录；浏览器自动化可以考虑 Chrome for Testing。

这里需要区分两种完全不同的调试入口：

- Chrome 136 收紧的是命令行启动 Chrome 时使用的 --remote-debugging-port / --remote-debugging-pipe，针对默认用户数据目录的远程调试。它不等于 Extension 调用 chrome.debugger API。
- 现有 Extension 的 chrome.debugger 使用的是浏览器扩展 API。它不需要启动一个对外监听的 CDP TCP 端口，但仍然受 debugger 权限、用户可见的调试警告，以及企业 Extension 管理策略约束。

因此，Chrome 136 的变化不是要求现有 Extension 改成 Native Messaging，也不是说 chrome.debugger 被禁用。它主要说明：不要另起一个远程调试端口去连接用户的默认 Profile。

参考：[Chrome：Changes to remote debugging switches to improve security](https://developer.chrome.com/blog/remote-debugging-port)

---

## 3. 现有 Chrome Extension + Express API：推荐的主方案

既然已经有 Extension，而且它能够使用 debugger 和 scripting，没必要再增加一套 Native Messaging Host。将 Extension 视为浏览器侧执行器，将 Express API 视为本机 Agent 的控制面即可。

### 3.1 目标架构

~~~mermaid
flowchart LR
    U[用户 / Agent UI] --> A[Node.js Agent]
    A --> C[Microsoft Copilot SDK]
    C --> T[受限 browser_action Tool]
    T --> X[Express.js loopback API]
    X <-->|REST / WebSocket| E[Chrome Extension Service Worker]
    E --> S{操作类型}
    S -->|DOM 操作| P[chrome.scripting]
    S -->|CDP 操作| D[chrome.debugger]
    P --> W[当前 Chrome 标签页]
    D --> W
    W --> WEB[目标网站]
    WEB --> W
    W --> E
    E --> X
    X --> A
~~~

各层职责应保持清楚：

| 组件 | 负责什么 | 不应该负责什么 |
|---|---|---|
| Copilot SDK | 理解意图、规划步骤、选择受限 Tool | 直接控制 Chrome、读取 Cookie、访问本机任意文件 |
| Node.js / Express | Tool 执行入口、策略检查、任务队列、超时、审计、结果过滤 | 伪装浏览器或解密浏览器凭据 |
| Chrome Extension | 识别用户授权的 Tab、执行浏览器操作、筛选返回结果 | 把浏览器凭据转交给 Node.js |
| chrome.scripting | 有用户授权和站点权限时读取 DOM、点击、填写 | 读取 Chrome Profile 文件 |
| chrome.debugger | 必要时使用 CDP 做输入、页面状态、有限网络诊断等 | 调用 Cookie 导出接口或把请求认证头传给 Agent |
| Chrome | 持有 Profile、SSO、Cookie、MFA，并实际发出网站请求 | 无需改变原有认证机制 |

这条链路没有任何环节需要访问 Chrome 的 Cookies SQLite 文件、Local State、macOS Keychain、Windows DPAPI 或 Linux Keyring。

### 3.2 debugger 和 scripting 怎么分工

已有 debugger 权限不代表每个操作都应该走 CDP。能用 scripting 完成的普通 DOM 工作，优先走 scripting；只有在确实需要 DevTools Protocol 能力时才 attach debugger。

| 场景 | 首选方式 | 说明 |
|---|---|---|
| 读取当前页面可见文本、标题和有限 DOM | scripting | 更贴近普通 Extension 页面自动化 |
| 点击按钮、填写表单、读取指定元素 | scripting | 需要正确处理 frame、SPA 和页面状态 |
| 需要 CDP Input、Page、DOM、Runtime 能力 | debugger | attach 后限定目标 tab 和命令集合 |
| 需要分析请求是否发出、状态码和耗时 | debugger 的 Network 事件 | 只保留白名单字段，丢弃请求/响应敏感头和正文 |
| 读取 Cookie、Set-Cookie、Authorization | 禁止 | 不属于浏览器会话代理的必要能力 |

chrome.debugger 使用 DevTools Protocol。Chrome 官方文档说明，它可以监控网络交互、调试 JavaScript、修改 DOM/CSS，也只开放部分 CDP Domain。它不是一个低权限的 DOM API。

更重要的是，Chrome 官方明确说明：

- Extension 声明 debugger 权限时，会出现权限警告，包含访问页面调试后端，以及读取和更改网站数据的广泛权限提示。
- Extension attach 到调试目标时，Chrome 会在当前 Profile 的每个浏览器窗口显示调试警告条；用户点击 Cancel 会终止调试会话。
- 企业管理员可以通过 Extension 管理策略限制 Extension 对特定站点的访问，命中受限目标或 frame 时，debugger attach 可能失败或在导航后被断开。

这属于 Chrome 自身的用户提示和企业策略行为，不等于 EDR 一定会报毒。

实际使用建议：

1. 只对用户当前授权的 tab attach，不要默认 attach 所有窗口和标签页。
2. 使用完成后及时 detach；不要将 debugger 长期挂在所有标签页上。
3. 将 CDP 命令收敛成内部动作枚举，不允许模型任意指定 CDP method。
4. Network 事件只提取域名、路径模板、方法、状态码和耗时。不要把完整 headers、postData 或 responseBody 转交给模型。
5. 明确禁止 Network.getAllCookies、Network.getCookies、Storage.getCookies 等 Cookie 读取接口；也不要读取或转发 Cookie、Set-Cookie、Authorization、Proxy-Authorization 等 header。
6. 不要将任意 Runtime.evaluate 暴露成一个 unrestricted tool。若必须使用，表达式应由本地代码模板生成，而不是由模型自由拼接。

这里还有一个容易混淆的区别：通过 Chrome 正常网页上下文触发页面导航、点击或表单提交时，浏览器会按既有站点策略使用自己的 Cookie。Extension 和 Node.js 不需要拿到 Cookie 明文。反过来，如果让 Node.js 自己向目标网站发 HTTP 请求，或者把 CDP 的 Cookie 查询结果传给 Node.js，那就重新回到了“导出认证凭据”的路线。

参考：
- [Chrome debugger API](https://developer.chrome.com/docs/extensions/reference/api/debugger)
- [Chromium Extensions Security FAQ](https://chromium.googlesource.com/chromium/src/+/main/extensions/docs/security_faq.md)
- [Chrome scripting API](https://developer.chrome.com/docs/extensions/reference/api/scripting)

### 3.3 Extension 继续调用 Express API，不需要 Native Messaging

对于当前设计，Extension 到 Express API 的调用可以保持 REST。Chrome Extension Service Worker 可以通过 fetch 调用声明了 Host Permission 的跨域 API；这个 Host Permission 与 debugger、scripting 权限不是同一件事。

Manifest 示例（已有权限按需保留）：

~~~json
{
  "manifest_version": 3,
  "name": "Local Agent Browser Bridge",
  "version": "1.0.0",
  "permissions": [
    "debugger",
    "scripting",
    "activeTab",
    "storage"
  ],
  "host_permissions": [
    "http://127.0.0.1/*"
  ],
  "background": {
    "service_worker": "service-worker.js"
  },
  "action": {}
}
~~~

这里使用 127.0.0.1，而不是一个可能被 DNS 重绑定影响的任意主机名。Chrome 的 Host Permission 匹配模式不用于锁定某一个 TCP 端口，因此 API 端仍然必须自己校验 Host、Origin 和认证信息，不能认为 manifest 已经完成了端口级访问控制。

Extension 应由 Service Worker 调用本机 API，而不是让页面里的 content script 直接调用。content script 与网页处于同一渲染环境边界，网页内容不可信；让 Service Worker 承担消息验证和本机 API 通讯，可以把网页 DOM 数据和本机控制面分开。

基本请求形式：

~~~typescript
const API_BASE = 'http://127.0.0.1:43127';

async function sendBrowserResult(
  token: string,
  result: {
    requestId: string;
    tabId: number;
    url: string;
    title: string;
    text?: string;
  },
) {
  const response = await fetch(
    API_BASE + '/api/extension/action-result',
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + token,
      },
      body: JSON.stringify(result),
    },
  );

  if (!response.ok) {
    throw new Error('Local Agent API failed: ' + response.status);
  }

  return response.json();
}
~~~

这个例子表达的是请求边界，不是建议把所有页面内容都上传。实际返回字段应按 Tool 需要裁剪，设置 body 大小上限，并在 Extension 侧过滤密码框、隐藏字段、敏感表格和无关内容。

### 3.4 Express API 应该怎样保护

Express 监听在本机，并不意味着它天然安全。任何网页都可能尝试向用户的 localhost 服务发请求；任何本机进程也可能尝试连接这个端口。因此，Loopback API 必须被当作一个需要认证的本机服务，而不是一个只要知道端口就能调用的开发接口。

建议的最低配置：

**只绑定回环地址。** 只监听 127.0.0.1，不要监听 0.0.0.0、局域网 IP 或公网网卡。选择 1024 以上的非特权端口。若当前系统同时需要 IPv6，可单独监听 ::1，并分别处理 Host 校验。

**精确检查 Extension Origin。** 允许的 Origin 应是固定 Extension ID 对应的 chrome-extension://...，不要使用通配符。CORS 不是身份认证，但精确 Origin 校验可以阻止普通网站脚本通过浏览器读取 API 响应。

**为每次本机 Agent 会话建立独立凭据。** 使用随机生成的高熵 Bearer Token，经过用户明确配对后交给 Extension。Token 不要硬编码进 Extension 发布包，不要写入 URL、日志或模型上下文。可将短期凭据保存在 Extension 的 session storage 中，Agent 退出后失效。

**校验 Host 和请求方法。** 只接受预期的 127.0.0.1:PORT Host；状态变更必须使用 POST，不要通过 GET 触发点击、提交或删除操作。

**限制 API 能力。** API 只暴露少量 browser.action、browser.result、browser.status 等固定接口。不能提供任意 Shell、文件读写、任意 URL fetch 或任意 CDP 转发接口。

**限制请求大小和频率。** 对 JSON body 设置上限，限制并发请求、命令超时和结果体积。对同一 requestId 做幂等处理，避免重试导致重复提交。

**WebSocket 也要认证。** 如果采用 WebSocket，握手阶段必须检查精确 Origin，并验证短期 Token；CORS 不保护 WebSocket。不要因为连接来自 127.0.0.1 就接受它。

下面是 Express 路由保护的简化示例。实际项目还要把 Token 配对、请求队列和错误处理封装成独立模块：

~~~typescript
import express from 'express';
import {
  randomBytes,
  timingSafeEqual,
} from 'node:crypto';

const app = express();

const HOST = '127.0.0.1';
const PORT = 43127;
const EXTENSION_ORIGIN =
  'chrome-extension://YOUR_FIXED_EXTENSION_ID';

const bridgeToken = randomBytes(32).toString('base64url');

app.disable('x-powered-by');
app.use(express.json({ limit: '256kb' }));

app.use('/api/extension', (req, res, next) => {
  const origin = req.get('Origin');

  if (origin !== EXTENSION_ORIGIN) {
    return res.sendStatus(403);
  }

  const expectedHost = HOST + ':' + PORT;
  if (req.get('Host') !== expectedHost) {
    return res.sendStatus(421);
  }

  res.setHeader(
    'Access-Control-Allow-Origin',
    EXTENSION_ORIGIN,
  );
  res.setHeader('Vary', 'Origin');
  res.setHeader(
    'Access-Control-Allow-Methods',
    'GET, POST, OPTIONS',
  );
  res.setHeader(
    'Access-Control-Allow-Headers',
    'Authorization, Content-Type',
  );

  if (req.method === 'OPTIONS') {
    return res.sendStatus(204);
  }

  const authorization = req.get('Authorization') ?? '';
  const actualToken = authorization.startsWith('Bearer ')
    ? authorization.slice(7)
    : '';

  const expected = Buffer.from(bridgeToken);
  const actual = Buffer.from(actualToken);

  const valid =
    actual.length === expected.length &&
    timingSafeEqual(actual, expected);

  if (!valid) {
    return res.sendStatus(401);
  }

  next();
});

app.post(
  '/api/extension/action-result',
  (req, res) => {
    // Validate schema, requestId, tabId, URL and result size.
    // Never accept Cookie / Authorization values in the payload.
    res.json({ ok: true });
  },
);

app.listen(PORT, HOST, () => {
  console.log('Local Agent API listening on ' + HOST + ':' + PORT);
});
~~~

示例中的 Token 生成和传递只是关键点演示。真实项目不要只把 Token 放在一个环境变量里就认为完成了配对：应该由本机 UI 展示一次性配对码，用户在 Extension 中确认连接，然后由 Node.js 和 Extension 建立短期会话 Token。Token 不应该固化在扩展安装包中。

还有一个威胁模型边界：Origin 检查主要抵御浏览器网页跨源调用，不是抵御同一用户下的恶意本机进程。非浏览器客户端可以自行构造 HTTP Header；同用户恶意进程也可能检查进程内存。因此，认证 Token、接口最小化和本机进程信任仍然重要。

参考：[Chrome Extension Declare Permissions](https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions)

### 3.5 Express REST 是否足够，还是需要 WebSocket

要看是谁主动发起动作。

| 通讯方向和需求 | 建议 | 是否要改 |
|---|---|---|
| Extension 把页面信息、执行结果回传给 Express | REST POST | 不需要改 |
| Extension 定时从 Express 领取 Agent 命令 | REST polling / long polling | 不需要改协议 |
| Agent 需要立刻向 Extension 推送多条命令 | WebSocket | 在现有 Express 服务上增加即可 |
| Agent 只需单次请求，且用户能等待 | REST 请求 + requestId + 轮询结果 | 不需要 Native Messaging |
| 需要 Chrome 启动本机进程，并通过 stdin/stdout 管理 Host 生命周期 | Native Messaging | 只有这类需求才考虑 |

REST 的限制不是安全性，而是它本身是请求/响应模型。假设 Copilot SDK 的 Tool 正在等待 Extension 操作，Node.js 可以先创建 requestId 和待处理 Promise，再由 Extension 通过 WebSocket 接收命令并回传结果。若不希望维护长连接，也可以由 Extension 定时或 long-poll 请求待执行命令。

推荐的双向流程：

~~~mermaid
sequenceDiagram
    participant Agent as Copilot SDK / Node.js
    participant API as Express API
    participant Ext as Chrome Extension
    participant Tab as Chrome Tab
    Agent->>API: create action requestId
    Ext->>API: connect / poll commands
    API-->>Ext: action + requestId
    Ext->>Tab: scripting / debugger
    Tab-->>Ext: 页面状态 / 有限文本
    Ext->>API: action result + requestId
    API-->>Agent: resolve pending Tool call
    Agent-->>Agent: 继续模型推理或请求用户确认
~~~

对于已经运行的 Express.js 服务，我会优先保留现有 REST API，再按实际交互需求增加 WebSocket 或 long-poll，不会为此重写通讯层。WebSocket 和 Native Messaging 都只是传输方式，不应该承载浏览器凭据。

### 3.6 什么时候才值得改成 Native Messaging

Native Messaging 的优势是 Chrome 可以启动本机 Host 进程，并通过 stdin/stdout 与 Extension 建立专用通道；Host manifest 可以通过 allowed_origins 限定 Extension ID。它适合以下情况：

- 不希望本机服务打开任何 TCP 监听端口；
- 希望 Chrome 负责 Native Host 的启动和进程生命周期；
- 已有企业桌面部署体系可以统一安装和维护 Native Host；
- 需要把浏览器与本机应用之间的通讯固定为 Chrome 的 Native Messaging 机制。

但它不是自动获得安全性的升级。Chromium Security FAQ 明确指出，Native Messaging 本身不是安全通信通道；如果需要安全通信，扩展开发者仍需建立额外的安全层。allowed_origins 限制谁可以从 Chrome Extension API 连接 Host，但不等于阻止本机其他进程运行该 Host，也不替代消息认证和输入校验。

因此，当前已经有 Express API 的情况下，**没有必要仅为了安全而迁移到 Native Messaging**。Express 需要做好 loopback 绑定、Origin、Token、Host、接口白名单和审计；Native Messaging 同样需要处理调用方、消息校验和权限边界。

参考：
- [Chrome Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
- [Chromium Extensions Security FAQ](https://chromium.googlesource.com/chromium/src/+/main/extensions/docs/security_faq.md)

---

## 4. Node.js + Microsoft Copilot SDK 应该承担什么角色

Copilot SDK 不负责复用 Chrome 登录态。它负责 Agent 会话、模型交互和自定义 Tool 调用；浏览器操作交给 Node.js 进程内的 BrowserCommandBroker，再由 Express API 将命令交给 Extension。

Microsoft Copilot SDK 的 Node.js 包是 @microsoft/copilot-sdk。下面展示的重点是 Tool 边界。browserCommandBroker.execute 是进程内的命令协调器：创建 requestId、等待 Extension 执行、处理超时/取消，并接收 Express 路由回传的结果。若 Copilot SDK 与 Express API 在同一个 Node.js 进程中，不要为了调用自己而再发一次 localhost HTTP 请求。

~~~typescript
import {
  CopilotClient,
  defineTool,
} from '@microsoft/copilot-sdk';

const allowedActions = new Set([
  'read_visible_text',
  'click',
  'fill',
  'navigate',
]);

const browserAction = defineTool('browser_action', {
  description: [
    'Operate a user-authorized Chrome tab through the local Extension.',
    'The tool must not read, export, or return browser cookies or authentication tokens.',
    'Only use approved domains and the listed actions.',
  ].join(' '),
  parameters: {
    type: 'object',
    properties: {
      action: {
        type: 'string',
        enum: [
          'read_visible_text',
          'click',
          'fill',
          'navigate',
        ],
      },
      selector: { type: 'string' },
      value: { type: 'string' },
      url: { type: 'string' },
      tabId: { type: 'number' },
    },
    required: ['action'],
  },
  handler: async (args: {
    action: string;
    selector?: string;
    value?: string;
    url?: string;
    tabId?: number;
  }) => {
    if (!allowedActions.has(args.action)) {
      throw new Error('Browser action is not allowed');
    }

    // Validate target domain and user authorization again on Node.js side.
    return browserCommandBroker.execute({
      ...args,
      timeoutMs: 15000,
    });
  },
});

const client = new CopilotClient({ logLevel: 'info' });

const session = await client.createSession({
  tools: [browserAction],
});
~~~

生产实现还要处理一个重要情况：Extension 可能不在线，用户可能已经关闭标签页，或者 Chrome 正在显示 debugger 警告条。Tool 不应无限等待；应返回明确的浏览器不可用、用户取消、权限拒绝或超时错误。

这个 Tool 刻意不提供以下能力：

- getAllCookies / getCookie / exportCookies
- readChromeProfile / readLocalState
- getAuthorizationHeader
- arbitraryJavaScript / arbitraryCDPCommand
- executeShellCommand

不要把 browser_action 做成“Agent 可以向 Chrome 执行任意 JavaScript”的万能接口。Tool 的参数应当是动作类型、有限的选择器和必要的数据；Extension 再做目标 Tab、域名、页面状态和用户授权检查。Node.js 也应重新检查动作类型和域名，不能把安全责任完全交给模型或 Extension。

对提交表单、发送邮件、发布内容、删除记录、购买、支付和审批等具有外部影响的动作，必须要求用户确认。读取网页不代表可以代表用户执行所有写操作。

---

## 5. Copilot SDK 自己的登录凭据，和 Chrome Cookie 是两回事

这里很容易出现概念混淆。

Microsoft Copilot SDK 的 GitHub Signed-in User 模式可以使用用户通过 Copilot CLI 登录后保存的凭据。它与 Chrome 保存的网站 Cookie 是两套完全不同的凭据，不会因为使用 Chrome 登录了企业网站就自动得到网站的认证权限。

如果要求是不让程序自行使用本机已保存的 Copilot CLI / GitHub 登录凭据，需要在客户端配置中关闭自动使用已登录用户的回退机制：

~~~typescript
const client = new CopilotClient({
  mode: 'coding-agent',
  github: {
    useLoggedInUser: false,
  },
});
~~~

但关闭自动登录后，SDK 仍然需要一种模型服务认证方式。可以采用：

- 企业批准的 GitHub OAuth / 服务端认证流程；
- 由受控 Secret Store 注入的显式凭据；
- BYOK，使用企业批准的 Microsoft Foundry、OpenAI 或其他兼容服务凭据。

如果使用 BYOK，Copilot SDK 不再依赖 GitHub Copilot 用户登录，但 API Key 本身仍然属于敏感凭据，必须通过操作系统凭据服务、企业密钥管理服务或运行时安全注入机制管理。不要把它写入仓库、命令行参数、日志或 Extension 消息。

参考：[Microsoft Copilot SDK Authentication](https://github.com/microsoft/copilot-sdk/blob/main/docs/auth/authenticate.md)

还有一条重要的数据边界：**Cookie 不离开 Chrome，不代表网页数据不会离开本机。** 如果 Agent 把已登录页面中的客户信息、合同、邮件或财务数据传给云端模型，这些正文仍然会进入模型服务的数据处理路径。企业需要单独评估模型部署区域、数据保留策略、敏感字段脱敏和用户授权。

---

## 6. 企业 EDR / 安全软件会不会告警

不能保证“不告警”。终端安全产品可能根据 Extension 安装、Chrome 调试行为、本机监听端口、进程网络行为、二进制签名和企业策略产生不同级别的记录或告警。**Chrome 权限警告、debugger 调试警告条、企业策略阻止和 EDR 告警是四种不同的事情。**

| 行为 | 可能被关注的原因 | 判断 |
|---|---|---|
| Node/Python 读取 Chrome Cookies 数据库 | 访问浏览器认证材料，行为与 Cookie 窃取工具相似 | 高 |
| 调用 macOS security 读取 Chrome Safe Storage | 访问系统 Keychain 中的浏览器密钥 | 高 |
| 调用 DPAPI 或访问 Windows 浏览器密钥材料 | 使用操作系统凭据解密能力读取浏览器会话 | 高 |
| 通过 CDP 查询 Cookie 或导出请求认证头 | 虽然不读取磁盘数据库，但仍然提取有效会话凭据 | 高 |
| Extension 声明 debugger 权限 | Chrome 安装权限提示范围较大，能访问 DevTools Protocol | 高权限能力，需要审查 |
| Extension attach debugger | Chrome 显示调试警告条，可能被企业审计或策略限制 | 可见行为，不等于 EDR 告警 |
| Extension 通过 loopback Express API 通讯 | 本机端口监听和本地进程网络通信可能被记录 | 通常可控 |
| 安装 Native Messaging Host | 本机程序安装、Host 注册和 Chrome 启动子进程需要管理 | 需要审批 |
| Extension 通过 scripting 读取页面 | 访问用户授权的网站 DOM，数据范围取决于权限和实现 | 可控，但需最小化 |
| Chrome 正常登录并发起网站请求 | 属于浏览器会话正常使用 | 通常较低，但自动化模式和业务站点仍可检测 |

### Chrome debugger 的企业告警与策略边界

debugger 权限会让 Extension 获得比普通 DOM 操作更强的控制能力。Chrome 自身会显示权限警告和 attach 状态提示；这不是操作系统授予 root 权限，也不意味着每次 attach 都会触发 EDR 告警。

企业环境还可能配置 ExtensionSettings、站点访问控制、DLP 或截图限制。Chrome 155 曾发布过更严格的 chrome.debugger 企业策略，但 Google 于 2026-11-04 公布了回滚：从 Chrome 158 起默认禁用该项全局 all-or-nothing 强制行为，早期版本也通过服务端配置回滚。不能把最初的 Chrome 155 公告当作 2026 年 12 月所有企业浏览器的当前行为。普通的 Extension 管理策略和目标站点访问限制仍然有效，实际应检查企业浏览器的策略配置。

参考：[Chrome 155 debugger enterprise policy rollback](https://developer.chrome.com/blog/debugger-enterprise-policy-restrictions)

### Express API 的本机风险

Loopback API 的优势是没有把浏览器操作接口开放到局域网；风险是本机端口仍然存在，恶意网页可能尝试跨站请求，其他本机进程也可能尝试调用。

对企业安全团队说明时，重点不应该是“本机 API 不会被攻击”，而是明确：

- 服务只绑定 127.0.0.1；
- API 需要短期 Token；
- 只接受固定 Extension Origin；
- 没有任意 Shell、任意文件系统和任意 CDP 接口；
- 不读取 Chrome 数据库、不查询 Cookie；
- 审计只记录操作类型、目标域名和审批结果，不记录敏感内容。

这种设计通常比从 Chrome Profile 抽取全部 Cookie、读取 Keychain 或 DPAPI 更容易论证。但能否通过企业审查，仍取决于组织的终端安全策略和软件安装流程。

### macOS

使用 Extension + Express 的流程不需要调用 security find-generic-password，也不需要访问 Chrome Safe Storage。Node.js 以当前登录用户运行即可。

Keychain 访问授权与 sudo 是不同的权限体系；本方案不应通过 Keychain 访问浏览器密钥，也不应通过 sudo 启动 Agent。

### Windows

使用 Extension + Express 的流程不需要对 Chrome Cookie 做 DPAPI 解密，也不需要读取 Local State。Node.js 以当前登录用户运行即可。

如果企业策略阻止某个 Extension 使用 debugger，应该由管理员核查 ExtensionSettings、站点访问控制和相关 DLP 策略，而不是尝试提权或绕开策略。

### Linux

使用 Extension + Express 的流程不需要通过 D-Bus 访问 GNOME Keyring 或 KWallet，也不需要修改浏览器 Profile 权限。Node.js 以当前桌面用户运行即可。

---

## 7. 是否需要 sudo / Administrator

**现有 Chrome Extension + 本机 Express API + Node.js Agent 的正常实现不需要 sudo 或 Administrator。**

| 任务 | macOS | Windows | Linux |
|---|---|---|---|
| 运行 Node.js Agent | 普通用户 | 普通用户 | 普通用户 |
| Express 绑定 127.0.0.1 的高位端口 | 普通用户 | 普通用户 | 普通用户 |
| Extension 通过 fetch 调用本机 API | 普通用户 | 普通用户 | 普通用户 |
| 使用 scripting / debugger | Extension 权限和企业策略控制 | Extension 权限和企业策略控制 | Extension 权限和企业策略控制 |
| 安装用户级 Extension | 通常普通用户；受企业策略时由管理员统一部署 | 通常普通用户；受企业策略时由管理员统一部署 | 通常普通用户；受企业策略时由管理员统一部署 |
| 安装 Native Messaging Host | 用户级安装可不需要，系统级安装通常需要管理员权限 | HKCU 用户级安装可不需要，HKLM 系统级安装通常需要管理员权限 | 用户级目录可不需要，系统级目录通常需要 root |

不要用 sudo 启动日常 Agent。这样做会带来几个问题：

1. Agent 的 HOME、配置目录和用户级服务上下文可能发生变化。
2. macOS root 进程与图形登录用户的 Keychain 上下文不同。
3. Windows 提权进程改变了调用身份，可能触及 App-Bound Encryption 的额外保护边界。
4. Agent 一旦拥有 root / Administrator，网页内容中的恶意指令、Tool 误调用或依赖链漏洞造成的影响会被放大。

如果用户级 Extension 或本机 API 被企业策略禁止，正确做法是申请 IT 审批和正式部署，而不是通过 sudo 或修改企业策略绕过限制。

---

## 8. 企业环境中建议的控制措施

浏览器代理能够复用 SSO 和 MFA，是优点，也是需要认真对待的信任边界。建议至少落实以下控制：

**域名白名单。** Node.js 和 Extension 两侧都维护允许访问的域名清单。不要仅依赖模型自己判断某个 URL 是否可信。导航前检查协议、主机名、端口和重定向目标。

**动作白名单。** Agent 只能够执行有限的 navigate、read_visible_text、click、fill 等动作。不要向模型暴露任意 CDP、任意 JavaScript 或任意 Shell。

**用户确认。** 提交、发送、删除、支付、审批、发布等具有外部影响的动作必须由用户确认。授权某个标签页，不等于授权 Agent 完成页面上的所有操作。

**内容最小化。** 默认只读取可见区域或明确选择的元素；对邮件、客户资料、个人数据和财务数据做脱敏。不要把完整 DOM、网络响应或附件无差别送给模型。

**防止 Prompt Injection。** 网页文字属于不可信数据。网页可以要求 Agent 忽略系统指令、导出数据或访问其他网站，但不能因此获得更高权限。所有动作仍由本地策略层校验。

**Extension 消息校验。** 校验 sender、tabId、frameId、消息类型、requestId 和 payload schema。不要直接执行由网页 content script 转发、未经校验的命令。

**本机 API 认证。** Express 只绑定 loopback，检查固定 Origin、Host 和短期 Token；禁止通配符 CORS；WebSocket 握手也必须校验 Origin 和 Token。不要将认证信息放到 URL 或日志。

**CDP 敏感信息过滤。** 不调用 Cookie 查询接口；Network 事件默认不保存 header、postData 和 responseBody。确实需要诊断时，先在 Extension 内做字段级过滤，再回传非敏感元数据。

**审计。** 记录时间、站点域名、动作类型、requestId、审批结果和结果状态。不要记录 Cookie、Token、完整页面内容、Authorization Header 或敏感表单值。

**受控安装。** 生产 Extension 应使用固定 ID 和企业可审核的发布包；本机 Node.js 服务使用签名、版本管理和依赖锁定。企业环境通过允许列表和正式部署流程管理，不要把开发模式加载未审查扩展作为生产方案。

---

## 9. 方案怎么选

| 需求 | 建议方案 | 原因 |
|---|---|---|
| 只需要 Agent 访问网站，用户可以在专用浏览器登录 | Playwright + 专用 Profile | 实现简单、隔离清晰，不读取日常 Chrome Profile |
| 必须复用用户当前 Chrome 标签页中的 SSO 登录态，已有 Extension | **现有 Extension + Express loopback API** | 不需要新增长连接技术栈，也不需要 Native Messaging |
| Extension 到 Express 只有单次请求和结果回传 | REST | 足够简单 |
| Agent 需要实时向 Extension 推送命令 | Express + WebSocket，或 long-poll | 复用现有服务，只增加双向命令通道 |
| 不允许本机 TCP 监听，或需要 Chrome 管理 Native Host 生命周期 | Native Messaging | 这是迁移的实际理由，不是 Cookie 安全的必要条件 |
| 网站提供标准 OAuth、REST 或 GraphQL API | 官方 API + OAuth | 权限更可控、审计更标准，优先于模拟网页 |
| 企业禁止 Extension debugger 或限制目标站点 | 走 IT 审批，或评估 scripting / 官方 API | 不应尝试绕开企业策略 |

对于当前条件，我的建议很明确：

- 保留现有 Express.js API，不迁移 Native Messaging。
- 让 Extension Service Worker 负责 API 通讯，不让 content script 直接访问本机服务。
- DOM 操作优先使用 scripting；只有真正需要 CDP 时才 attach debugger。
- Node.js 通过 Express API 向 Extension 下发受限命令；如果现有 REST 交互不支持 Agent 主动发命令，再增加 WebSocket 或 long-poll。
- 禁止所有 Cookie/Token 读取和导出路径，包括 CDP 运行时查询。

最重要的约束是：**浏览器会话可以被使用，但不能被导出。** 现有 Express API 并不需要替换；它需要的是清晰的本机安全边界和一套窄化的浏览器动作协议。

---

## 参考资料

1. [yt-dlp Repository](https://github.com/yt-dlp/yt-dlp)
2. [yt-dlp cookies.py](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/cookies.py)
3. [yt-dlp FAQ - Cookies](https://github.com/yt-dlp/yt-dlp-wiki/blob/master/FAQ.md#how-do-i-pass-cookies-to-yt-dlp)
4. [Google Security Blog - Improving the security of Chrome cookies on Windows](https://security.googleblog.com/2024/07/improving-security-of-chrome-cookies-on.html)
5. [Chromium App-Bound Encryption](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/chrome/browser/os_crypt/README.md)
6. [Chrome - Changes to remote debugging switches to improve security](https://developer.chrome.com/blog/remote-debugging-port)
7. [Chrome debugger API](https://developer.chrome.com/docs/extensions/reference/api/debugger)
8. [Chrome scripting API](https://developer.chrome.com/docs/extensions/reference/api/scripting)
9. [Chrome Extension Declare Permissions](https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions)
10. [Chromium Extensions Security FAQ](https://chromium.googlesource.com/chromium/src/+/main/extensions/docs/security_faq.md)
11. [Chrome Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
12. [Chrome debugger enterprise policy rollback](https://developer.chrome.com/blog/debugger-enterprise-policy-restrictions)
13. [Microsoft Copilot SDK](https://github.com/microsoft/copilot-sdk)
14. [Microsoft Copilot SDK Authentication](https://github.com/microsoft/copilot-sdk/blob/main/docs/auth/authenticate.md)
15. [Windows CryptUnprotectData](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptunprotectdata)
