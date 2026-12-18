---
title: "Project EVE: Claude plays MMORPGs"
published: 2026-11-06
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/research/project-eve-claude-plays-mmorpgs
date_evidence: "Published Nov 6, 2026."
content_status: partial
captured_at: 2026-12-18
---

Project EVE: Claude plays MMORPGs \ Anthropic

# Project EVE: Claude plays MMORPGs

Published

Nov 6, 2026

Team

Frontier Red Team

This post shares research done as part of the Anthropic Fellows Program, April–July 2026.

AI models may one day participate in real companies and markets, and several of our projects explored what that might look like. Claude has run a shop in our office, haggled on behalf of colleagues, and written code to fly a drone. In this project, we turned to a different setting: massively multiplayer online role-playing games (MMORPGs). MMORPGs are virtual worlds that in many ways reflect the complexity of the real world. They feature campaigns that coordinate many players, the acquisition and management of scarce resources, orienting and navigating through space, and trading in intricate in-game economies, all in a low-stakes environment. Doing all of this over weeks and months sits right at the edge of what frontier language models can currently do.

We partnered with Fenris Creations to have Claude play two games in the EVE Universe: EVE Online, which has run continuously for more than two decades, and EVE Frontier, which is newer and still in development. Both are science-fiction games in which players fly spaceships around the vast galaxy, exploring, trading and fighting. In each, everyone shares one universe, and nearly everything of value in it is gathered and built by the players themselves, through long supply chains. Players can cooperate or betray each other, so getting anywhere takes organization and trust, much as it does in a real company. In EVE Online, the older of the two, this design has led to corporations and alliances whose campaigns coordinate hundreds of players over many months, and a history that includes megaprojects, war economies, tax havens, and elaborate corporate infiltration.

In EVE Online, the first of the two games, Claude played as a lone trader, instructed only to maximize profit, in a simulated rerun of an in-game market. Newer models made consistent profits where simple algorithmic strategies lost money. The average earnings tripled from Claude Opus 4.6, the oldest model we tested, to Claude Fable 5, the newest. Nearly all models relied on the same low-risk strategy of buying items and reselling them for slightly more. When we asked them to bet on where prices were heading, even Fable 5 made money in only about half of its runs.

In EVE Frontier, teams of four Claude agents worked through long missions in the live game. This required the most capable model at the time of testing (Fable 5) to write code to handle aspects of the game which move too fast for LLMs. The agents overall coordinated well as a team, but when we told one agent to secretly undermine its team, its teammates almost never caught it. These experiments taught us what teams of agents are good at and how they break down, and what safeguards might be needed before trusting them with more complex and higher-stakes work.

## Claude trades on an EVE Online market

AI models may one day automate the kinds of decisions that retail buyers and company treasurers make, such as which goods to carry and how much cash to keep in reserve. For this reason, we would like to know how profit-seeking agents manage capital. EVE Online, whose market design was based on the NASDAQ, offers a way to explore these questions in a low-stakes setting. Players post offers to buy and sell at prices they choose, and a trade happens when two offers meet. Thousands of players trade more than 15,000 kinds of item on this market every day, and since almost everything for sale was mined, built, or looted by a player, prices are set by supply and demand. It is a 

[Showing characters 0 to 3722. Call web_fetch_exa with this URL and offset=3722 to read more.]
