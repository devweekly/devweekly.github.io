---
title: "The enterprise guide to securing coding agents | Claude by Anthropic"
published: 2026-11-23
source: claude.com
content_type: guide
source_url: https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents
date_evidence: "Page publication metadata: 2026-11-23."
content_status: partial
captured_at: 2026-12-18
---

The enterprise guide to securing coding agents | Claude by Anthropic

# The enterprise guide to securing coding agents

How security and technical leaders can understand and bound risk as they scale Claude Code

## Shipping fast and secure

Coding agents likely write code and open pull requests at your organization already. For many leading enterprises, they are reviewing, testing, and merging it too.

For example, after standardizing on Claude Code across its engineering organization, Salesforce¹ reported:

79%

more pull requests merged per developer at Salesforce

5%

fewer total incidents at Salesforce

As agents do more, technical and security leaders must mitigate risks like prompt injection and privilege abuse with layered controls such as checked permissions and bounded environments.

The first two chapters focus on scoping the risk. We discuss the requirements every AI provider should meet and four agentic risks to mitigate.

The next three chapters focus on bounding the risk. We highlight the defensive layers you can deploy with Claude Code as well as how to centrally manage and enforce those controls.

This guide aims to provide a helpful agent security framework that can give organizations the confidence and trust to run agents effectively at scale.

The components of defending an AI agent: the model, the environment around it, and external checks on what goes in and what comes out.

### How this guide fits with the AI-Native SDLC Playbook

This guide has a companion. The AI-Native SDLC Playbook covers how to redesign software development around agents, stage by stage from planning to maintenance. This guide covers the security controls underneath that work.

Read the playbook to decide where agents fit in your lifecycle. Read this guide to decide what they’re allowed to do when they get there.

This guide is written for organizations on Claude Team and Enterprise plans. If you reach Claude through a cloud provider such as AWS, Google Cloud, or Microsoft Azure, the same principles and local controls apply.

## 01 Setting the bar for agent security

Six questions for every coding agent · Applying SaaS requirements to your AI provider

> “A CISO's responsibility in the age of agentic AI is not to achieve zero risk. Instead, our jobs are to make agentic risk legible and bounded. This way, we can deliberately accept what we can manage, so the business moves on our terms instead of around us.”

Jason Clinton, Deputy CISO at Anthropic

### Six questions for every coding agent

Here are six questions leaders can ask when evaluating coding agents to verify they are enterprise ready.

| Question to ask | Why you should care | Good answer | Weak answer |
| --- | --- | --- | --- |
| Does the model refuse when it should? | The model is the first check on a harmful request, making a bad action less likely. | Refusal trained into weights, with published rates. | "Our system prompt instructs the model to decline." |
| Are actions automatically inspected outside the model before they run? | External checks can catch when the model is tricked or using bad judgment. | Static analysis of commands and a separate evaluator model. Prompt injection probes. | "The model is very capable." |
| Is blast radius bounded by the environment? | This bounds the severity, and therefore risk, of an incident. | Kernel-level sandboxing that admins can require and set to fail closed, or an isolated VM for each session. Egress allowlisting at the network layer. | "The agent is instructed not to leave the working directory." |
| Can policy be locked centrally? | Sets minimum standards that can’t be undone by individuals. | Managed settings with hard-deny 

[Showing characters 0 to 3695. Call web_fetch_exa with this URL and offset=3695 to read more.]
