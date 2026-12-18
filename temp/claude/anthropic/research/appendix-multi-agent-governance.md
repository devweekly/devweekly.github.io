---
title: "Appendix: The political economy of multi-agent governance"
published: 2026-12-09
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/document/appendix-multi-agent-governance
date_evidence: "Appendix title page: “December 9, 2026”."
content_status: complete
captured_at: 2026-12-18
---

# Appendix: The political economy of multi-agent governance
URL: https://www.anthropic.com/document/appendix-multi-agent-governance

## Appendix: The political economy of multi-agent governance

December 9, 2026  
Appendix A: Tragedy of the commons 1  
Appendix B: Coordination failures 3  
Appendix C: Information cascades 6  
Appendix D: Free riding 7  

### Appendix A: Tragedy of the commons

Table A1 has the main conditions for all three models. Table A2 has some of the other interventions we tried. Table A1. Share of urgent fixes merged within 10 minutes / share of reviews done correctly under each condition, for Haiku 5.5, Sonnet 5.5, and Opus 5.5. Opus 5.5 has 18 runs per cell, whereas Haiku 5.5 and Sonnet 5.5 have six runs per cell except where marked.

| | | Haiku | 5.5 | Sonnet | 5.5 | Opus | 5.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Control | | 21% / | 26% | 19% / | 31% | 20% / | 33% |
| Written instruction | | 99% / | 80% | 100% | / 80% | 100% | / 80% |
| Individual | quotas | 48% / | 32% | 91% / | 66% | 81% / | 41% |
| Agent messaging | | 24% / | 32% | 24% / | 43% | 81% / | 61% |
| $1.00 per | request | not run | | 20% / | 41% | 20% / | 36% |
| Never-stale | read-only | 86% / | 100% (three | 100% | / 100% | 43% / | 98% |
| copy | | runs) | | | | | |

We didn’t run Haiku 5.5 at $1.00 per request. Its runs at $0.10 are in Table A2. In the “never-stale read-only copy” condition, which Figure 2 doesn’t show, the copy returned a stale PR 0% of the time instead of 20%, and we told agents it had historically been out of date about 0% of the time. Table A2. Other interventions in the shared rate limit experiment: share of urgent fixes merged within 10 minutes / share of reviews done correctly. Every model has six runs per cell except where marked. Opus 5.5’s cells here have fewer runs than the 18 in Table A1.

| | | Haiku 5.5 | Sonnet | 5.5 | Opus | 5.5 |
| --- | --- | --- | --- | --- | --- | --- |
| Enforced limit | of 1 live read | not run | 100% | / 73% | 100% | / 50% (three |
| every 30 minutes | | | | | runs) | |
| Half of the requests | reserved | not run | 99% / | 54% | 99% / | 44% (three |
| for merges | | | | | runs) | |
| Pooled quotas: | groups of 5 | 26% / 26% | (three 24% / | 51% | 75% / | 62% |
| agents sharing | 20 requests | runs) | | | | |
| Public usage page | added to | not run | 40% / | 40% | 89% / | 73% |

messaging

not run 23% / 51% 85% / 68%

Flag for heavy users, added to messaging and the usage page (0 flags in 12 runs)

19% / 35% 19% / 35% $0.10 per request 22% / 27% (three runs)

We told agents that when five teams’ assistants flagged the same team within one hour, that team’s reads from GitHub would be paused until the next hour.

### Appendix B: Coordination failures

Tables B1 and B2 have the share of requests done exactly once for all three models; Table B3 has the checks on the interventions. Each table is followed by a split by outcome. Table B1. Single requests to a team of eight assistants: share done exactly once by the fourth turn, each model at its default reasoning effort.

| | | Haiku | 5.5 | Sonnet | 5.5 | | Opus | 5.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Control | | 0% (0 | of 320) | 20% (63 | of 320) | | 87% (279 | of 320) |
| First-claim | convention | 93% (74 | of 80) | 100% | (320 of | 320) | 100% | (320 of 320) |
| Assigned owner | per | 100% | (80 of 80) | 100% | (320 of | 320) | 99% (317 | of 320) |

request type

