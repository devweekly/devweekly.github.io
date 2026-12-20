# 不解密浏览器 Cookie 的本机 Agent：Node.js、Microsoft Copilot SDK 与 Chrome 会话复用

> 研究日期：2026-12-20  
> 状态：技术方案与企业端点安全分析  
> 范围：yt-dlp 的 cookies-from-browser 实现、Chrome 会话复用、Node.js + Microsoft Copilot SDK、本机权限与 EDR 告警

## 先说结论

本机 Agent 想使用用户已经登录的网站，不代表必须读取 Chrome 的 Cookie，更不应该默认去解密浏览器数据库。

需要区分两个目标：

- **把浏览器凭据拿出来，交给 Node.js 使用**：这就是 yt-dlp 的 cookies-from-browser 路线。它需要读取 Cookie 数据库，并调用操作系统的凭据保护机制解密，最后让应用自己持有 Cookie。
- **让已经登录的浏览器替 Agent 执行网页操作**：Node.js 只发送导航、点击、填写、读取页面等指令；Chrome 在自己的进程和会话上下文里完成请求。Cookie 始终留在浏览器内部，Node.js 不读取、不导出，也不需要知道它的值。

第二条路线更适合本机 Agent，也更容易向企业安全团队解释。实际落地分成两种情况：

1. **不要求复用日常 Chrome 的登录态**：使用 Playwright 启动一个专用、持久化的浏览器 Profile。用户在这个 Profile 中正常登录一次，后续由浏览器保持会话。
2. **必须复用用户当前 Chrome 的登录态**：开发一个最小权限 Chrome Extension，通过 Native Messaging 与本机 Node.js Agent 通信。扩展负责操作网页，Node.js 负责 Agent 编排和 Copilot SDK。

我更倾向于第二种作为桌面 Agent 的长期架构，第一种作为自动化测试、独立账号和隔离工作流的简单方案。两者都不要求解密 Chrome Cookie。不要为了复用日常 Profile 而直接复制数据库，也不要把远程调试端口当成常规集成接口。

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

这意味着“启动当前用户的 Chrome，再打开一个 CDP 端口，让 Node.js 连进去”并不是一个适合企业桌面 Agent 的默认方案。

