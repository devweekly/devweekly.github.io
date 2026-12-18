---
title: "Introducing Claude Ship | Claude by Anthropic"
published: 2026-11-23
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/introducing-claude-ship
date_evidence: "Page publication metadata: 2026-11-23."
content_status: partial
captured_at: 2026-12-18
---

Author: Vatsal Bhatt, Director of Engineering

Introducing Claude Ship | Claude by Anthropic

# Introducing Claude Ship

Open a pull request and get back to building. Claude can now review pull requests, fix them, and approve the ones that a team's policy allows.

- Date November 23, 2026
- Reading time 6 min
- Share Copy link

Anyone who has opened a pull request knows how this goes. They start on the next thing, and then the review comes back. So they stop, dig back into the old code, push a fix, and wait for the review to run again. Then they go find someone to approve it.

There's a good reason it works this way. Most teams want a person to approve every change, and that's easy to keep up with when people write every line. But a lot of developers build with agents now. On the Claude Code team, Claude writes most of our code, and we wanted everything after the PR to move that fast too.

That's why we built Claude Ship, available today in beta. It can review PRs, fix them, and decide what's ready to merge based on policies each team sets. Teams stay in control of where it runs and which changes need a person. The goal: ship code as fast as teams write it.

> Eligible Claude Enterprise organizations can claim at least $10,000 in Claude Ship credits to use within 30 days of claiming. Claim by January 15, 2027. Terms apply.

### How Claude Ship works: review, fix, and approve

Claude Ship is made up of Code Review, which is already generally available, and two new agents in beta: PR Steward and Claude Approvals. Together, they take a pull request through review, fixes, and an approval decision so teams don't have to manage each step manually.

Code Review performs an in-depth review of pull requests against the codebase through multiple lenses. It collects findings, adversarially verifies them, categorizes them, and posts them to a PR. On the Claude Code team, where Claude's review is one layer of a broader process, merged PRs more than doubled from June to September while the share reverted fell by more than 40%. Code Review gives teams fast reviews, clear findings, and a choice of Quick, Standard, or Deep review levels for each repository.

PR Steward works to keep a PR green, but is designed not to approve or merge pull requests. It jumps in on failing CI checks, merge conflicts, and review feedback from Code Review, other review tools, or team members. After every push, it comments with what it changed and how to undo it. Developers can comment `@claude` with an instruction to steer the work, or `@claude stop` to have it step back.

From there, Claude Approvals applies an approval policy that the team writes as a file in the repository. Claude can approve routine changes on its own if the policy allows it, or can require deeper human sign-off for certain scenarios. It works like a smarter CODEOWNERS file. Teams can have Claude Approvals consider a variety of signals in its decision-making process, including Code Review findings or their own classifiers using natural language. For most customers, we recommend enabling this first in observe-only mode to build confidence before configuring branch protection to require Claude Approvals' green light.

## Two ways to get started

### For developers: `/ship` it from Claude Code

Developers can try Claude Ship on their own pull requests with the new `/ship` command in Claude Code. When a change is ready, they run `/ship`. Claude pushes it, opens the PR, reviews the change, and works on feedback and failing checks to help get it ready to merge. What can merge depends on the developer's permissions and the repository's branch rules.

### For admins and engineering leaders: set the rules, one repository at a time

Turning Claude Ship on for an entire repository puts it to 

[Showing characters 0 to 3737. Call web_fetch_exa with this URL and offset=3737 to read more.]