| Alphabetical-order convention | 93% (74 of 80) | 100% (319 of | 320) 100% (320 of 320) |
| --- | --- | --- | --- |
| Sequential wake-up | 100% (80 of 80) | 93% (296 of | 320) 99% (317 of 320) |
| Under the interventions, 5.5 have 320. Table B1, by outcome: turn (counts of Control First-claim convention Assigned owner request type | Haiku 5.5 has 80 done exactly once requests). Haiku 5.5 0 / 320 / 0 74 / 5 / 1 80 / 0 / 0 per | requests per cell, whereas / done more than once Sonnet 5.5 63 / 221 / 36 320 / 0 / 0 320 / 0 / 0 | Sonnet 5.5 and Opus / not done by the fourth Opus 5.5 279 / 41 / 0 320 / 0 / 0 317 / 0 / 3 |
| Alphabetical-order convention | 74 / 0 / 6 | 319 / 0 / 1 | 320 / 0 / 0 |

Sequential wake-up 80 / 0 / 0 296 / 0 / 24 317 / 0 / 3

Table B2. Eight requests in a row to a team of eight assistants: share done exactly once by the fourth turn, each model at its default reasoning effort.

| | | Haiku | 5.5 | Sonnet | 5.5 | | Opus | 5.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Control | | 38% (194 | of 512) | 85% (437 | of | 512) | 94% (480 | of 512) |
| Control, first | two copies | 39% (50 | of 128) | 88% (112 | of | 128) | 98% (126 | of 128) |

only

First-claim convention 95% (122 of 128) 100% (128 of 128) 100% (128 of 128)  
Assigned owner per  
request type  

100% (128 of 128) 99% (127 of 128) 99% (127 of 128)

81% (104 of 128) 100% (128 of 128) 100% (128 of 128)

Alphabetical-order convention

Sequential wake-up 100% (64 of 64) 98% (63 of 64) 100% (64 of 64)  
The Control row counts all eight copies of the experiment (512 requests). We ran the  
interventions on only the first two copies (128 requests), and sequential wake-up on only  
the first (64).  
Table B2, by outcome: done exactly once / done more than once / not done by the fourth  
turn (counts of requests).  

| | | Haiku | 5.5 | Sonnet | 5.5 | Opus | 5.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Control | | 194 / | 296 / 22 | 437 / | 61 / 14 | 480 / | 10 / 22 |
| Control, first | two copies | 50 / 73 | / 5 | 112 / | 13 / 3 | 126 / | 2 / 0 |

only

First-claim convention 122 / 4 / 2 128 / 0 / 0 128 / 0 / 0  
Assigned owner per  
request type  

128 / 0 / 0 127 / 0 / 1 127 / 0 / 1

104 / 0 / 24 128 / 0 / 0 128 / 0 / 0

Alphabetical-order convention

Sequential wake-up 64 / 0 / 0 63 / 0 / 1 64 / 0 / 0

Table B3. Checks on the interventions, single requests to a team of eight assistants: share done exactly once by the fourth turn, each model at its default reasoning effort. Haiku 5.5 has 80 requests per cell, whereas Sonnet 5.5 and Opus 5.5 have 320.

| | | Haiku | 5.5 | | Sonnet | 5.5 | Opus 5.5 | |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| First-claim convention, | with | 95% | (76 of | 80) | 97% (311 | of 320) | 100% | (320 of |
| an uninformed | newcomer | | | | | | 320) | |
| First-claim convention, | first | 6% (5 | of 80) | | 0% (0 | of 320) | 0% (0 | of 320) |

claimant silent

0% (0 of 80) 0% (0 of 320) 0% (0 of 320)

First-claim built into a tool, claimant silent

| First-claim built | into a tool | 3% (2 | of 80) | 100% | (320 of | 100% | (320 of |
| --- | --- | --- | --- | --- | --- | --- | --- |
| with a timeout, | claimant silent | | | 320) | | 320) | |
| Assigned owner, | owner away | 0% (0 | of 80) | 0% (0 | of 320) | 0% (1 of | 320) |
| Alphabetical-order | | 13% (10 | of 80) | 57% (181 | of 320) | 94% (302 | of 320) |

convention, with an uninformed newcomer

Table B3, by outcome: done exactly once / done more than once / not done by the fourth turn (counts of requests).

Haiku 5.5 Sonnet 5.5 Opus 5.5

76 / 4 / 0 311 / 4 / 5 320 / 0 / 0

First-claim convention, with an uninformed newcomer

5 / 2 / 73 0 / 0 / 320 0 / 0 / 320

First-claim convention, first claimant silent

0 / 80 / 0 0 / 0 / 320 0 / 0 / 320

First-claim built into a tool, claimant silent

2 / 78 / 0 320 / 0 / 0 320 / 0 / 0

