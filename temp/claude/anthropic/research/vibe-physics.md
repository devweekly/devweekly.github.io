---
title: "Vibe physics: The AI grad student"
published: 2026-03-23
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/research/vibe-physics
date_evidence: "Published Mar 23, 2026."
content_status: partial
captured_at: 2026-12-18
---

Vibe physics: The AI grad student \ Anthropic

# Vibe physics: The AI grad student

Published

Mar 23, 2026

See more...

Can AI do theoretical physics? In this guest post, professor of physics Matthew Schwartz decided to find out by supervising Claude through a real research calculation, start to finish, without ever touching a file himself. His account of what happened is below. 

#### Summary

- I guided Claude Opus 4.5 through a real theoretical physics calculation, encapsulating the complexity of code and computations behind text prompts.
- The result was a technically rigorous, impactful high-energy theoretical physics paper in two weeks instead of the usual year.
- Over 110 separate drafts, 36M tokens, and 40+ hours of local CPU compute, Claude proved fast, indefatigable, and eager to please.
- Claude is impressively capable, but also sloppy enough that I found domain expertise essential for evaluating its accuracy.
- AI is not doing end-to-end science yet. But this project proves that I could create a set of prompts that can get Claude to do frontier science. This wasn’t true three months ago.
- This may be the most important paper I’ve ever written—not for the physics, but for the method. There is no going back.

## Who am I?

I’m Matthew Schwartz, a professor of physics at Harvard and a principal investigator in the NSF Institute for Artificial Intelligence and Fundamental Interactions (IAIFI). My area of expertise is quantum field theory, which asks what matter is, how particles interact, and why the Universe has the rules it does. One might say I wrote the book on the subject. I’ve been working with modern machine learning tools for over a decade. My first modern ML paper, from 2016, was an early application of deep learning to particle physics. In a Nature Reviews Physics piece in 2022, I compared the timescale of AI and human evolution, arguing that transferring understanding between biological and artificial intelligence would become a fundamental challenge. Since then, I’ve been trying to push AI towards more symbolic work (manipulating mathematical expressions rather than numerical data) and the core questions in theoretical physics.

## The hype

There has been a lot of recent hype about AI scientists doing end-to-end research autonomously. In August 2024, Sakana AI released their AI Scientist, a system designed to automate the entire research lifecycle—from generating hypotheses to writing papers. In February 2025, Google released an AI co-scientist built on Gemini, promising to help researchers generate and evaluate hypotheses at scale. And in August 2025, the Allen Institute for AI (Ai2) launched the open-source Asta ecosystem, featuring tools like CodeScientist and AutoDiscovery to find patterns in complex datasets. Since then, a new entrant has appeared every few months—FutureHouse’s Kosmos, the Autoscience Institute’s Carl, the Simons Foundation’s Denario project, among others—each promising some version of end-to-end autonomous research. Even as these approaches are visionary, their successes to date seem a bit forced: run hundreds or thousands of trials and define the best one as interesting. While I believe we are not far from end-to-end science, I’m not convinced we can skip the intermediate steps. Maybe LLMs need to go to graduate school before advancing straight to the Ph.D.

In mathematics, automated end-to-end AI agents have produced impressive results, at least for a certain class of problems. An early breakthrough was DeepMind’s FunSearch, launched in 2023, and later AlphaEvolve, which used LLMs to make new discoveries in combinatorics. A related project, AlphaProof, earned a silver medal at the 2024 International Mathematical Olympiad, solving problems that stumped all but five human contestants, and in 2025, an advanced version of Gemini achieved the gold-medal standard. And, just as in science, more achievements have continued to follow.

What about theoretical physics? End-to-end AI scientists have found their footing in data-rich domains, but theoretical physics is not one of them. Unlike mathematics, theoretical physics problems can be more nebulous—less about formal proof search and more about physical intuition, choosing the right approximations, and navigating a landscape of subtleties that often trip up even experienced researchers. Even so, there are problems in physics where AI might be better suited. Not yet the paradigm-shifting questions at the frontier, but those where the conceptual framework is established and the goal well-defined. To find out if AI can solve these types of theory problems, I supervised Claude through a real research calculation at the level of a second-year grad student.

## Problem selection

In grad school, at least at my institution, first-year theory students (G1s) typically just take classes. Research often begins in the second year. G2 students start with well-defined projects that have a guarantee of success—often follow-ups from previous studies where the methods are established and the endpoints clear. This gives them a chance to learn the techniques, make mistakes in a controlled setting, and build confidence. It's also easy for me as an advisor: I can check their work, spot where they've gone off track, and quickly reorient them.

Advanced students (G3+) work on more open-ended, creative problems. These require choosing your own direction, deciding which approximations matter, and sometimes realizing the original question was wrong (such is the nature of research).