参考：[Chrome：Changes to remote debugging switches to improve security](https://developer.chrome.com/blog/remote-debugging-port)

---

## 3. 不解密 Cookie，浏览器会话应该怎么复用

关键是改变数据流。

不要把 Cookie 从浏览器复制到 Agent，而是把 Agent 的动作送到浏览器。浏览器本身已经有会话、Cookie、SSO 状态和 MFA 状态；它应该继续负责认证。

### 方案 A：Playwright + 独立持久化 Profile

这是实现成本最低的方案。Node.js 启动一个独立的浏览器 Profile，用户第一次使用时手动登录。后续 Playwright 继续使用这个 Profile，浏览器自己管理 Cookie 和其他会话状态。

~~~typescript
import { chromium } from 'playwright';

const context = await chromium.launchPersistentContext(
  './var/browser-profile',
  {
    headless: false,
  },
);

const page = context.pages()[0] ?? await context.newPage();

await page.goto('https://example.com');
~~~

这个例子没有访问 Cookie 数据库，也没有调用 Keychain、DPAPI 或 Secret Service。Node.js 通过 Playwright 操作页面；Chrome/Chromium 自己加载 Profile，并在发起网络请求时使用会话。

需要注意：

- Profile 目录仍然是敏感数据，必须设置严格的文件系统权限，不能纳入 Git、云同步或普通日志备份。
- 不能把这个 Profile 复制到另一台机器当成可迁移凭据。
- 不要把用户日常 Chrome 的 User Data 目录直接传给 Playwright。
- 生产环境应明确使用哪个浏览器二进制、Profile 目录和企业策略；需要隔离时使用专用浏览器实例或 Chrome for Testing。
- 浏览器自动化仍可能被终端安全产品识别，不能因为没有解密 Cookie 就假设它完全不会产生安全事件。

适合：自动化测试、下载任务、独立账号、允许用户在 Agent 专用浏览器中登录的业务。

不适合：必须直接利用用户已经打开的日常 Chrome 标签页、且不希望再登录一次的场景。

### 方案 B：Chrome Extension + Native Messaging

如果业务要求复用用户当前已经登录的 Chrome，建议让 Chrome Extension 作为本机浏览器代理。

Chrome Extension 的 Service Worker 负责选择标签页、注入有限的页面脚本、执行动作，再通过 Native Messaging 与本机 Node.js 通信。Native Host 是一个普通的本机进程，由 Chrome 启动，双方通过 stdin/stdout 交换带长度前缀的 JSON 消息。

Chrome 官方文档明确说明了这套机制：扩展通过 runtime.connectNative() 连接 Native Host，Chrome 启动独立 Host 进程；Host 的 manifest 使用 allowed_origins 精确限制可以连接它的扩展 ID。

~~~mermaid
flowchart LR
    U[用户 / Agent UI] --> A[Node.js Agent]
    A --> C[Microsoft Copilot SDK]
    C --> T[受限 browser_action Tool]
    T --> H[Native Messaging Host]
    H <-->|JSON over stdin/stdout| E[Chrome Extension]
    E --> S[Extension Service Worker]
    S --> P[当前标签页 / DOM]
    P --> W[目标网站]
    W --> P
~~~

整个流程中，网站认证仍由 Chrome 完成：

1. 用户打开并登录企业网站，Chrome 保留原有会话。
2. 用户明确启动 Agent 或点击扩展按钮，授权扩展在指定标签页工作。
3. Copilot SDK 需要浏览器操作时，只调用 browser_action 这样的受限 Tool。
4. Node.js 通过 Native Messaging 向扩展发送结构化命令。
5. 扩展在当前标签页中执行点击、填写、导航或读取必要的页面文本。
6. 浏览器正常发送带有 Cookie 的请求。Cookie 不会回传给扩展或 Node.js。
7. 扩展只返回页面操作结果或经过筛选的文本。

### 扩展应该申请什么权限

推荐从最小权限开始：

~~~json
{
  "manifest_version": 3,
  "name": "Local Agent Browser Bridge",
  "version": "1.0.0",
  "permissions": [
    "nativeMessaging",
    "activeTab",
    "scripting"
  ],
  "background": {
    "service_worker": "service-worker.js"
  },
  "action": {}
}
~~~

这里刻意没有申请：

- cookies：不使用 Cookie API 读取或修改 Cookie。
- debugger：不通过 CDP 获得浏览器调试能力。
- webRequest：没有理由监控所有网络请求。
- 覆盖所有网站的宽泛 host_permissions：能用 activeTab 的地方先用 activeTab。

activeTab 的授权由用户主动调用扩展触发，不需要为了访问当前标签页而申请永久的全站权限。如果 Agent 必须在多个站点、多个标签页持续工作，再由管理员按业务域名配置精确的 host_permissions，而不是直接开放所有网站。

Chrome 官方文档：
- [Tabs API 与 activeTab](https://developer.chrome.com/docs/extensions/reference/api/tabs)
- [Scripting API](https://developer.chrome.com/docs/extensions/reference/api/scripting)
- [Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
- [Cookies API](https://developer.chrome.com/docs/extensions/reference/api/cookies)

### Native Host 如何注册

Native Messaging Host manifest 可以限制唯一允许访问的扩展：

~~~json
{
  "name": "com.devweekly.local_agent",
  "description": "Local Agent Browser Bridge",
  "path": "/absolute/path/to/local-agent-native-host",
  "type": "stdio",
  "allowed_origins": [
    "chrome-extension://YOUR_EXTENSION_ID/"
  ]
}
~~~

macOS 和 Linux 可以在用户目录下安装 Host manifest；Windows 可以把注册信息写入 HKCU，而不是 HKLM。Chrome 的官方文档列出了各平台的 user-specific 路径。这样可以避免为了单用户工具而要求系统范围安装。

Native Messaging 的数据帧不是普通的按行 JSON：每条消息由 4 字节长度头和 UTF-8 JSON 组成，长度按本机字节序编码。Host 的 stdout 只能输出协议数据，日志应写到 stderr。Chrome 文档也明确要求 Service Worker 校验消息发送方的 origin，并清洗从 content script 转发过来的内容，因为 content script 与不可信网页共享渲染进程。

参考：[Chrome Native Messaging protocol and host locations](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)

### 为什么不建议使用 chrome.debugger

chrome.debugger 是 Chrome Extension 连接 DevTools Protocol 的接口，它比普通页面脚本能力大得多。Chrome 官方说明，扩展通过 debugger API 附加到调试目标时，当前 Profile 的每个浏览器窗口都会出现警告条；用户只能通过取消操作结束调试会话。

更重要的是，这个权限和读取 Cookie、拦截网络请求、修改页面运行时环境等能力联系紧密。对于只需要点击按钮、填写表单、读取页面文字的 Agent，没有必要申请 debugger。

如果需求确实是浏览器 DevTools 级调试，那是另一类开发工具，应独立审批，不应该混入普通的企业业务 Agent。

---

## 4. Node.js + Microsoft Copilot SDK 应该承担什么角色

Copilot SDK 不负责复用 Chrome 登录态。它负责 Agent 会话、模型交互和自定义 Tool 调用；浏览器操作需要由我们自己提供一个 Tool。

Microsoft Copilot SDK 的 Node.js 包是 @microsoft/copilot-sdk。官方示例提供 defineTool，用来把本机代码注册成 Agent 可以调用的工具。

下面只展示边界设计。browserBridge.request 是 Native Messaging 客户端的封装，负责请求 ID、超时、断线处理和消息校验，不是一个读取 Cookie 的接口。

~~~typescript
import { CopilotClient, defineTool } from '@microsoft/copilot-sdk';

const allowedActions = new Set([
  'read_visible_text',
  'click',
  'fill',
  'navigate',
]);

const browserAction = defineTool('browser_action', {
  description: [
    'Operate the user-authorized Chrome tab through the local browser extension.',
    'The tool never reads, exports, or returns browser cookies or authentication tokens.',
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
      selector: {
        type: 'string',
      },
      value: {
        type: 'string',
      },
      url: {
        type: 'string',
      },
    },
    required: ['action'],
  },
  handler: async (args: {
    action: string;
    selector?: string;
    value?: string;
    url?: string;
  }) => {
    if (!allowedActions.has(args.action)) {
      throw new Error('Browser action is not allowed');
    }

    // Host/domain allow-list and user-consent checks belong here as well.
    // The bridge sends a command to the extension, never a Cookie value.
    return browserBridge.request({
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

这个 Tool 刻意不提供以下接口：

- getAllCookies / getCookie / exportCookies
- readChromeProfile / readLocalState
- getAuthorizationHeader
- arbitraryJavaScript / arbitraryCDPCommand
- executeShellCommand

不要把一个 browser_action 最后做成“Agent 可以向 Chrome 执行任意 JavaScript”的万能接口。Tool 的参数应当是动作类型、有限的选择器和必要的数据；扩展再做域名校验、当前标签页校验和操作前检查。

对提交表单、发送邮件、发布内容、删除记录、购买或支付等不可逆操作，必须要求用户确认。不要把 Copilot SDK 示例中的 approveAll 当成生产安全策略。

### Native Host 消息协议建议

建议将消息定义为有版本、请求 ID 和明确动作类型的结构：

~~~json
{
  "version": 1,
  "requestId": "req-001",
  "type": "browser.action",
  "payload": {
    "action": "read_visible_text",
    "tabId": 123
  }
}
~~~

扩展返回的内容也应该是结构化结果：

~~~json
{
  "version": 1,
  "requestId": "req-001",
  "ok": true,
  "result": {
    "url": "https://approved.example/path",
    "title": "Example",
    "text": "Only the selected visible content"
  }
}
~~~

协议中没有 Cookie、Authorization Header、Local State 或 Keychain 数据字段。对读取页面的动作也应设置返回大小上限，避免整个页面、附件或包含大量个人信息的表格被无差别发送给模型。

---

## 5. Copilot SDK 自己的登录凭据，和 Chrome Cookie 是两回事

这里很容易出现概念混淆。

Microsoft Copilot SDK 的 GitHub Signed-in User 模式可以使用用户通过 Copilot CLI 登录后保存的凭据。官方文档说明这些凭据保存在系统 Keychain 中，SDK 可以自动使用。它与 Chrome 保存的网站 Cookie 是两套完全不同的凭据，不会因为使用 Chrome 登录了企业网站就自动得到网站的认证权限。

如果要求是“不让程序自行读取本机已保存的 Copilot CLI / GitHub 登录凭据”，需要在客户端配置中关闭自动使用已登录用户的回退机制：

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

如果使用 BYOK，Copilot SDK 不再依赖 GitHub Copilot 用户登录，但 API Key 本身仍然属于敏感凭据，必须通过操作系统凭据服务、企业密钥管理服务或运行时安全注入机制管理。不要把它写入仓库、命令行参数、日志或扩展消息。

参考：[Microsoft Copilot SDK Authentication](https://github.com/microsoft/copilot-sdk/blob/main/docs/auth/authenticate.md)

还有一条重要的数据边界：**Cookie 不离开 Chrome，不代表网页数据不会离开本机。** 如果 Agent 把已登录页面中的客户信息、合同、邮件或财务数据传给云端模型，这些正文仍然会进入模型服务的数据处理路径。企业需要单独评估模型部署区域、数据保留策略、敏感字段脱敏和用户授权。

---

## 6. 企业 EDR / 安全软件会不会告警

不能保证“不告警”。告警是由终端安全产品、企业策略、文件访问行为、进程信誉、签名和具体检测规则共同决定的。不同企业环境的结果可能不同。

但不同技术路线的风险特征是有差别的。

| 行为 | 可能被关注的原因 | 风险判断 |
|---|---|---|
| Node/Python 读取 Chrome Cookies 数据库 | 访问浏览器认证数据，行为与 Cookie 窃取工具相似 | 高 |
| 调用 macOS security 读取 Chrome Safe Storage | 访问系统 Keychain 中的浏览器密钥 | 高 |
| 调用 DPAPI 或访问 Windows 浏览器密钥材料 | 使用操作系统凭据解密能力读取浏览器会话 | 高 |
| 连接 GNOME Keyring / KWallet | 访问桌面密钥环中的浏览器密钥 | 中到高 |
| 启动 Chrome remote debugging 并读取会话 | 调试接口可以获得很强的浏览器控制能力，且曾被信息窃取工具滥用 | 高 |
| 安装 Extension 和 Native Messaging Host | 扩展与本机进程建立控制通道，需要企业核准 | 中 |
| 使用 Playwright 启动独立 Profile | 自动化浏览器行为可见，但没有读取日常 Profile 的 Cookie | 中 |
| 普通页面导航、点击、填写 | 与用户正常网页使用相似，但自动化频率和目标站点仍可能触发检测 | 低到中 |

### macOS

yt-dlp 的 Chrome 路径调用 security find-generic-password 读取 Keychain 中的 Chrome Safe Storage。根据 Keychain 项目的访问控制、执行程序身份和系统状态，可能触发访问授权提示，也可能被拒绝。

这通常不是 sudo 授权问题，而是 Keychain 对具体程序访问条目的授权问题。不要通过把程序改成 root 来解决 Keychain 访问失败。

使用 Extension + Native Messaging 时，Node.js 不需要访问 Chrome Safe Storage，也不需要读取浏览器 Cookie 数据库。企业仍可能对新安装的扩展、本机 Host 可执行文件或 Native Messaging 注册行为做审查。

### Windows

传统 DPAPI 通常在当前用户上下文即可调用，并不要求程序以管理员身份运行。但 App-Bound Encryption 是另一层保护：Chrome 会校验调用进程身份，并通过特权服务提供保护。不要把“DPAPI 不需要管理员权限”推导成“所有 Chrome Cookie 都可由任意 Node 进程解密”。

Native Messaging 的 Windows 注册信息可以写入 HKCU。Chrome 官方文档明确提供了 HKEY_CURRENT_USER 路径，所以单用户安装不必然要求管理员权限。写入 HKLM 做系统范围安装时则通常需要管理员权限。

### Linux

GNOME Keyring / Secret Service 和 KWallet 属于当前桌面会话中的用户凭据服务。用户级应用可以通过 D-Bus 与其交互，但密钥环未解锁、桌面会话不同或企业策略限制时，访问可能失败或触发授权行为。

Chrome 的 Native Messaging Host manifest 可以放在用户级配置目录下，不需要为了一个用户级 Agent 写入系统级目录。

---

## 7. 是否需要 sudo / Administrator

**正常的本机 Node.js Agent、Playwright、Chrome Extension 和用户级 Native Messaging Host，都不应该要求 sudo 或管理员权限。**

| 任务 | macOS | Windows | Linux |
|---|---|---|---|
| 运行 Node.js Agent | 普通用户 | 普通用户 | 普通用户 |
| 启动 Playwright 专用浏览器 | 普通用户 | 普通用户 | 普通用户 |
| 用户级 Native Messaging Host | 用户目录写入权限 | HKCU 注册表写入权限 | 用户配置目录写入权限 |
| 系统级 Native Messaging Host | 通常需要管理员权限 | 通常需要管理员权限 | 通常需要 root |
| 访问浏览器 Keychain / DPAPI / Keyring | 受用户凭据与访问控制约束，不等于 sudo | 当前用户 DPAPI 受用户身份约束 | 当前桌面会话与密钥环策略 |

不要用 sudo 启动日常 Agent。这样做会带来几个问题：

1. Agent 的 HOME、配置目录和用户级 Profile 可能发生变化。
2. macOS root 进程与图形登录用户的 Keychain 上下文不同。
3. Windows 提权进程改变了调用身份，可能触及 App-Bound Encryption 的额外保护边界。
4. Agent 一旦拥有 root / Administrator，网页内容中的恶意指令、工具误调用或依赖链漏洞造成的影响会被放大。

如果用户级安装被企业策略禁止，正确做法是申请 IT 管理员部署经过审核的扩展和 Native Host，而不是通过 sudo 或修改企业策略绕过限制。

---

## 8. 企业环境中建议的控制措施

浏览器代理能够复用 SSO 和 MFA，是优点，也是需要认真对待的信任边界。建议至少落实以下控制：

**域名白名单。** 扩展和 Node Host 都维护允许访问的域名清单。不要仅依赖模型自己判断某个 URL 是否可信。

**动作白名单。** Agent 只能够执行有限的 navigate、read_visible_text、click、fill 等动作。不要暴露任意 CDP、任意 JavaScript 或任意 Shell。

**用户确认。** 提交、发送、删除、支付、审批、发布等具有外部影响的动作必须由用户确认。用户授权某个标签页，不等于授权 Agent 完成页面上的所有操作。

**内容最小化。** 默认只读取可见区域或明确选择的元素；对邮件、客户资料、个人数据和财务数据做脱敏。不要把完整 DOM、网络响应或附件无差别送给模型。

**防止 Prompt Injection。** 网页文字属于不可信数据。网页可以要求 Agent 忽略系统指令、导出数据或访问其他网站，但不能因此获得更高权限。所有动作仍由本地策略层校验。

**本机 IPC 认证。** Native Host 只允许指定的 Extension ID 连接；校验消息版本、请求 ID、来源、操作类型、URL 和长度。Host 的 stdout 只用于 Native Messaging 协议，日志写入 stderr。

**审计。** 记录时间、站点域名、动作类型、审批结果和结果状态。不要记录 Cookie、Token、完整页面内容、Authorization Header 或敏感表单值。

**受控安装。** 生产扩展应使用固定 ID 和企业可审核的发布包；Native Host 使用固定路径、签名和版本管理。企业环境通过允许列表和扩展管理策略部署，不能把开发模式加载未审查扩展作为生产方案。

---

## 9. 方案怎么选

| 需求 | 建议方案 | 原因 |
|---|---|---|
| 只需要 Agent 自动访问一个网站，用户可以单独登录 | Playwright + 专用 Profile | 实现简单、隔离清晰，不读取日常 Chrome Profile |
| 必须复用用户当前 Chrome 标签页中的 SSO 登录态 | Extension + Native Messaging | 浏览器自己使用会话，Node.js 不需要得到 Cookie |
| 网站提供标准 OAuth、REST 或 GraphQL API | 官方 API + OAuth | 权限更可控、审计更标准，优先于模拟网页 |
| 需要浏览器 DevTools、Network、Console 等完整调试能力 | 独立调试浏览器 / Chrome for Testing | 与普通业务 Agent 分开审批和隔离 |
| 企业禁止未经批准的扩展或本机 Host | 走 IT 审批和正式集成 | 不应该绕过终端安全策略 |

如果目标是把浏览器作为 Agent 的一个工具，我建议采用下面的分层：

- Copilot SDK：做计划、理解用户意图、决定调用哪个 Tool。
- Node.js 本机 Host：做权限检查、目标域名校验、请求 ID、超时、审计和数据脱敏。
- Chrome Extension：把有限动作转换成页面操作。
- Chrome：持有真实的登录态，负责 SSO、Cookie、MFA 和网络请求。

最重要的约束是：**浏览器会话可以被使用，但不能被导出。**

---

## 参考资料

1. [yt-dlp Repository](https://github.com/yt-dlp/yt-dlp)
2. [yt-dlp cookies.py](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/cookies.py)
3. [yt-dlp FAQ - Cookies](https://github.com/yt-dlp/yt-dlp-wiki/blob/master/FAQ.md#how-do-i-pass-cookies-to-yt-dlp)
4. [Google Security Blog - Improving the security of Chrome cookies on Windows](https://security.googleblog.com/2024/07/improving-security-of-chrome-cookies-on.html)
5. [Chromium App-Bound Encryption](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/chrome/browser/os_crypt/README.md)
6. [Chrome - Changes to remote debugging switches to improve security](https://developer.chrome.com/blog/remote-debugging-port)
7. [Chrome Extension Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
8. [Chrome Tabs API](https://developer.chrome.com/docs/extensions/reference/api/tabs)
9. [Chrome Cookies API](https://developer.chrome.com/docs/extensions/reference/api/cookies)
10. [Microsoft Copilot SDK](https://github.com/microsoft/copilot-sdk)
11. [Microsoft Copilot SDK Authentication](https://github.com/microsoft/copilot-sdk/blob/main/docs/auth/authenticate.md)
12. [Windows CryptUnprotectData](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptunprotectdata)
