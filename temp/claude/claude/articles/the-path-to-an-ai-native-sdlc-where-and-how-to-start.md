---
title: "The path to an AI-native SDLC: where and how to start | Claude by Anthropic"
published: 2026-12-17
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start
date_evidence: "Page publication metadata: 2026-12-17."
content_status: partial
captured_at: 2026-12-18
---

Author: Louis Claxton, Reshmi Krishna, Bernard Park

The path to an AI-native SDLC: where and how to start | Claude by Anthropic

# The path to an AI-native SDLC: where and how to start

The prerequisites and three steps for getting started: agree on targets, find your biggest bottleneck, and fix it with one team.

The most popular article on Claude.com, the AI-native SDLC playbook, lays out a comprehensive and practical blueprint for what an enterprise software development lifecycle looks like when each stage (plan, design, build, test, deploy, maintain) is fully enabled by AI. The goal is to ensure acceleration at one stage isn't bottlenecked by another.

Speeding up one stage isn't enough. AI-assisted coding gets more work moving, but it backs up at code review and release evidence.

It was written based on our experience at Anthropic, which moves fast, as well as our work with large, regulated enterprises undergoing ambitious transformations. Governance and auditability were essential components within each step.

Since its publication two things have prompted us to expand on its guidance:

1. We've worked with more teams with different levels of maturity, tech debt, budget, and organizational structures.
2. We've launched Claude Ship and made significant updates to Claude Security, which provide additional options that teams can adopt to streamline their processes from build to maintain.

The original article and free Claude Academy course remain the best place to understand the final state—this article will go deeper into the question we've heard most frequently from technical and business leaders on this topic, "how do we get started?"

We'll cover the pre-requisites for this evolution and the three steps you can take to determine where to start so you can show meaningful progress (and continue to build on that progress).

You don't have to change everything at once. Find the stage where work waits the longest, fix it with one team, then move to the next one. Let's start with the prerequisites.

## Before you begin: the pre-requisites

You are ready for Step 1 when these statements are true for at least one team:

1. The team uses Claude Code on real work every week. In other words the build phase starts first. If you are rolling Claude Code out for the first time, make setup easy. Stripe deployed Claude Code to 1,370 engineers with a zero-configuration setup that worked immediately on every developer's machine.

2. Agents can read and check your codebase and ticket systems. Start with a repo where it's easier for Claude to act with full context. For example, one with a corrected and merged repo map and a short, shared `CLAUDE.md`. Make sure you can track all sessions there so you can produce evals to iterate downstream. Claude should also be able to connect to the tools your coding team uses whether internal tools or third-party plugins.

You'll also want to review how different features work with your stack. For example, Code Review is part of Claude Ship, which needs GitHub repositories and a Claude Team or Enterprise plan. Claude Ship isn't available with Zero Data Retention, the HIPAA configuration or customer-managed encryption keys. Find out if your teams use Claude directly or through a cloud provider. Identify what must stay in your network. Some features depend on the provider, so decide this before you choose tools.

3. Claude Code sessions export telemetry to a system you already monitor. You can see usage, cost and tool failures for each team. This data helps you identify bottlenecks, build the business case, and quickly catch technical issues.

4. Set limits on what agents can reach before you give them more autonomy. Claude Code's sandbox limits where shell commands can write and which sites they can reach. In our internal use, the sandbox cut permission prompts by 84%. Anthropic's engineers code on remote virtual machines (VMs), where agents can reach only an approved list of destinations. The enterprise guide to securing coding agents provides detailed best practice guidance.

5. You are set up technically for success. Tests and the build run with one command, so Claude can check its own work. If you repeat a code check by hand, make it a verification skill. Claude can query at least one internal system through a tool your team designed, such as an MCP server. This gives Claude the internal knowledge of your stack, company, and domain.

6. A directly responsible individual (DRI) or a specific team owns the rollout and a senior leader has agreed to serve as champion of the overall initiative.

## Step 1: Agree on your overall targets

Engineering, security, product and release must be aligned on the same targets and desired outcomes or teams can 

[Showing characters 0 to 4704. Call web_fetch_exa with this URL and offset=4704 to read more.]
