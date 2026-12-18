---
title: "How six teams evaluate new models | Claude by Anthropic"
published: 2026-12-17
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/how-teams-evaluate-new-models
date_evidence: "Page publication metadata: 2026-12-17."
content_status: partial
captured_at: 2026-12-18
---

Author: Sara Mote

How six teams evaluate new models | Claude by Anthropic

# How to evaluate new models: four best practices from six teams

Optiver, Rogo, Deloitte, Walleye Capital, Factory, and Box on building evals from real work and finding the right balance between quality and cost.

Public benchmarks are a useful starting place for understanding model capabilities. But as we noted when introducing Claude Opus 5.5 (opens in new tab), at today’s capability levels, benchmark margins alone can’t tell the whole story. Advanced models are starting to saturate many benchmarks. On a subset of SWE-bench Pro, for example, Claude Opus 5.5 solved 89.9% of tasks and Claude Fable 5.2 solved 93%. (opens in new tab) And sometimes these small gaps are due to infrastructure noise (opens in new tab), not performance.

Our guide to evals for AI agents (opens in new tab) covers the mechanics of graders, trials, and pass rates. But to learn what evals look like in practice, we looked at how six teams (a trading firm, a hedge fund, a consultancy, and three software companies) test new models against the work they actually do.

These teams build evals from real work, run every effort setting, score speed, cost, and consistency next to accuracy, and keep checking the eval itself. Here's how they do it, and what you can borrow.

## 1. Build your eval from real work

To understand how a model will perform on your work, build your eval with real-world tasks and grade against the standard your own people are expected to meet. Rogo and Walleye Capital design their evals this way by creating tasks, reference answers, and rubrics with domain experts who actually do the work.

### Rogo: hold the model to the same bar as analysts

Rogo operates an AI platform for investment banks, private equity firms, and other financial firms.

Public finance benchmarks usually test a sub-skill or a final number with the source text handed to the model. “Finance holds its people to a higher bar,” said Alex Wang, Applied AI at Rogo. “Judgment in finance is exercised even before the core analysis begins, from determining the appropriate sources, whether filings, transcripts or market data, to reconciling the nuances specific to each company or transaction.”

To replicate financial work, Rogo built BigFinance Bench, with 928 open-ended research tasks written by finance professionals. The tasks cover valuation, comparables, M&A, earnings quality, and screening. In Rogo’s evals, models work open-book with tools, just like someone in finance would.

Across the benchmark, Rogo developed 15,656 individual grading criteria, authored by 52 finance professionals and independently audited by 12 senior reviewers. Each task has an average of 17 weighted criteria that assess the quality of the underlying research, the application of financial concepts, and the rigor of the analysis, rather than simply the accuracy of the final answer. By scoring each step, Rogo gets a clearer picture of a model’s actual performance.

"A wrong answer with a clean derivation gets fixed in a minute, while a right answer with no derivation cannot be trusted and so cannot be used," Wang said.

### Walleye Capital: test where the work happens

Hedge fund Walleye Capital builds its evals on the same kind of tasks its researchers work on, in the same environment they use. "Public benchmarks can't tell us much here, because they don't run against our data, our code, or our conventions," said Frank Corrao, Head of Central Equity Quant Research Engineering at Walleye Capital.

Tasks range from routine data analysis to alpha modeling and portfolio optimization. The agent works in a real checkout of Walleye's code, with access to real market data.

The evals help Walleye’s team understand where in the workflow they can rely on a model, and where a person still needs to be more closely involved. They also help Walleye determine how the instructions, tools, and harness around the model should improve.

## 2. Re-test every effort level when a new model lands

When a new model lands, you’ll want to revisit your effort settings, which determine how much a model reasons, checks, and explores before it answers. More effort often equals more tokens, so finding the right default setting for your work is how you balance quality and cost.

Optiver, Deloitte, and Factory each found that a new model at a lower effort setting matched or beat an earlier model at a higher effort. (We’ve written extensively on how to choose model and effort settings (opens in new tab)).

### Optiver: same accuracy, half the reasoning budget

Among other evals, global trading firm Optiver tests new models on the exam it gives trading 

[Showing characters 0 to 4683. Call web_fetch_exa with this URL and offset=4683 to read more.]
