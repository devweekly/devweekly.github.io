---
title: "Evidence from scaling agents at Anthropic"
published: 2026-12-15
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/institute/scaling-agents
date_evidence: "Published Dec 15, 2026."
content_status: partial
captured_at: 2026-12-18
---

Evidence from scaling agents at Anthropic \ Anthropic

Dec 15, 2026

# Evidence from scaling agents at Anthropic

What eight months of agents at work tells us about the future of AI in scientific research.

Auto-play Skip intro Scroll to start

For most of history, scientists mapped the unknown only as fast as they could explore it themselves.

Early AI systems, like chatbots, could help a little bit—one step at a time.

Now, we can work with teams of AI agents to accomplish much larger goals.

Agents can try many paths at once. Many don’t lead anywhere, but the agent teams learn from each of their attempts.

Once a team has found a way through, researchers can follow that path to determine new questions.

We think researchers will begin to direct many more agent teams, across a much wider range of fields.

This may help them map the unknown much more quickly than before.

Auto-play Skip intro

- Researcher
- Agent
- Worked
- Dead end
- Scope

Published

Dec 15, 2026

Team

The Anthropic Institute

01 Agents at work at Anthropic

Claude is doing more and more of the work at Anthropic. It is accelerating our AI research and development (R&D), as we’ve written about before, as well as our product development, early forays into scientific research, and much else. In each of these domains, we’re working with agent teams: many instances of Claude that carry out tasks largely by coordinating among themselves. In this post, we describe in more detail how important these teams are at Anthropic, and what it’s like to work with them. In particular, we find that scaling up agent teams offers a predictable way of improving AI capabilities, which we measure with a “team scaling factor.” We also see early evidence that these teams could have promising implications for scientific research and discovery much more widely.

In more detail, we find that:

- Agents now substantially outnumber employees at Anthropic. By October 2026, our most-used internal agent platform had about 43,000 agents running at any one time, compared with about 5,300 employees. About three-quarters of agents now work in teams of 10 or more.
- A growing share of agent work is long-running and open-ended. From March to October, work that would take a person a workweek or more grew from 4% to about 70% of agents’ output. Work with no clear specification also grew, from 5% to 41% of sessions in which agents successfully collaborated with people.
- The main benefit of larger agent teams is that they allow researchers to complete tasks more quickly. We can use a “team scaling factor” to measure how much faster a larger agent team reaches a given level of performance than a smaller team does. Across many tests modeled on AI R&D, engineering, math, and science tasks, we find that larger teams reach that level many times faster for only a little more computing power. With enough time, however, smaller teams can eventually match the performance of larger ones.
- Early tests suggest that larger agent teams can also speed up work in sciences beyond AI. In a test modeled on early drug development research with our life sciences partners, a team of 100 agents matched the predicted antibody design quality of a team of 10 in about half the time.

## Agents at work at Anthropic

Agents do much of the work at Anthropic. We previously reported that agents author over 90% of the changes merged (accepted) into our main codebase, and that the code merged per contributor per day in the second quarter of 2026 was about eight times the average before 2025. We use large agent teams for a very wide range of work, including setting a team of 1,000 agents on the task of formalizing a mathematical proof of Fermat’s Last Theorem in 30 hours.

It’s perhaps easiest to see the effect of agent teams in our AI R&D work. In August, Claude led 26% of our AI R&D, up from under 1% in February. As one measure of our research progress, we can look at the quality of our models, as reflected in the Anthropic Epoch Capabilities Index (AECI), which combines many benchmarks into a composite score. On the AECI, Claude has improved more than twice as quickly since late 2025 as in the years before. This coincides with a 500-fold increase in the hours of agent work, but with only an on-trend increase in employee headcount. As we describe below, agents have become essential to our work.

Employees and agent hours, relative to fall 2025

Download chart as PNG

- Agent hours
- Agent hours in teams of 10 or more
- Employees

Capability score (AECI) 2.2× above trend

Download chart as PNG

- Released models
- Internal models

Figure 1: Employee count and agent hours through fall 2026, relative to fall 2025 

[Showing characters 0 to 4696. Call web_fetch_exa with this URL and offset=4696 to read more.]