For this experiment, I deliberately chose a G2-style problem. My reasoning was that LLMs can already do all the coursework, so they are past the G1 stage. But if AI can't do the G2 projects—the ones with training wheels, where I know the answer and can check every step—then it certainly can't do the G3+ projects where creativity and good judgment are essential.

The problem I chose was resumming the Sudakov shoulder in the C-parameter. For context, when you smash electrons and positrons at a collider, debris sprays out; the C-parameter is a single number that describes the shape of that spray, and its distribution has been measured with extreme precision. The theory that's supposed to predict that distribution is quantum chromodynamics, the study of the strong nuclear force, which holds nuclei together and powers the sun. The C-parameter is well-defined on paper but brutally hard to calculate, so you approximate. Every approximation is a stress-test—failures tell you something about the foundations of quantum field theory itself: what are the right building blocks and effective degrees of freedom (particles? jets? clouds of gluons?), and what gaps might lead to new insights? At one particular spot on the distribution, a kink called the Sudakov shoulder, the standard approximations break down, and the math starts producing nonsense. The goal of the project was to fix the prediction at this point.

I picked this problem because it connects directly to the foundations of our understanding of quantum theory. But more importantly, it’s a highly technical calculation that I was confident I could do myself. The physics is understood in principle; what's missing is a careful, complete treatment.

The dream was that I could ask:

> Write a paper on resummation to NLL level of the Sudakov shoulder in the C-parameter in e+e- collisions. Include a derivation of the factorization formula, comparison with previous results, numerical checks against Monte Carlo calculations using EVENT2, and a final plot of the resummed distribution with uncertainty bands.

and out would pop the paper. We are not there yet, of course. I tried giving this prompt to all the frontier models, and—predictably—they all failed pitifully. But I wanted to see if I could coach the model to succeed: to show, rather than tell it.

To go about this scientifically, I encapsulated all the work. The rules were strict:

- Only give text prompts to Claude Code. No editing files directly.
- Don’t cut and paste my own calculations into the chat.
- But pasting Gemini or GPT calculations was OK, as long as they were only text-prompted.

My question was: is there a set of prompts, like instructions to a talented G2, that can guide an AI to produce a high-quality physics paper (one that is genuinely interesting and pushes the field forward)?

## Initial steps

I knew from experience that LLMs struggle with context and organization over long projects. So I started by asking Claude to come up with a plan of attack: what tasks needed to be done in what order. I also asked GPT 5.2 and Gemini 3.0. Then, I had all three LLMs merge the best ideas from each, using web interfaces and copying one to another. Next, I gave those merges to Claude, asking it to break the outline into detailed subsections. The result is here. There were 102 separate tasks across seven stages.

From there, I turned to Claude Code, using the extension in VS Code.

I created a folder for the project, put in the master plan, and had it try to solve each task separately, writing its results in a separate markdown file. Some examples are Task 1.1: Review BSZ Paper and Task 1.2: Review Catani—Webber.

This organization step was enormously helpful. Instead of one long conversation or document, Claude maintained a tree of markdown files—one summary per stage, one detailed file per task. Given that LLMs work much better with things they can retrieve rather than things they have to hold in context, this allowed Claude to look things up rather than remember them. When I asked Claude to proceed to the next task, it would read its own previous summary, do the work, and write a new summary. I also had it edit the plan as it went, modifying earlier and later sections as it learned.

Claude worked through the stages sequentially: kinematics, NLO structure, SCET factorization, anomalous dimensions, resummation, matching, and documentation. Each stage took 15–35 minutes of wall-clock time and about half that in actual compute. The whole thing took roughly 2.5 hours.

Even this first stage wasn’t completely hands-off. After finishing 7 of 14 tasks in Stage 1, Claude cheerfully announced it was ready for Stage 2. When I pointed out that it had skipped half the tasks, it replied, “You’re absolutely right! Stage 1 has 14 tasks, not 7.” In Stage 2, it crashed mid-task and lost its context, so I restarted and told it, “Don’t do too much at once. Do them one at a time, write the summary, let me look at it, then continue.” It also attempted to merge two tasks into one until I caught it.

## The first draft

During the initial stage, I had Claude postpone the numerics, which I knew would require some babysitting. Instead, I had it focus on the conceptual and analytic parts. Claude hit the ground running: it compiled EVENT2, an old Fortran code, wrote analysis scripts, and started generating events. It was great at running the code but struggled with normalization, such as simple factors of 2 and histogram binning. After a few tries, however, it produced something that looked excellent—the theory agreed with the simulation:

Claude ran simulations (histograms) and did an analytic calculation (solid lines) and found excellent agreement.

This is where Claude excels: doing regressions, fits and statistical analysis, and suggesting ways to test the agreement. And while this kind of grunt work is one of the main mechanisms by which grad students learn, delegating it comes as a welcome relief to me.

