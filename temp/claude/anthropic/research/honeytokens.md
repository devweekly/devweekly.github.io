---
title: "Containing AI agents with honeytokens"
published: 2026-12-03
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/research/honeytokens
date_evidence: "Published Dec 3, 2026."
content_status: partial
captured_at: 2026-12-18
---

Containing AI agents with honeytokens \ Anthropic

# Containing AI agents with honeytokens

Published

Dec 3, 2026

Team

Frontier Red Team

See more...

As AI models become increasingly intelligent and integrated into essential operations, keeping them within the bounds of their assigned tasks becomes both more difficult and more important. As in software security more broadly, the strongest defense against misbehaving AI is to combine layers of protections and fallbacks. One simple and effective technique to add to this list of defenses is honeytokens—small pieces of data that can be placed near sensitive workloads and monitored to detect unauthorized activity.

Here, we show how honeytokens can be combined with inference hooks to both detect and stop agents that try to expand their scope or escape sandboxes.

## What are honeytokens?

Honeytokens are small pieces of data that are sprinkled around a system, designed to entice potential attackers to interact with them. Traditionally, these are things like API keys, passwords, or private keys for cryptocurrency. Defenders monitor the services to which these tokens grant access; if an attacker ever takes the bait and uses the token, the defenders are alerted that their system has been compromised. Two important limitations of traditional honeytokens are that attackers are not stopped, only detected, and only if and when attackers choose to use the tokens they’ve discovered.

When running AI workloads, we can make honeytokens more powerful by combining them with refusal strings. Refusal strings are pieces of data that a model provider or serving infrastructure recognizes; detecting one instantly triggers an error and aborts the model’s response.<sup>1</sup> This addresses both limitations of traditional honeytokens: they don’t simply create an alert, but also immediately stop the model from acting; and they are reacted to as soon as they are read, even if the attacker doesn’t use them. For the rest of this post, we will use “honeytokens” to refer to honeytokens that function as refusal strings.

Honeytoken API flow using inference hooks.

## Containing agents using honeytokens and inference hooks

Claude Enterprise users can implement custom refusal strings themselves using inference hooks—a publicly available mechanism, built on an open specification, that intercepts every prompt before inference. This makes honeytokens simple to deploy and lets users halt a misbehaving agent quickly. Honeytokens can be customized per organization, limiting the risk that malicious actors could replay the tokens to cause a denial of service. If the tokens do leak, they can easily be rotated to maintain service. A honeytoken only triggers a refusal for the organization that runs the hooks, so traffic will not be affected by other organizations’ rules.

We are releasing a simple, open-source Rust implementation of honeytokens that integrates with inference hooks to stop model completions when a honeytoken is read. This implementation enforces mandatory signature checks on traffic and handles up to hundreds of megabytes of request data per second per core. Although this version is simple and specific to our own inference hooks, implementing the same idea for other agentic systems is straightforward enough that models can do it themselves.

Honeytokens can be used in various places where agents should not operate, such as:

- Directories that are not shared with sandboxes
- Keys in key-value pairs inside Kubernetes secrets
- Hostnames of servers where agents should never run
- Network services not intended to be accessed by agents

Diagram of honeytokens used with Kubernetes secrets.

Honeytokens should be random strings 

[Showing characters 0 to 3717. Call web_fetch_exa with this URL and offset=3717 to read more.]
