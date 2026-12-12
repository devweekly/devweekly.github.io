# Snowflake 普通表并发事务 POC（代理投票运营场景）

Notebook：[`snowflake_proxy_voting_concurrency_poc.ipynb`](./snowflake_proxy_voting_concurrency_poc.ipynb)

## 目的

实验 Snowflake **普通表（permanent table）** 对正常 INSERT / UPDATE / DELETE 事务操作的并发性能。场景为金融服务企业的代理投票（proxy voting）运营：从 meeting case 建案开始，Intake / Research / Voting Ops / Client Service / Reconciliation / Supervisor 六个团队反复操作（建议修订、录票、客户改票、错票 revote、对账修复），直至关案。

## 实验一览

| 编号 | 内容 | 验证假设 |
|---|---|---|
| E1 | 单会话基线延迟 | 地板值 |
| E2 | 无争用并发扩展性（1/4/8/16） | H1：INSERT 线性 vs UPDATE/DELETE 表级锁趋平 |
| E3 | 热点 case 争用、等锁 vs fail-fast+重试、事务内停顿 | H2/H3 |
| E4 | 完整生命周期混合负载（主实验）+ 关案守卫 | H5 |
| E5 | 单行 vs 100 行批量 vs 显式业务事务 | H4 |
| E6 | revote churn、范围删除、膨胀检查 | — |

## 运行

```bash
pip install -r requirements.txt
# 你的账号示例: SNOWFLAKE_ACCOUNT=JZBUSPR-FZ27301, SNOWFLAKE_USER=你的登录邮箱
# 方式一(浏览器 SSO, 仅本机手工运行): 每次新连接可能弹浏览器, 跑数多时不便
export SNOWFLAKE_AUTH_MODE=externalbrowser
# 方式二(密钥对, 推荐, 可无人值守): 本地生成密钥并把公钥注册到用户后:
#   export SNOWFLAKE_PRIVATE_KEY_PATH=~/.snowflake/rsa_key.p8
#   (可选) export SNOWFLAKE_PRIVATE_KEY_PASSWORD=...
export SNOWFLAKE_ROLE=ACCOUNTADMIN
jupyter lab snowflake_proxy_voting_concurrency_poc.ipynb
```

密钥对注册（在 Snowsight SQL 里执行，公钥取 base64 主体、单行无头尾）:

```bash
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt
openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub   # 取 -----BEGIN/END----- 之间内容拼成一行
```
```sql
ALTER USER <你的邮箱> SET RSA_PUBLIC_KEY = '<单行base64公钥>';
```

Notebook 内先把 `RUN_SETUP=True` 跑 DDL cell（只建 `POC_PROXY_VOTE` 专属库与 XS 仓库），然后按 cell 顺序跑 E1→E6，结果 CSV 输出到 `results/`。跑数前请先确认第 1 节的通过阈值，跑完在第 9 节填决策表。

## 状态

- Notebook 已通过语法与离线逻辑冒烟验证（用模拟表级锁的假连接器执行全部实验 cell）。
- **尚未在真实 Snowflake 账号上执行**：填入凭证并打开 `RUN_SETUP` 后即可跑正式实验。