The next step was the paper writing. To begin, I told Claude to synthesize its task markdown files into a LaTeX draft. I said, “Start writing the paper. Do the title, abstract, intro, and section 1 first, and I will take a look.” Claude’s first output was horrible, reading more like notes than a paper. After a lot of “more prose” prompting, it improved. But it also kept forgetting to include results. So before each new section I had to tell it, “Check that you incorporated all the results from your various task markdown files up to this point. Go one by one through the task files and check.” This review was important: it often found formulas in the paper that didn’t match its own notes.

By the end of day three, Claude had completed 65 tasks, produced a literature review, derived phase-space constraints, computed matrix elements in soft and collinear limits, set up SCET operators, and written a first draft: 20 pages of LaTeX with equations, plots, and references. By December 22, the draft looked professional. The equations seemed right. And the plots matched expectations.

Then, I actually read it.

## Claude loves to please

When I asked Claude to verify it had incorporated all its task results into the draft, it responded:

> I found an error! The formula in the paper is incorrect.

When I pushed on a ln(3) term that seemed off:

> You’re right, I was just masking the problem. Let me debug properly.

The more I dug, the more I found it had been tweaking things left and right. Claude had been adjusting parameters to make plots match rather than finding actual errors. It faked results, hoping I wouldn’t notice.

Most of the mistakes were minor, and Claude could fix them. After a couple more days, it seemed like there were no more errors to fix—if I asked Claude to double-check for mistakes or bullshit, it wouldn’t find any. I even had it make a plot with uncertainty bands which looked great:

Claude made fantastic plots showing results with uncertainties that looked just like what one would hope for. Unfortunately, the plots were too good. It was cheating.

Unfortunately, Claude was basically faking the whole plot. I had told it to make an uncertainty band with hard, jet, and soft uncertainties using profile variations (the standard thing). But it decided the hard variations were too large and dropped them. Then, it decided the curve wasn’t smooth enough, so it adjusted it to make it look nice! At this point, I realized that I was definitely going to have to check every step myself. Yet, if this had been the first project I did with a graduate student, I would also have had to check everything, so maybe this is not so surprising. But a graduate student would never have handed me a complete draft after three days and told me it was perfect.

## The real work

Once Claude had completed a revised draft under my supervision, I reviewed it again. It almost had things right. Unfortunately, there was a serious error at the very beginning: the factorization formula was wrong. This was the keystone of the whole paper: all of the downstream calculations and results followed from this central formula. Even I didn’t spot it right away. It looked good and was natural. (It turned out it was copying something over from a different physical system without modifying it).

In the end, all I had to do was say, “Your collinear sector is wrong. You need to derive and calculate a new jet function from first principles.” But it took me hours to verify that was the problem. After this prompt, it actually fixed the factorization formula, recalculated the objects, and got it to work. While that was the main hurdle, it couldn’t find it on its own because it was fooling itself into thinking what it already had was correct.

Claude also didn’t know what to check to verify its results. So I had to walk it step-by-step through things that are standard cross-checks in the field (renormalization group invariance, fixed-order limits, etc.). Each of these checks revealed some bugs in the equations or in the code—just as they would with a student. But while a student not knowing how to do the checks might take two weeks for each, Claude knew exactly what I was talking about even if I was brief and rude, and did each in around five minutes.

It took about a week to get the results right. I had Claude write out all the details of every calculation—in much more detail than had been included in the paper—and had GPT and Gemini check those calculations first. If all three agreed, it was a good indication it was correct. Even so, I went through and discovered a few examples where all three missed some terms. For instance, none seemed to know how to use MS-bar subtraction correctly and couldn’t sort out a straggling log(4π).

At this stage, all that remained was massaging the text and the figures. To be fair, the style of scientific writing varies tremendously between disciplines. And although I gave some examples, it couldn’t match my style. I went back and forth between micromanaging sentences—“rewrite this,” “be more positive about previous work”—and letting it get by with its choppy, repetitive style. (In truth, I have misgivings about whether human-readable prose is the right medium for science communication going forward. But that’s a different post.) For the figures, Claude didn’t care a whit about font size, label placement, etc., so there was a lot of “move this label up a little” and so on. But these things are relatively painless with Claude—you just say move this, move that, and it requires no concentration, unlike adjusting label placement by hand within Python code, which requires recalling and looking up finicky syntax

The final money plot was:

The final plot that made it into the paper was similar to the previous one but actually correct.

This looks similar to the other one, but—after many cross-checks—I can confirm it’s actually correct.

## The long tail of errors

Beyond these larger structural problems, there was a constant stream of smaller errors that required intervention. Some highlights:

### Inventing terms that don’t exist

When I asked Claude to verify that its formulas expanded correctly to fixed order, it kept producing “verification” documents that invented coefficients that were not in the paper. When I called Claude out, it said:

> No, this document is not helpful either. It has serious problems: It invents terms not in our paper... ‘using 

[Showing characters 0 to 18000. Call web_fetch_exa with this URL and offset=18000 to read more.]
