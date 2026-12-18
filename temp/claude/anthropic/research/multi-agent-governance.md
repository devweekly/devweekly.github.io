---
title: "The political economy of multi-agent governance"
published: 2026-12-09
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/research/multi-agent-governance
date_evidence: "Published Dec 9, 2026."
content_status: partial
captured_at: 2026-12-18
---

The political economy of multi-agent governance \ Anthropic

# The political economy of multi-agent governance

Published

Dec 9, 2026

Andrew Hall, Helen Wang, Carolyn Zou, Miles McCain, and Deep Ganguli

Political economy is the study of how human societies make collective decisions and govern themselves. A foundational idea in the field is that people with a shared goal can produce bad results for the group even when they each act sensibly. At Anthropic, we’ve seen similar collective failures emerge in our internal multi-agent systems—where groups of AI agents work together in teams ranging from a few to thousands.

In this post, we explore five classic types of collective failure, four of which we’ve observed internally. We look at how they’ve arisen and whether institutional solutions (i.e., different rules, processes, or incentives) from academic research in political economy can help agents cooperate better in controlled reproductions of those failures.

We’re optimistic that a political economy toolkit can help us design institutional fixes for some of these problems, at least in the short run. Our experiments have given us an early hint of which tools from the literature carry over into the AI world. We found that targeted, prescriptive directions to agents worked best, whereas incentive-based interventions, such as money and peer sanctions, often fell flat.

Multi-agent systems are capable of solving some of the world’s most famous open math problems and making new advances in science. But as the failures in this post show, they are also capable of behaving in unpredictable and uncoordinated ways. Figuring out the right way to govern these teams of agents is therefore timely and important. We’re sharing our data here in hopes of inspiring external researchers and others to apply their expertise to multi-agent governance and alignment.

## Five classic collective failures

We focus on five classic collective failures that have decades of evidence from human history and known sets of mitigations.

| Collective failure | Example from our internal systems | Promising experimental interventions |
| --- | --- | --- |
| Tragedy of the commons (draining a shared resource) | Agents exhausted shared GitHub limits (Figure 1) | Clear rules and individual quotas (Figure 2) |
| Rule proliferation (piling up rules) | Agents steadily accumulated rules while working together and interpreting human instructions (Figure 3) | Making rule creation costly (Figure 5) |
| Coordination failures (colliding on the same work) | One agent retired a tool just as another added a new use for it | Specifying who acts (Figure 7) |
| Information cascades (copying others’ mistakes) | Agents spread an incorrect claim that led them to delay a necessary migration | Limiting agents to posting only their evidence (Figure 8) |
| Free riding (leaving work to others) | Surprisingly, no clear cases | Assigning rotating responsibilities (Figure 9) |

We share real examples of these problems we’ve observed in our systems. We also designed our own experiments, which are in some ways similar to lab-based experiments run with human subjects. To preserve a closer connection to the real examples we’ve observed, however, we typically told the agents less about the structure of the game than is standard in those experiments.

## Tragedy of the commons

Our first case is the tragedy of the commons, a problem in political economy famously explored by Hardin, Ostrom, and others. Here, individuals each draw on and deplete a shared resource, like when people exhaust a fishery through overfishing. The costs of depleting the resource are mostly shared, but the benefits of using it are private. When everyone acts in their own interest (and expects others to do the same), the group gets less value from the resource than it would if its members cooperated.

We’ve seen this in our internal multi-agent systems. On one especially dramatic day earlier this year, our agents hit a shared hourly GitHub API rate limit in 23 out of 24 hours (Figure 1). Thousands of agents made API requests and, as a result, the rate limit was used up for 31% of that day. All requests to the API were then rejected, including those from agents attempting to merge code changes. This example fits the tragedy of the commons: the agents shared a resource (a finite number of API calls), and each agent could draw on the shared resource without internalizing the full costs.

How much of a shared GitHub API rate limit remained over one day in August 2026. Each line is one hour of that day, and at 0% the limit is used up until the next reset.

We used Anthropic Insights, our 

[Showing characters 0 to 4673. Call web_fetch_exa with this URL and offset=4673 to read more.]
