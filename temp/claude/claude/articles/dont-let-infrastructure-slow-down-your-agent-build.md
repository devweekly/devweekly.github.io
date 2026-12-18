---
title: "Don't let infrastructure slow down your agent build | Claude by Anthropic"
published: 2026-12-14
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build
date_evidence: "Page publication metadata: 2026-12-14."
content_status: partial
captured_at: 2026-12-18
---

Author: Alexander Bricken

Don't let infrastructure slow down your agent build | Claude by Anthropic

# Don't let infrastructure slow down your agent build

Enterprise agent projects are rarely delayed because the agent is too hard to build. More often, they are blocked on data, access, and infrastructure.

In our Notes from the Field series, Anthropic forward deployed engineers and technical deployment leads share best practices from real customer deployments.

An agent is production-ready when it reaches systems through one governed route, records a transcript of every run, and has quality eval results on realistic business data.

In our experience, the agent itself is rarely what slows a project down. The delays come from the infrastructure around it, which usually belongs to several different teams. We learned this the hard way: when we started building agents, we ran into the same coordination problems and didn't know what to ask for either. It's still the pattern we see most often.

When we asked 15 of our forward deployed engineers about their recent deployments, 14 said the infrastructure the agent needed wasn't in place when work began. On one project, data access took about five months; on another, production MCP servers took about two.

You can see this issue reflected in the types of agents that get built as well. Earlier this year we analyzed nearly a million tool calls made by agents on our public API. Almost half were for software engineering. Finance, sales, and customer service were each only a few percent.

We think part of the reason is that software teams already have what an agent needs: code it can read, a place to run, and tests that show whether the work is right. Most teams in an enterprise don't start with these.

Figure 1. Requesting dependencies early accelerates the development life cycle.

The challenge is that often each requirement (expert knowledge, production data, access to internal systems, etc.) depends on another team, which creates organizational delays. This creates cumulative delays, ultimately adding months to the overall time to bring an agent to production.

In this post, we describe the main pieces of infrastructure an enterprise needs and how teams can gather them so they don't discover what's missing on the first eval run.

## Sample project

Throughout this post we follow a hypothetical agent helping the accounts payable team at a manufacturer. It investigates invoice exceptions, which are supplier invoices that don't match the purchase order or the goods receipt behind them.

For each exception, it reads all three documents, looks up the supplier's contract terms, decides on a cause (a missing receipt, a freight charge, a duplicate invoice), and proposes a resolution.

Figure 2. A single call can be tested by comparing its output with an expected one. A workflow follows a path set in code, so each step can be tested the same way. An agent acts on systems over many steps, so a test needs tools to call, data behind those tools, and a way to check what changed.

## The production-ready stack

A production-ready agent (and your evals) depends on the following pieces of infrastructure.

1. Backend access and capacity give the agent a way to call your systems through APIs without overloading them.
2. A test case schema and data intake let experts contribute the first test cases right away. Frozen copies of real data then add realistic inputs and expected outputs in the same schema.
3. An MCP gateway gives the agent one governed way to reach systems, and decides whether a call goes to a frozen copy or to production.
4. An agent runtime runs your agent at scale, the same way in evals and in production.
5. An observability platform keeps every transcript, recorded with the versions that produced it, and lets experts read them and say what went wrong. This can be used during evaluations or in production.
6. An evaluation harness runs every task through the agent, grades the results, and reports a score. It can also gate each release and score the agent in shadow mode, where it runs alongside the human process without making real decisions.
7. An agent release CI/CD pipeline runs newly tagged versions of your agent against regression eval sets prior to release, only promoting agents that pass the thresholds you're comfortable with.

Security, governance, and compliance requirements also apply. We don't cover them in depth in this article, because most enterprises settle them when they first adopt Claude, not when they build a particular agent.

Figure 3. The production-ready stack. Closed cases from the frozen copy load into the test case schema beside the ones experts wrote (1). The evaluation harness takes the test cases 

[Showing characters 0 to 4722. Call web_fetch_exa with this URL and offset=4722 to read more.]
