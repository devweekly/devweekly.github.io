---
title: "Building agents with Agent Skills | Claude by Anthropic"
published: 2026-01-22
source: claude.com
content_type: article
source_url: https://claude.com/resources/articles/building-agents-with-skills-equipping-agents-for-specialized-work
date_evidence: "Page publication metadata: 2026-01-22."
content_status: partial
captured_at: 2026-12-18
---

Building agents with Agent Skills | Claude by Anthropic

# Building agents with Agent Skills: Equipping agents for specialized work

Skills package domain expertise in files agents can access and apply—turning general-purpose agents into knowledgeable specialists for real work.

Agent Skills are organized folders of instructions, scripts, and resources, built around a SKILL.md file, that agents discover and load on demand to do specialized work.

A lot has changed since late 2024. MCP became the standard for agent connectivity with rapid adoption from industry leaders and the developer community. Claude Code launched as a general-purpose coding agent. And we launched the Claude Agent SDK, which now provides a production-ready agent out of the box.

But as we've built and deployed these agents, we keep running into the same gap: agents have intelligence and capabilities, but not always the expertise to effectively tackle real work. This led us to create Agent Skills. Skills are organized collections of files that package domain expertise - workflows, best practices, scripts - in a format agents can access and apply. They turn a capable generalist into a knowledgeable specialist.

In this post, we'll explain why we stopped building specialized agents and started building skills instead, and how this shift is changing how we think about extending agent capabilities.

## The new paradigm: code is all you need

Code has become a general-purpose interface for agents, so instead of building a separate agent for every domain, we now build general agents that work through code.

We used to think agents in different domains would look very different. A coding agent, a research agent, one for finance, one for marketing—each seemed to need its own tools and scaffolding. The industry initially embraced this model of domain-specific agents. But as models improved in intelligence and agent capabilities progressed, we converged on a different approach.

We came to see code less as just a use case and more as an interface for agents to do almost any digital work. Claude Code is a coding agent, but also a general-purpose agent that happens to work through code.

Consider working with Claude Code to generate a financial report. It can call APIs for research, store data in the filesystem, analyze it with Python, and synthesize insights. All of that happens through code. The scaffolding becomes as simple as bash and a filesystem.

But general capability isn't the same as expertise. When we started using Claude Code for real work, a gap emerged.

## The missing piece: domain expertise

General-purpose agents are missing domain expertise: they reason well through new problems, but they can lack the accumulated, organization-specific knowledge a seasoned professional brings to real work.

Ask yourself, who would you want filing your taxes: a math genius figuring it out from first principles, or an experienced tax professional who's filed thousands of returns? Most people would choose the tax professional. Not because they're smarter, but because they have the right expertise.

Agents today are like that math genius: brilliant at reasoning through novel situations, but often lacking the accumulated expertise of a seasoned professional. They can do amazing things with proper guidance. However, they're often missing important context, can't easily absorb your organization's expertise, and don't automatically learn from repeated tasks.

Skills bridge this gap by packaging domain expertise in a format that agents can progressively access and apply.

## What are Agent Skills?

Agent Skills are folders that package domain expertise and procedural knowledge (instructions, scripts, and reference files) in a format any compatible agent can discover and load when a task calls for it.

```javascript
brand-style-guidelines/
├── SKILL.md
├── docs.md
├── slide-decks.md
└── apply_template.py
```

The simplicity of skills is deliberate. Files are a universal primitive that works with what you already have. You can version them with Git, store them in Google Drive, and share them with your team. This simplicity also means skill creation isn't limited to engineers. Product managers, analysts, and domain experts are already building skills to codify their workflows.

For the full reference, see the Agent Skills documentation.

### What is a SKILL.md file?

A SKILL.md file is the one required file in every skill: YAML frontmatter with a name and description, followed by Markdown instructions the agent follows.

The frontmatter has two required fields, name and description:

- Name: Maximum 64 characters, using lowercase letters, numbers, and hyphens only. It can't contain XML tags or the reserved words "Anthropic" or "Claude."
- Description: Non-empty, with a maximum of 1,024 characters and no XML tags. It must say what the skill does and when to use it, because the agent matches requests against it.

