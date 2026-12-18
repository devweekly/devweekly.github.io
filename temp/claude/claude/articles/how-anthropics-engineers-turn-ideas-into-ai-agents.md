---
title: "How Anthropic's engineers turn ideas into AI agents | Claude by Anthropic"
published: 2026-12-07
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents
date_evidence: "Page publication metadata: 2026-12-07."
content_status: partial
captured_at: 2026-12-18
---

Author: Abby Sticha

How Anthropic's engineers turn ideas into AI agents | Claude by Anthropic

# How Anthropic's engineers turn ideas into AI agents

The process our forward deployed engineers use to get agents through use case intake, design, evals, and sign-off, and into production in large enterprises.

In our Notes from the Field series, Anthropic forward deployed engineers and technical deployment leads share best practices from real customer deployments. In this article, we share the process we run with customers to take a single agent from an idea to production. Our goal is to enable enterprises to run this process with their own technical and business teams.

Today, an enterprise team can build a working agent prototype in days. In our experience, getting that prototype into production takes much longer, especially in regulated industries, and most of that time goes to the work around the agent rather than the agent itself. For example, the working team needs:

- Access to the systems the agent reads from and writes to;
- Time from subject matter experts to review whether its outputs are right; and
- Sign-off from the risk and compliance stakeholders who own the outcome if something goes wrong.

Without a clear methodology, that path can feel daunting.

Stakeholder groups across the organization often have different expectations of what the agent needs to do and what evidence they need before it goes live. As a result, the working team tends to face repeated setbacks as issues surface late. These include gaps in data access, a moving acceptance bar, and a first security review the week before go-live. A repeatable playbook lets the team anticipate those steps and keep momentum toward production.

Building agents is a new discipline, and many enterprises are still building this operational muscle. The goal of this post is to share the playbook our forward deployed engineering (FDE) team built, so that enterprise teams have a clear set of steps from idea to production.

The methodology has five phases and 13 steps. The phases are:

- Phase 1: Prioritize the use case: decide whether the work is agent-shaped, whether it is worth building, and whether the organization is ready to build it.
- Phase 2: Discover and design: run discovery on how the work is done today. Design the agent architecture, the agent platform, and the acceptance criteria.
- Phase 3: Build, evaluate, and prove it in production: build an agent prototype, create the evals, and hillclimb the agent against them. Set up production and run the agent in production shadow mode alongside the team that does the work today.
- Phase 4: Go live: make the go/no-go decision based on the evidence and finalize go-live sign-off.
- Phase 5: Sustain: roll the agent out, reduce human review as it earns trust, and name an owner who keeps measuring it.

Figure 1: The build loop, from idea to go-live and ongoing maintenance.

## Phase 1: Prioritize

Before prioritizing use cases, a company needs to define its AI strategy and its expected place in the AI ecosystem. Successful agent programs start with a clear ambition and alignment between company leadership and the transformation office: how far and how fast do you want to go, and how will you prepare your organization for that type of transformation?

Your ambition shapes the use cases you prioritize and how close to the frontier they are. Your pace shapes your approach: you can transform the organization piece by piece, run transformation in multiple places at once, or even spin up a mirror of the organization, built from the ground up in an AI-native way.

In this article, we focus mostly on what happens after ambition and strategy are defined.

### 01 Prioritize the use case

Most 

[Showing characters 0 to 3734. Call web_fetch_exa with this URL and offset=3734 to read more.]
