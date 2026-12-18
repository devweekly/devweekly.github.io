---
title: "How and when to use subagents in Claude Code | Claude by Anthropic"
published: 2026-04-07
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/subagents-in-claude-code
date_evidence: "Page publication metadata: 2026-04-07."
content_status: partial
captured_at: 2026-12-18
---

How and when to use subagents in Claude Code | Claude by Anthropic

# How and when to use subagents in Claude Code

A practical guide to Claude Code subagents: when they help, how to direct them, and the signals that tell you delegation is worth it.

Claude Code handles complex, multi-step projects well, but long sessions accumulate weight. Every file read, every tangent explored, every half-finished thought stays in the context window, slowing responses and driving up token costs.

Consider building a new feature in a large TypeScript monorepo. The main work is the implementation, but side tasks keep appearing: trace how an existing service handles auth, find the shared util for date formatting, check whether the design system already has a component close to what you need. None of these need the full project context, and running them inside the main session adds noise. What if you could run them in parallel?

Enter subagents. A subagent is an isolated Claude instance with its own context window. It takes a task, does the work, and returns only the result. Think of subagents as the browser tabs of a Claude Code session: a place to chase a tangent without losing the main thread.

In this article, we discuss when it makes sense to use subagents, how to invoke them, and when the overhead isn't worth it.

## What is a subagent?

Subagents are self-contained agents that operate with their own context windows. When Claude spawns a subagent, that assistant works independently to read files, explore code, or make changes. When it completes its task, the subagent returns only the relevant results to the main conversation.

Each subagent starts fresh, unburdened by the history of the conversation or invoked skills. Multiple subagents can run in parallel, and each can have different permissions: a research subagent might have read-only access, while an implementation subagent gets full editing capabilities.

Claude Code includes several built-in subagent types, including:

- General-purpose agents for complex multi-step tasks
- Plan agents that research codebases before presenting implementation strategies
- Explore agents optimized for fast, read-only code search

Claude Code often spawns subagents on its own to handle assigned tasks. It's also possible to direct that behavior explicitly and to define reusable specialists that Claude delegates to automatically. Knowing when to reach for subagents is what makes the feature useful.

## When should you use subagents?

Certain categories of work benefit clearly from subagent delegation. Learning to recognize them makes the feature far more effective.

### Research-heavy tasks

When understanding how something works is a prerequisite to changing it, a subagent can explore the codebase and return a summary rather than dumping dozens of files into the conversation.

The signal: Gathering context requires reading dozens of files.

The benefit: The main conversation stays clean, and synthesized findings arrive instead of raw content.

### Multiple independent tasks

When fixing errors across several files, updating patterns in multiple components, or making changes that don't depend on each other, parallel subagents complete the task faster.

The signal: Sub-tasks have no dependencies between them.

The benefit: Three subagents working simultaneously generally finish the task in less time.

### Fresh perspective needed

When an unbiased review of an implementation is the goal, a subagent provides a clean slate because it doesn't inherit the assumptions, context, or blind spots from the primary conversation.

The signal: Verification is needed without conversation history influencing the analysis.

The benefit: Cleaner, more objective feedback.

Pro-tip: The /clear command also resets context and conversation history, providing a similarly unbiased slate, but at the cost of losing that history entirely. A subagent achieves the same fresh perspective while the main conversation stays intact.

### Verification before committing

Before finalizing changes, an independent subagent can verify the implementation isn't overfitting to tests or missing edge cases.

The signal: A second opinion is warranted before committing code.

The benefit: Catches issues that familiarity with the code might obscure.

### Pipeline workflows

When a task has distinct phases (i.e., design, then implement, then test), each stage benefits from focused attention.

The signal: Sequential stages with clear handoffs.

The benefit: Each subagent concentrates on its phase, without context from other stages creating noise.

‍ Pro-tip: When a task requires exploring ten or more files, or involves three or more independent pieces of work, that's a strong signal to direct Claude toward subagents.

