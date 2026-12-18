---
title: "Building always-on agents: agentic AI architecture | Claude by Anthropic"
published: 2026-11-13
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/building-always-on-agents
date_evidence: "Page publication metadata: 2026-11-13."
content_status: partial
captured_at: 2026-12-18
---

Author: William Hu

Building always-on agents: agentic AI architecture | Claude by Anthropic

# Building always-on agents

Always-on agents run indefinitely, deciding how and when to act across many sessions. This guide walks through their core primitives and how they fit together.

Over the past few months, we’ve seen a resurgence of always-on agents.

Always-on agents are stateful and proactive, meaning they manage context across sessions and take actions without direct supervision. Underneath, they run on the same core loop as other agents.

### What is agentic AI architecture?

Agentic AI architecture is the system design around a model’s agent loop: the components that decide when the agent runs, what it can use and remember, what it’s allowed to do, and how its work reaches people.

The difference is the surrounding architecture, which is built from primitives that control when the agents wake up, what carries over between runs, and how their work reaches the user.

The resurgence is largely due to recent model advancements, which have made always-on agents more practical to run. First, the latest models have better judgment: they’re more reliable at understanding user intent and knowing when to check in. Second, intelligence is becoming cheaper, with long-horizon tasks benefiting the most. For example, on one long-horizon coding benchmark, Opus 5.5 cost 78% less per solved task than Opus 5, compared with 40% less on typical workloads.

Customers have started to ask us how to integrate this type of experience into their own products. Some companies want to make their existing agents more proactive, while others are looking to build them from the ground up.

This post breaks down the primitives behind always-on agents and walks through how they fit together.

## The cycle behind the always-on agent

An always-on agent runs as a repeating cycle of brief runs separated by long stretches asleep. An always-on agent is not actually “always on.” This is just a description of the user experience.

Each period of work is called a run: the agent receives an event, completes its task, and then saves information about what happened. A run works inside a session, which is the transcript of messages and tool calls. Once the run is finished, the agent goes back to sleep, and the cycle repeats indefinitely.

## The core primitives

The surrounding architecture of an always-on agent has five core primitives: an event inbox, timers, memory, permissions, and an outbox.

Ways to build

You can custom build these using the Messages API or Agent SDK, or use Claude Managed Agents (beta) to run the loop and access hosted components for scheduling, memory, and permissions.

The first option provides you the most flexibility, but also the most ownership, over the agent infrastructure. The second option can accelerate your build, but you may still need to build some pieces yourself. The article below assumes a custom build. We walk through the Claude Managed Agents approach at the end.

Let’s take a look at each component.

### Event inbox

The event inbox is a durable list that every event source writes to, so a single worker can start runs without losing or duplicating events. Most AI agents only run when the user sends a message. In contrast, always-on agents can be triggered by many types of events, including webhooks, scheduled tasks, and background jobs.

One tempting approach is to have each event source call the agent directly, but that has a few failure modes. For example, two events arriving at the same time can start competing runs, and a crash can lose an event entirely.

This is where the event inbox comes in. Instead of calling the agent, every source 

[Showing characters 0 to 3693. Call web_fetch_exa with this URL and offset=3693 to read more.]