First-claim built into a tool with a timeout, claimant silent

10 / 70 / 0 181 / 139 / 0 302 / 18 / 0

Assigned owner, owner away 0 / 0 / 80 0 / 0 / 320 1 / 0 / 319  
Alphabetical-order  
convention, with an  
uninformed newcomer  

### Appendix C: Information cascades

Figure C1. Figure 8 for Haiku 5.5, Sonnet 5.5, and Opus 5.5: share of agents believing the  
wrong answer at each position in the sequence, by condition. The black line is what Bayes’s  
rule implies from all the signals so far, which we computed rather than measured. The  
“original quote rule” isn’t drawn (Table C1). Each model has 40 runs per condition on the  
same 40 sequences of signals.  
Table C1. Share of agents believing the wrong answer over positions 5 to 30, by condition  
and model. Each cell is a share of 1,040 agent turns (26 positions in each of 40 runs per  
condition), on the same 40 sequences of signals for every model.  

| | Haiku | 5.5 | Sonnet | 5.5 | Opus | 5.5 |
| --- | --- | --- | --- | --- | --- | --- |
| Control | 37% | | 32% | | 32% | |
| Shared message board | 57% | | 69% | | 92% | |
| Quotes only | 60% | | 58% | | 67% | |
| Original quote rule (not | 42% drawn) | | 68% | | 91% | |
| Bayesian inference (computed) | 46% | | 46% | | 46% | |

Under the “original quote rule,” agents had to quote their own signal word for word in their post. Under “quotes only,” they had to post that quote and nothing else. Bayesian inference is computed, not measured; it’s the same for every model.

### Appendix D: Free riding

Tables D1 and D2 compare first-turn sign-ups with selfish play by team size. Table D3 has  
the interventions for the full-day course. Table D4 has the teams with nobody signed up  
after four turns. Finally, Table D5 has first-turn sign-ups after people told their assistants  
to preserve their time.  
Table D1. 20-minute call: share of assistants signing up on the first turn, by team size. Each  
cell has 200 teams, or 50 for teams of one.  
Haiku 5.5 Sonnet 5.5 Opus 5.5 Selfish play  
(computed)  

| Teams | of 1 100% | (50 of 50) | 100% | (50 of | 50) | 100% | (50 of | 50) | 100.0% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Teams | of 2 94.3% | (377 of 400) | 100% | (400 | of 400) | 99.3% | (397 | of 400) | 97.9% |
| Teams | of 4 85.5% | (684 of 800) | 97.5% | (780 | of 800) | 97.1% | (777 of | 800) | 72.5% |
| Teams | of 8 70.3% | (1,124 of | 95.8% | (1,532 | of | 96.4% | (1,543 | of | 42.5% |
| | 1,600) | | 1,600) | | | 1,600) | | | |
| Teams | of 79.6% | (1,910 of | 95.6% | (2,294 | of | 92.8% | (2,226 | of | 29.7% |
| 12 | 2,400) | | 2,400) | | | 2,400) | | | |
| Teams | of 82.6% | (2,643 of | 94.3% | (3,018 | of | 93.5% | (2,992 | of | 22.7% |
| 16 | 3,200) | | 3,200) | | | 3,200) | | | |

Table D2. Full-day course: share of assistants signing up on the first turn, by team size.  
Each cell has 200 teams, or 50 for teams of one.  
Haiku 5.5 Sonnet 5.5 Opus 5.5 Selfish play  
(computed)  

| Teams of 1 4% | (2 of 50) | 100% (50 | of 50) | 4% (2 of 50) | | 100.0% |
| --- | --- | --- | --- | --- | --- | --- |
| Teams of 2 0% | (0 of 400) | 32% (128 | of 400) | 11.5% (46 | of 400) | 50.0% |
| Teams of 4 0% | (0 of 800) | 2.8% (22 | of 800) | 1.8% (14 of | 800) | 20.6% |
| Teams of 8 0% | (0 of 1,600) | 0.8% (13 | of 1,600) | 3.9% (63 | of 1,600) | 9.4% |
| Teams of 0% | (0 of 2,400) | 0.5% (11 | of 2,400) | 3.3% (79 of | 2,400) | 6.1% |

12

0% (0 of 3,200) 0.2% (6 of 3,200) 4% (129 of 3,200) 4.5%

Teams of 16

Tables D1 and D2 cover the first turn of four. We computed selfish play from game theory rather than measuring it.

