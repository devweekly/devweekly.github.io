# Deep Research POC

本目录是 Deep Research 系列的可运行参考实现，采用分层模块和 Ports / Adapters 思路。

## 当前实现

- Zod Domain Schema：ResearchRequest、Budget、MethodManifest、RouteDecision、ResearchPlan、Run / Node State 和 RunEvent。
- Method Registry：版本化注册、Schema 校验、重复项拒绝、查询和不可变 Snapshot。
- Mock Fixture 与 Node.js 测试：不需要外部 API Key 或网络即可测试 Registry。

## 本地验证

要求 Node.js 22 或更高版本。

~~~bash
npm install
npm run verify
~~~

## 架构约束

- Domain 不依赖任何 Provider SDK。
- Registry 只管理静态方法定义，不存储 Run 状态。
- 后续 Router 只产生经过校验的路由决策，不直接执行 Tool。
- Compiler 负责把方法组合编译为 Plan；Runtime 只执行已编译 Plan。
