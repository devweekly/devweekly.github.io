---
title: "How Curative is building a national provider network with agents on Claude | Claude by Anthropic"
published: 2026-11-10
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/how-curative-is-building-a-national-provider-network-with-agents-on-claude
date_evidence: "Page publication metadata: 2026-11-10."
content_status: partial
captured_at: 2026-12-18
---

Author: Camy Pearson, Michael Segner

How Curative is building a national provider network with agents on Claude | Claude by Anthropic

# How Curative is building a national provider network with agents on Claude

Curative’s deal-making agent negotiates 2,000+ provider contracts a week.

In our series, How startups build with Claude, we highlight how startups are transforming their industries with AI. In this article, we share how Curative built a hierarchy of agents on Claude to sign provider contracts about 50 times faster than its team did in 2025.

| The quick pitch | |
| --- | --- |
| Name | Curative |
| Founded | 2020; launched its health plan in 2022 |
| Founders | Fred Turner (CEO), Isaac Turner (CTO), Tami Wilson-Ciranna (President) |
| Stack | Claude Platform, Claude Code, bespoke claims system |
| Growth | $150M Series B at a $1.275B valuation. 165,000+ members and 1,200+ employers (Dec 2025). 23,000 provider contracts signed with Gwen. 2,000 to 2,400 new contracts a week, up from 2,100 in all of 2025. |

Curative sells health insurance to employers, with $0 copays and $0 deductibles for in-network care once members complete a Baseline Visit. Curative didn’t start out in insurance. It started as a lab startup and ended up processing 10% of all US COVID-19 tests according to their internal estimates. As a result, they started working with nearly every insurer in the country.

Its British founders, used to a system where patients don’t pay for care, saw inefficiencies and set out to build a payer focused on prevention. They realized they had significantly underestimated how hard building a national network would be.

“Sometimes naivety is good in startups, because you don’t know that it’s impossible. And then along the way you figure out a way to make it not impossible,” said Curative CEO Fred Turner. “Last year we signed 2,100 contracts, twice as many as we did the year before, but at 2,000 a year, we realized it would still be a 30-year build. There is a reason there are only a handful of national networks and they were all built about 30 years ago.”

Curative needed to accelerate contract signings, but hiring alone couldn’t close a gap that size.

Their solution: Gwen, an agent that works one provider deal from initial outreach to signature, surrounded by smaller agents that review its rates, check its messages, answer its questions, and escalate to humans for non-standard pricing.

Here is how they built it and what broke along the way.

## Gwen: the provider contracts agent

Gwen works both inbound and outbound leads. Each run of Gwen handles a single provider, mostly on Claude Opus, so nothing from other deals influences it.

For example, if a practice fills in the form on Curative’s website, Gwen will research the practice and reply with proposed rates based on a purchased claims data set and price-transparency files payers are now required to publish. Gwen will show providers these market rate data to help with negotiations.

The rate reviewer runs on Sonnet. When Gwen wants to exceed its standard rate template, it writes out why, and the reviewer decides whether the rate makes sense.

“For a long time there was a big approval queue where Gwen had to get rates approved if she wanted to go a certain amount above the template, but we relaxed over time. Having a second agent review rates worked better than just giving Gwen more authority,” said Fred.

The Sonnet rate reviewer clears about two-thirds of Gwen’s requests and then anything non-standard goes to Fred for approval.

“The requests I see are from a big medical group or someone with a weird request that would come to me even if this wasn’t an agent-led motion,” said Fred.



[Showing characters 0 to 3674. Call web_fetch_exa with this URL and offset=3674 to read more.]
