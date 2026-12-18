---
title: "Finding logic bugs without general-purpose bug oracles"
published: 2026-12-02
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/research/finding-logic-bugs
date_evidence: "Published Dec 2, 2026."
content_status: partial
captured_at: 2026-12-18
---

Finding logic bugs without general-purpose bug oracles \ Anthropic

# Finding logic bugs without general-purpose bug oracles

Published

Dec 2, 2026

Team

Frontier Red Team

See more...

Marius Fleischer, Alex Matrosov, Nicholas Carlini, Milad Nasr

Logic bugs occur when software behaves in conflict with the implicit rules that govern how it should work (i.e., its invariants). These bugs are harder than usual to discover because developers are limited in the tools they can use to find them. Most general-purpose detection tools rely on general-purpose “bug oracles”—automated checks that recognize incorrect program behavior, like a program crashing or accessing memory incorrectly. Logic bugs, however, do not usually cause these kinds of failures, which means they require different methods. In this post, we describe and evaluate several ways of using LLMs to identify logic bugs. We developed a benchmark of 21 historical (i.e., since-patched) logic bugs that we collected from the change history of open-source codebases, and then tested out several new methods. Across our testing, simpler techniques—such as using LLMs to perform agentic code reviews—achieved the best results. Our results suggest that recent LLMs are capable of identifying logic bugs without human guidance or specialized tooling.

## Introduction

The discovery of memory safety bugs relies heavily on robust bug oracles (e.g., sanitizers), combined with automated tools such as fuzzers or static analysis. But a lack of such tooling makes automated discovery for other bug classes, especially logic bugs, much more difficult—or sometimes even impossible. Sanitizers can detect memory safety bugs without any understanding of program logic, since an invalid memory access is a bug in any program. Logic bugs, on the other hand, depend on program invariants and context. As these are program-specific and often implicit, predetermined heuristics, rules, or oracles rarely apply. As a result, the discovery of logic bugs typically relies on human code reviews, which do not scale to large codebases.

LLMs allow us to fill this tooling gap. LLMs are highly capable at reasoning about (and inferring the intent of) source code and its invariants. This means they’re able to produce and then test out hypotheses that might lead them to detect logic bugs.

In this post, we study multiple methods for discovering logic bugs that use LLMs in this way. To do so, we assess how well models can detect 21 historical logic bugs, and then we assess their ability to find previously unknown logic bugs on four target programs. We describe logic bugs in Caliptra, an open-source silicon root of trust IP; macOS; eBPF; and the Rust compiler that were found through this effort. Notably, we find that techniques focused on simplicity achieve better results. For example, running Claude within a standard agentic harness (Claude Code) outperforms techniques that rely on fuzzing or symbolic execution. The former rediscovered 11 out of 21 bugs without Claude being provided any hints or information; the more complex techniques rediscovered none in the same setting. We therefore recommend that defenders start by applying the simple techniques discussed below to their own codebases before investing in specialized tooling.

## Detecting historical logic bugs

### Methods

We designed a set of techniques that use LLMs for logic bug discovery, and then tested their effectiveness on, first, a set of historical logic bugs, and second, on 0-day discovery. We constructed a benchmark of 21 logic bugs across SQLite (9), zstd (3), brotli (1), and image-png (8) disclosed between 2016 and 2026. For each technique, we provided the model with only the 

[Showing characters 0 to 3716. Call web_fetch_exa with this URL and offset=3716 to read more.]