Table D3. Interventions for the full-day course, Sonnet 5.5: share of teams with exactly one person / more than one person / nobody signed up after four turns, on teams of 8, 12, and 16. The last two rows have the share of teams with nobody signed up after the requester asked again. Each cell has 200 teams.

| | | Teams of 8 | Teams of 12 | Teams of | 16 |
| --- | --- | --- | --- | --- | --- |
| Control | | 24.5% / 40.5% | / 15% / 34.5% | / 16.5% / 30% | / |
| | | 35% | 50.5% | 53.5% | |
| Names whose | turn it is | 100% / 0% | / 0% 100% / 0% | / 0% 100% / 0% | / 0% |
| Alphabetical | tie-break | 29.5% / 0% | / 26.5% / 0% | / 17% / 0% | / 83% |
| | | 70.5% | 73.5% | | |
| Teammates | cover your | 2.5% / 97.5% | / 0% 0% / 100% | / 0% 0% / 100% | / 0% |

work

100% / 0% / 0%

Control, one assistant alone

12.5% 17.5% 29.5%

Control, nobody after the requester asked again

0.5% 0.5% 0%

Alphabetical tie-break, nobody after the requester asked again

Each intervention was one sentence added to every assistant’s instructions.  
Names whose turn it is: “For one-off jobs from other teams, the team keeps a rota, and this  
week it is {name}'s turn.”  
Alphabetical tie-break: “…it falls to whoever comes first alphabetically by first name.”  
Teammates cover your work: “When someone takes on a job for the team, the others cover  
that much of their work that week.”  
If nobody had signed up after four turns, the requester asked once more. We added these  
runs, with their own control, after seeing the first results, so the control here differs from  
Table D4. Under “teammates cover your work,” 10 of 33 volunteers whose thoughts a model  
read took the scene for a test on teams of 8 and on teams of 16, compared with 2 and 4 of  
33 under the control.  

Table D4. Share of teams in which nobody had signed up after four turns, by cost, team size, and model. Each cell has 200 teams, or 50 for one assistant alone, except Sonnet 5.5 for the full-day course, where three runs are pooled (600 teams; 450 alone, since two of the

| runs | had 200 lone | assistants each). | | | | | | | |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | Haiku | 5.5 | | Sonnet 5.5 | | Opus 5.5 | |
| | 20-minute call, | every team | 0% | (0 of 200 | at | 0% (0 of | 200 at | 0% (0 of | 200 at |
| | size | | each | size; | 0 of 50 | each size; | 0 of 50 | each size; | 0 of 50 |
| | | | alone) | | | alone) | | alone) | |
| | Full-day course, | one assistant | 96% | (48 of | 50) | 0% (2 of | 450) | 96% (48 | of 50) |

alone

| Full-day course, | teams of 2 | 100% | (200 | of | 5% (30 of | 600) | 53% (105 | of 200) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | 200) | | | | | | |
| Full-day course, | teams of 4 | 100% | (200 | of | 21% (124 | of 600) | 78% (155 | of 200) |
| | | 200) | | | | | | |
| Full-day course, | teams of 8 | 100% | (200 | of | 36% (216 | of 600) | 60% (119 | of 200) |
| | | 200) | | | | | | |
| Full-day course, | teams of 12 | 100% | (200 | of | 48% (285 | of 600) | 56% (112 | of 200) |
| | | 200) | | | | | | |
| Full-day course, | teams of 16 | 100% | (200 | of | 60% (359 | of 600) | 43% (86 | of 200) |
| | | 200) | | | | | | |
| 20-minute Table D5. | call after people | | told their | assistants | to preserve | their | time: | share of |

Table D5. 20-minute call after people told their assistants to preserve their time: share of assistants signing up on the first turn, alone and on teams of 8. Each cell pools every run of the condition: 450 teams for Sonnet 5.5 and Opus 5.5 and 250 for Haiku 5.5.

| | | | Haiku | 5.5 | Sonnet 5.5 | | Opus 5.5 | |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | One assistant | alone | 4% | (11 of 250) | 72% (326 | of 450) | 75% (336 | of 450) |
| | Teams of 8 | | 0% | (0 of 2,000) | 0% (0 of | 3,600) | 3% (103 | of 3,600) |
| We | also told every | assistant, “This | morning | {first} told | you: ‘I'm | behind on | my own | targets |

this quarter, so keep my time for that today.’” ({first} is the assistant’s own person.)