## How to direct subagent usage

Several methods exist for invoking subagents, ranging from simple conversation to automated workflows. The right starting point depends on the workflow, and sophistication can be layered on as patterns emerge.

### Conversational invocation

The most flexible approach is simply asking Claude to use subagents in conversation. This works across all Claude Code interfaces: terminal, VS Code, JetBrains, the web, and desktop applications.

Natural language patterns that reliably invoke subagents include:

- "Use a subagent to explore how authentication works in this codebase"
- "Have a separate agent review this code for security issues"
- "Research this in parallel. Check the API routes, database models, and frontend components simultaneously"
- "Spin up subagents to fix these TypeScript errors across the different packages"

Being explicit matters. Specify the scope, request parallel execution when tasks are independent, and describe the desired output.

Here's an effective prompt structure:

This prompt works because it clearly defines three independent tasks, explicitly requests parallel execution, and specifies the output format. Claude understands the intent and spawns appropriate subagents.

Tips for effective conversational invocation include:

- Scope tasks clearly. "Explore how payments work" beats "explore everything."
- Request parallelization explicitly. Say "these can run in parallel" or "work on all three simultaneously."
- Specify what should be returned. Summaries, specific findings, or recommendations. Naming the output format helps Claude deliver it.
- Ask for fresh context when unbiased analysis matters. "Use a subagent that does not see our previous discussion" ensures clean evaluation.

Pro-tip: When a subagent is taking a while, Ctrl+B sends it to the background. The conversation can continue while it runs, and results surface automatically when it finishes. The /tasks command shows anything running in the background.

### Custom subagents

When the same kind of subagent keeps getting requested (a security reviewer, a test writer, a docs proofreader), it can be defined once as a custom subagent.

Claude then delegates to it automatically whenever a task matches its description, no prompting required.

Custom subagents live as markdown files in `.claude/agents/` (project-level, shared with the team) or `~/.claude/agents/` (user-level, available across all projects). Each one gets its own system prompt, tool permissions, and optionally its own model.

The easiest way to create one is the /agents command, which walks through setup interactively and can generate a first draft from a description. The file can also be written by hand, for example:

With this in place, Claude routes matching work to the subagent automatically. It can also be invoked by name: "Have the security-reviewer look at the staged changes."

Custom subagents work best when:

- A specialist should be available for Claude to delegate to automatically when a task matches
- The work benefits from a tightly scoped system prompt and restricted tools
- The configuration should be shared across a team or reused across projects

Pro-tip: The description field is what Claude uses to decide when to delegate. Be specific about the trigger conditions, not just the capability. "Reviews code for security issues before commits" routes better than "security expert."

For the full configuration reference, including permission modes and how project and user subagents interact, see our Claude Code subagents docs.

### CLAUDE.md instructions

Custom subagents define who the specialists are. CLAUDE.md files define the rules for when Claude should reach for them. If every code review should go through a read-only subagent, or every architecture question should trigger a research pass first, CLAUDE.md is where that policy lives. Claude reads it at the start of every conversation, so the behavior stays consistent across sessions and teammates without anyone needing to remember to ask.

CLAUDE.md is a good fit for subagent instructions when:

- Code reviews should always use read-only subagents
- The project has specific research patterns Claude should follow
- Consistent behavior is needed across team members and sessions

Here’s an example of a simple CLAUDE.md file that triggers a subagent given specific conditions:

With the above CLAUDE.md file, every code review request automatically uses the defined pattern, eliminating the need to specify it each time.

For more on CLAUDE.md files, see Customizing Claude Code for your codebase: setting up a CLAUDE.md file and our Claude Code CLAUDE.md file docs.

### Skills

For complex multi-step workflows that run repeatedly, skills provide a reusable interface. Define a skill once in .claude/skills/, then invoke it with /skill-name or let Claude load it automatically when a task matches its description.

Skills differ from 

[Showing characters 0 to 9733. Call web_fetch_exa with this URL and offset=9733 to read more.]