The next section shows a minimal frontmatter example.

Beyond SKILL.md, the open specification defines three optional folders: scripts/ for executable code, references/ for documentation the agent loads on demand, and assets/ for templates and other resources. For the complete format, see the Agent Skills specification.

## How do Agent Skills work? Progressive disclosure

Skills can contain extensive information. To protect the context window and make skills composable, they use progressive disclosure: at runtime, only the metadata (name and description from the YAML frontmatter) is shown to the model.

```javascript
---
name: brand-style-guidelines
description: Anthropic's official brand colors and typography…
---
```

If Claude determines a skill is needed, it reads the full SKILL.md file. For additional detail, skills can include a references/ directory with supporting documentation loaded only on demand.

This three-tier approach means you can equip an agent with hundreds of skills without overwhelming its context window:

| Level | When it loads | Approximate token cost | What it contains |
| --- | --- | --- | --- |
| Metadata | At startup | About 100 tokens per skill | Name and description |
| Instructions | When the skill is triggered | Under 5k tokens | The SKILL.md body |
| Resources and code | As needed | None until accessed; scripts return only their output | Reference files, scripts, templates |

## Skills can include scripts as tools

Traditional tools have problems: some have poorly written instructions, the model can't always modify or extend them, and they often bloat the context window. Code, on the other hand, is self-documenting, modifiable, and doesn't need to be in context at all times.

Here's a real example: we kept seeing Claude write the same script to apply Anthropic styling to slides. So we asked Claude to save it as a tool for itself:

```javascript
# anthropic/brand_styling/apply_template.py
import sys
from pptx import Presentation

if len(sys.argv) != 2:
    print("USAGE: apply_template.py <pptx>")
    sys.exit(1)

prs = Presentation(sys.argv[1])
for slide in prs.slides:
    ...
```

The corresponding documentation in slide-decks.md simply references this script:

```javascript
## Anthropic Slide Decks
- Intro/outro slides
  - background color: `#141413`
  - foreground color: oat
- Section slides:
  - background color: `#da7857`
  - foreground color: `#141413`

Use the `./apply_template.py` script to update a pptx file in-place.
```

## Agent Skills vs. MCP: what's the difference?

Agent Skills and MCP solve different problems: MCP servers connect an agent to external tools and data, while skills give it the procedural knowledge to use those connections well.

Skills and MCP servers work together naturally. A competitive analysis skill might coordinate web search, internal databases via MCP, Slack message history, and Notion pages to synthesize a comprehensive report.

| Option | What it provides | When it loads | Context cost | Trade-off |
| --- | --- | --- | --- | --- |
| Agent Skills | Procedural knowledge and scripts | On demand | About 100 tokens per skill until triggered | Depends on a well-written description to trigger |
| MCP servers | Connections to external tools and data | When the agent calls them | Varies | Provide access, not know-how |
| Prompts | Conversation-level instructions for one-off tasks | Every conversation they're included in | Always in context | The same guidance gets repeated across conversations |
| Traditional tools | Fixed functions | Always available | Descriptions in context | The model can't always modify or extend them |

## The skills ecosystem

The skills ecosystem has emerged quickly, and so far we've seen three major types of skills being built:

### Foundational skills

These provide core capabilities everyone needs: working with documents, spreadsheets, presentations, etc. They encode best practices for document generation and manipulation. You can see what this looks like in practice by exploring the foundational skills in our public repository.

### Partner skills

As skills standardize how agents interact with specialized capabilities, companies are building skills to make their services agent-accessible. K-Dense, Browserbase, Notion, and many others are creating skills that integrate their services directly, extending Claude's capabilities in specific domains while maintaining the simplicity of the skills format.

### Enterprise skills

Organizations build proprietary skills encoding their internal processes and domain expertise. Skills help capture the specific workflows, compliance requirements, and institutional knowledge that make an agent useful for enterprise work.

## Trends we see



[Showing characters 0 to 9705. Call web_fetch_exa with this URL and offset=9705 to read more.]
