---
title: "AI R&D Risk Update: December 2026"
published: 2026-12-10
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/dec-2026-aird-risk-update
date_evidence: "Report title page: “December 10, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# December 2026 AI R&D Risk Update
URL: https://www.anthropic.com/dec-2026-aird-risk-update

## AI R&D Risk Update: December 2026

##### December 10, 2026 anthropic.com

1 Introduction 3  
2 Why we believe we have crossed the “Automated R&D in key domains” threshold 5  
2.1 Acceleration in overall AI capability progress 6  
2.1.1 AECI acceleration 6  
2.1.2 Other internal metrics of progress 9  
2.2 Attribution of R&D progress to AI 9  
2.2.1 Attribution from researcher self-reports 11  
2.2.2 State of fully autonomous R&D progress over time 12  
2.3 Overall conclusions 13  
3 Risk assessment and mitigations 17  
3.1 Risk assessment 17  
3.2 Current and forthcoming risk mitigations 20  
3.2.1 Delaying our next major pretraining run 20  
3.2.2 Allocating additional staff to risk mitigation work 20  
3.2.3 Risk assessments for internal training and deployment 20  
3.2.4 External evaluation 21  
3.2.5 Waiting periods before using new models for capabilities research 21  
3.2.6 Strengthening security 21  
3.2.7 Improving alignment training 22  
3.2.8 Monitoring and controlling internal agents 23  
4 Updates on our Frontier Safety Roadmap goals 24  
5 Implications for our recommendations for industry-wide safety 30  
6 Appendix 33  
6.1 Details related to our Responsible Scaling Policy 33  
6.1.1 RSP consequences of crossing the threshold 33  
6.1.1.1 Risk report obligations 33  
6.1.1.2 Commitments related to competitors 33  
6.1.2 How this report fits into our RSP 34  
6.2 Details related to AECI methodology 35  
6.2.1 Methodology for our primary AECI plot 35  
6.2.2 Multi-agent AECI trends 37  
6.2.3 AECI methodological uncertainty and robustness of estimates 39  
6.2.4 AECI benchmark distribution and difficulty 42  
6.3 Frontier Safety Roadmap goals 43  
2  

### 1 Introduction

This report is an update to our August 2026 Risk Report in which we discuss the risk  
implications of a recently developed internal model (“Model 7”) that crosses our  
Responsible Scaling Policy’s (RSP) threshold 1for “Automated R&D in key domains.”  
This does not mean that we believe our models are capable of fully automating AI R&D—in  
fact, we believe this is not the case. However, as complements to humans, they are capable  
of accelerating progress significantly. We expect that the continuation of this trend would  
likely lead to even greater acceleration, which could greatly increase risk absent deliberate  
pacing of the rate of AI progress.  
In our August Risk Report, we said that catastrophic risks from this threat model were  
low. We now think the best way to describe these catastrophic risks is as “uncertain.”  
Security is a central reason. As we said in August, it is very hard to have much assurance  
that any frontier model developer could stop highly sophisticated threat actors from  
stealing model weights or other key assets, or otherwise accessing frontier models, and  
using them to drive further acceleration. We have substantially improved our weight  
security for our strongest models and are resourcing several further security  
improvements (as discussed in Section 3.2.6), but keeping out the most capable threat  
actors is inherently extremely difficult and unlikely to be feasible for any frontier AI  
developer as of today. When combined with the strong capabilities of our best models (we  
now find it difficult to make confident statements about their limitations), we overall feel  
that we should not call risks “low,” although calling risk “high” or even “medium” would be  
an overstatement. Our overall posture is one of uncertainty.  
In light of this, we have:  
● Delayed our next major pretraining run by at least six weeks, primarily to improve model weight security and to make progress on alignment (smaller-scale AI R&D, sub-frontier or experimental training runs, and post-training of existing base models continue).  
● Adopted an experimental 14-day wait before using new frontier models for capabilities research. This was not in effect for the models in this report and may be revised.  

1 Our RSP says that this threshold triggers when we “observe or expect” a specified degree of AI-accelerated progress in model capabilities. We made a determination that we had triggered this threshold well before the deployment of this internal model, in light of our future expectations for such progress, rather than our observations of models at the time. We now believe this model crosses the threshold, without reliance on future expectations.

● Begun writing internal risk assessments, starting before the RL run and internal deployment of Model 7. For future frontier models, these will expand to include risk assessments before pretraining and external deployment, too. Our Responsible Scaling Officer’s approval is required before each substantially more powerful training run or deployment.  
● Strengthened our monitoring and controls for internal deployment (though important gaps in our monitoring remain).  
● Begun conducting a broader set of evaluations of the robustness of our security and alignment to reduce uncertainty about risks going forward. Many of these mitigations are discussed in Section 3.2 of this report and the recent essay We Must Pace the Frontier, Part 2, but we do not consider them a final response. Our goal is to reduce these risks to the point where a future update can make a strong case that they are low, and we are considering what further action this may require. In this report, we:  
● Present some evidence informing our conclusion that we have crossed the automated R&D threshold, although much of our evidence for this conclusion is redacted to protect sensitive details of our research and because it could help others, including threat actors, further accelerate the pace of AI development.  
● Describe our uncertain assessment of the risks from possession and internal deployment of this model with regard to R&D in other domains, although, again, we are withholding many details of our reasoning so as not to increase such risks further. Unlike analysis of risks from misaligned AI, public analysis of how threat actors might use our systems for military or otherwise geopolitically destabilizing purposes will very often not be in the public interest, as it may serve as an advertisement and guide for such threat actors to cause harm.  
● Discuss the heightened risk mitigations and caution we’ve begun implementing.  
● Provide an update on the Frontier Safety Roadmap goals we set out to achieve for this RSP threshold. We have completed four of the five goals, but have not completed the alignment subgoal of our “eyes on everything” goal.  
● Discuss our posture with respect to the recommendations for industry-wide safety from our RSP. We do not yet meet these recommendations. They are goals for the ecosystem as a whole, and reaching them will take shared standards for stronger mitigations and government action.  
● In an appendix, discuss how this report and the crossing of this threshold fit into our Responsible Scaling Policy.  

### 2 Why we believe we have crossed the “Automated R&D in key domains” threshold

The exact language of the “Automated R&D in key domains” threshold in version 3.4 of our Responsible Scaling Policy is as follows:

We will consider this threshold to be met if we determine that either (1) our models would be able to fully substitute for our entire set of Research Scientists and Research Engineers, at competitive costs (i.e., within a factor of 5); or (2) there is “dramatic acceleration” of the pace of AI progress for reasons that likely relate to the automation of AI R&D.

We would consider scenario (2) to have occurred where (a) we observe or expect double the rate of progress 2in AI aggregate capabilities compared to both the rate we’d expect and the fastest rate of extended progress 3 we’ve observed in the absence of significant AI contributions to AI R&D and (b) it is plausible that this doubling is substantially attributable to the automation of research and/or engineering (as opposed to other factors, such as increased headcount, compute, or general productivity), such that continuation of the trend in AI progress seems likely to lead to even greater acceleration.

We don’t think our models can fully substitute for our research staff, for reasons similar to those given in Section 3.4 of our August Risk Report, and we do not believe we are in scenario (1). We have determined that we are in scenario (2), though uncertainty remains.

We are interested in two values: 1. Overall acceleration: How much faster are we progressing now than we were before late 2025, whatever the cause? 2. AI speedup: How much faster are we progressing than we would be today without AI assistance?

3 Over at least three model generations.

2“Double the rate of progress” means “as much progress in one year as one would see in two years at baseline.” For example, if baseline progress involved a 3× scaleup in compute and a 3× improvement in algorithmic efficiency (for a 9× “effective scaleup”), “double the rate of progress” would entail something like an 81× effective scaleup. This is not the same idea as “doubling researchers’ productivity,” since doubling inputs does not necessarily double the rate of progress.

The RSP threshold for scenario (2) triggers if we observe or expect both of these values to be at least 2×.

The following subsections go through this in more detail:

● Section 2.1 covers our estimates of acceleration.  
● Section 2.2 discusses our estimates of how to attribute that change in progress rates, as well as the AI speedup value.  
● Section 2.3 discusses how these sources of evidence inform our overall expectations of aggregate capability progress and AI acceleration thereof.  

This threshold is about our overall state of progress as a company, and many of our best measurements of this progress (e.g., our Anthropic Epoch Capabilities Index, or AECI, trends) are often uncertain and take weeks or months to gather data for. As a result, it is difficult to confidently attribute a precise degree of acceleration to any specific AI model. Because our RSP considers this threshold to apply when we “observe or expect” a specified degree of AI-accelerated progress, we declared ourselves to have crossed the threshold before Model 7 had finished training, since our best estimate of the degree of acceleration at the time was already close to the RSP threshold and we expected Model 7’s increased capabilities to accelerate progress further (such that it was likely acceleration would then rise above 2×).

The evidence presented in this section is therefore mostly not about evaluations specific to Model 7, but rather about broader trends in model capability progress within the company (the most recent data from which are partially a result of internal deployments of Model 7). Making a determination around this threshold is a complex judgment call, and we think it could have been reasonable to instead identify a slightly earlier or later model as the first model to cross this threshold.

#### 2.1 Acceleration in overall AI capability progress

2.1.1 AECI acceleration

In our August Risk Report, we wrote that the capabilities of our finished models as of July 15 did not clearly appear to be improving faster than they had historically. Although Claude Mythos Preview was substantially above the historical capability trend, we were confident in attributing its gains to advances that were not significantly AI-assisted, and the Anthropic Epoch Capabilities Index (AECI) scores of our subsequently released models were broadly consistent with continued progress at the historical rate. However, with data from more recent internal models and changes to our methodological choices, a sustained

slope increase fits our aggregate capabilities index better than a one-time jump: that is, we believe the rate of progress on AECI is now durably faster than it was prior to late 2025.

Below, we show an updated plot of our models’ AECI scores, along with a fit that allows for a single change in slope. The trend includes some models (and early snapshots) that have been deployed only internally in cases where they advanced our internal capability frontier.

For internal models, we adopt a naming convention that builds on our August Risk Report and METR’s independent assessment of AI R&D acceleration at Anthropic. In this update, we assign each major internally deployed model without an existing public name at the time of publication a new number, in order of the time when the model was first internally deployed. Model 1 is as described in our August Risk Report. “Model 2 early” is the model referred to as “Model 2” in our August Risk Report. A later snapshot of the model referred to as “Model 3” in METR’s AI R&D assessment is now released as Claude Mythos 5.2. Model 4 is the same as in METR’s assessment. Models 5, 6, and 7 are subsequent internal models that have not been publicly released as of this update. We intend to use this naming convention going forward for consistency across public artifacts that discuss internal models.

[Figure 2.1.1.A] Anthropic Epoch Capabilities Index (AECI) scores of Claude models over time. The Epoch Capabilities Index (ECI) synthesizes performance across many benchmarks into one number per model. Our version of this metric, the Anthropic ECI (AECI), augments Epoch’s dataset with internal benchmark results, so scores are not directly comparable to Epoch’s public ECI leaderboard. Models are shown at their internal release dates. We generally report scores for the most capable internally deployed version of each model; for Claude Mythos Preview and Model 2, we also plot an earlier, less capable version because the most capable version was deployed significantly later. The pink line is the fitted trend, with a slope increase of 2.17×. Hollow points are significant models that did not advance our internal frontier and are not in the trend. Thin gray error bars show 95% confidence intervals (CIs) over 1,000 refits of the underlying item response theory (IRT) model, each resampling benchmarks with replacement (global error). Thick violet error bars come from the same refits, but measure each score’s movement relative to the three preceding releases (local error).

Our central estimate is that the AECI slope increased by 2.17× (95% CI 1.74× to 2.67×), with a trend break around October 2025. 4 This corresponds to an increase from about 15 AECI points per year before the break to about 33 points per year since. See Section 2.3.6 of the Claude Mythos Preview System Card for details on our high-level methodology for

4 Note that a trend break in late 2025 does not imply that we crossed the threshold at that time. The AECI is measured on finished models, so the start of the faster trend reflects research done earlier in 2025. In August, we attributed the acceleration in that period mainly to factors other than AI, and we still hold that view. We think AI’s contribution has grown since then, so the case for a 2× speedup relative to unassisted progress rates is much stronger for our current and future state than at the beginning of this trend (see Section 2.2).

computing AECI scores. For the error bars, we follow the approach described in Section 2.3.5.2 of the Claude Opus 5.5 System Card, with a minor change in how we perform bootstrap sampling.

We discuss our precise methodological choices and additional sources of uncertainty over these estimates in more detail in Appendix 6.2.

2.1.2 Other internal metrics of progress

As mentioned in our August Risk Report and discussed in METR’s review of the AI R&D section of that report, we track some other internal metrics related to AI R&D, including evidence of progress on benchmarks and metrics of algorithmic efficiency and overall model strength in pretraining and reinforcement learning (RL), as well as improvements to compute utilization, inference efficiency, and data efficiency. We do not include further details of these metrics here, but the data we observe is broadly consistent with the picture of significant and ongoing acceleration in our model training pipeline suggested by AECI trends, and with acceleration being attributable to factors other than an increase in the scale of training compute. (In some cases, these estimates could suggest progress at significantly more than 2× the historical rate, though we have high uncertainty over questions of interpretation.)

#### 2.2 Attribution of R&D progress to AI

The previous section discussed the overall level of acceleration we estimate. This section discusses how much of this acceleration is attributable to AI assistance, an inherently uncertain exercise.

We see moderately strong evidence of an acceleration in overall R&D progress around mid-to-late 2025, based on AECI data and other redacted metrics of internal progress. The AECI data point to a trend break in late 2025, but we would expect an acceleration in internal R&D to predate that break by some time, because AECI is a lagging indicator. 5

We believe that this initial acceleration was not substantially caused by AI: our August Risk Report states, “We are fairly confident in attributing the acceleration in 2025 to factors other than our use of AI models, though we also believe that our AI models have been a key factor in the faster trends continuing through the coverage date [July 15, 2026].” We see 5 AECI is a lagging indicator because it measures the output of research progress as realized in a final model, so each model’s score reflects company-wide research done before that model was trained. This means that the most recent AECI scores reflect research progress from humans assisted by earlier, less capable models, and additional AI speedup from our most recent models will only appear on AECI trends in the scores of future models.

little evidence of substantial AI speedup for most of 2025, and have identified specific non-AI factors around that time that would make such an acceleration plausible (though we are still uncertain about the precise attribution). But it now seems to us that our continued progress along this new trend (or possible acceleration beyond it) most likely is attributable in substantial part to AI.

[Figure 2.2.A] Illustrative schematic of how AI and non-AI factors may have contributed to recent AI R&D acceleration (highly uncertain and not to scale). Left: growth of capabilities over time. Right: the rate of progress, or the slope of each line on the left. Progress begins to accelerate from mid-to-late 2025 primarily owing to non-AI factors, but we now think AI assistance most likely accounts for a substantial part of the continued acceleration, and that progress might have slowed back down without it. We cannot observe the yellow line directly and are highly uncertain about it. The shaded range after today qualitatively indicates our uncertainty over how acceleration might continue, and is not a forecast. This plot is inspired by a similar plot from METR’s assessment of AI R&D acceleration at Anthropic in October 2026.

The above figure provides an illustrative schematic of our current understanding of these dynamics. The pink line represents the observed capabilities of our final models, as measured by metrics like AECI, which we believe are growing at a faster rate than they were historically. The blue line is one of the counterfactual scenarios from our RSP’s threshold definition: the progress we have historically observed, continued into the present. The yellow line is another counterfactual scenario from our RSP: the progress we think we would have observed had we lacked AI assistance for AI R&D. On the right panel,

we show the rates of this progress (i.e., the derivative of the overall capability trajectories on the left).

Although we have moderately good evidence about both the pink line and the blue line, we are very uncertain about the yellow line and cannot observe it directly: we do not know exactly what would have happened if we had not used AI assistance to perform any internal R&D work. 6 But we can hypothesize its shape based on our estimates of speedup over time. Since we believe there was little AI speedup in late 2025, when we first saw this acceleration, we expect that non-AI factors contributed most or all of the resulting change. But we now believe that there is significant AI speedup, for which we discuss some evidence below. As such, we believe it is likely that rates of AI progress would not be as high as they are now absent AI assistance, and would instead have slowed back down. Continued AI progress could plausibly accelerate the AI R&D rate even further, though this is not a forecast. We are not confident this illustrative picture is accurate; rather, it represents our current best assessment of the underlying drivers of progress.

2.2.1 Attribution from researcher self-reports

Lightweight surveys (e.g., Slack polls) of researchers’ subjective impressions of their acceleration at core R&D work suggest very high speedups (for Model 4, an average response of 12×), but we expect these to be overestimates and to provide only very loose evidence, since the estimates are generally very off-the-cuff and not well considered, and we believe many respondents estimated speedup in ways that don’t track the metrics we care about. 7 As such, we don’t focus on these surveys further in this update (although we have discussed these surveys in past writeups, and they are briefly covered in METR’s assessment of AI R&D acceleration at Anthropic in October 2026).

A practice we have found to be substantially more informative is to identify particular historical research advances and interview the specific researchers involved in those advances about the potential factors driving them (including how much longer such progress would have taken without AI assistance). It has increasingly been the case that

7In particular, we believe many respondents answer based on how long it would have taken them to do the work they are now doing with AI assistance, rather than how much more unassisted work would have been equivalently valuable to their current progress.

6In theory, we could try to run experiments to measure this counterfactual, but doing this in a realistic, high-signal way capturing company-wide research dynamics would be incredibly expensive, essentially creating a separate frontier AI company forbidden from using AI for R&D and running it for months to years (and even then there would be significant uncertainties and disanalogies about the results).

researchers attribute this progress to investigation of research directions that would have been much slower, or infeasible, for us to explore without Claude’s help. At a high level, we observe the following trends:

● For research discoveries prior to mid-2025, researchers reported little to no help from AI models in their work.  
● In mid-to-late 2025, some researchers reported moderate speedups, for example, a 1.5× speedup on a project whose implementation required writing large amounts of boilerplate code and doing some work in an unfamiliar programming language. Most researchers still reported no speedup.  
● In early 2026, most researchers reported moderate speedups with implementation and experimental velocity, but not with idea-generation or finding early signs of life in an idea.  
● In mid-2026, we saw similar trends (human idea-generation with sped-up experimental velocity), but stronger claims of speedup. Some researchers reported that they would not have made a particular discovery without AI assistance because it would have taken too long to be worthwhile.  
● By September 2026, researchers reported larger end-to-end speedups. We saw more accounts of progress that became worthwhile only due to implementation and experimentation speedups, and would not have been discovered at all without AI speedup. For instance, one idea from 2025 was only pursued once AI made it much cheaper to implement and test.  

We have not conducted more of these interviews in a systematic manner since September 2026, and our interviews were not evenly distributed across research areas.

Speedup may differ substantially in areas of capability research we surveyed less; due to considerations like Amdahl’s Law, overall progress could be bottlenecked by the least accelerated components. And because models are often most capable at tasks that can be crisply and verifiably measured on short-to-medium time horizons, we would expect that the areas of internal R&D in which we have the clearest ability to measure numerical speedup or identify discrete sources of specific training improvements are likely to be disproportionately accelerated by AI (such that our measurements may be biased toward overly high overall speedup estimates, simply by virtue of focusing on that which can be more easily measured).

2.2.2 State of fully autonomous R&D progress over time

Separately from AI R&D progress that stems from the ideas or plans of a particular human researcher, we have also been investigating the capacity of models to make fully autonomous research progress, in which a model generates the idea for, implements, and

validates a capability improvement without a human in the pipeline. A human might still review results and decide the improvement is worth including in production, or provide extremely high-level direction to a model about the arena in which to make improvements. These kinds of improvements could occur in many places in the model development pipeline, e.g., model architectures, training data, inference kernels, RL algorithms, etc.

Historically, we’ve seen essentially no area of the model training and deployment pipeline for which models were capable of end-to-end development of improvements worthy of being used directly in production. In recent months, we have begun to see some cases in which models make such progress autonomously, though the quality of this observational data and the maturity of efforts toward autonomous progress are highly variable across domains. What fully autonomous contributions we do observe are still not a large contributor to overall AI progress. This is an update from METR’s assessment of AI R&D acceleration at Anthropic in October, which described “signs of life” suggesting these cases of autonomous contributions could happen soon.

We report on this as a leading indicator of whether it may become technically feasible for AI R&D to approach full automation. Improvements to individual parts of our AI R&D pipeline fall on a spectrum whose far end is what our CEO has called “full RSI” (recursive self-improvement), or models that build their successors fully autonomously with no human intervention or understanding. We do not believe our models are capable of this today, but we think it’s plausible that AI systems across the industry could reach these capability levels in the relatively near future, absent pacing of the frontier. In a recent essay, our CEO argued that “full RSI” would be “dangerous and ill-advised” for any AI company. Section 3.2 outlines some steps we have been taking to pace our own development.

#### 2.3 Overall conclusions

In the following tables, we briefly summarize the sources of evidence discussed above and their numerical values for each of acceleration (how much faster aggregate capabilities are proceeding than the historical rate) and AI speedup (how much faster we are proceeding than we would be without AI assistance).

Estimate of acceleration Evidence quality

Evidence source

| AECI | 2.17× central estimate | (95% CI 1.74× to Moderate to strong, | but with |
| --- | --- | --- | --- |
| | 2.67×, wider ranges with | alternate significant lag time, | and |
| | methodology choices). | limited by benchmark | |
| | | saturation for recent | models. |
| Other | Indicates acceleration | over 2× in some Moderate for acceleration | of |
| internal | cases; details redacted. | these metrics in | some cases, |
| metrics | | but often highly | uncertain |
| | | how to relate this | evidence to |

overall progress. [Table 2.3.A] Sources of potential evidence for R&D acceleration at Anthropic that offer at least rough numerical estimates.

Estimate of AI speedup Evidence quality

Evidence source

| Lightweight | 12× average as of Model | 4. Very poor, as discussed | in |
| --- | --- | --- | --- |
| informal | | Section 2.2.1, and | likely a |
| surveys | | significant overestimate. | |
| Interviews | Wide range, roughly consistent | with Moderate, albeit | noisy. May |
| with | typical speedups of around | 2× or more focus on unusually | |
| individual | in September and plausibly | increasing AI-accelerated | work within |
| researchers | in recent months; recent | early research. No recent | interview |

evidence of fully autonomous progress. data. [Table 2.3.B] Sources of potential evidence for AI speedup at Anthropic that offer at least rough numerical estimates.

Although they are less directly relevant to our assessment of the AI R&D automation threshold, we also track a number of metrics related to acceleration in inputs to the R&D pipeline (like internal token spend or lines of code changed). We don’t report on these metrics in this update, but we think OpenAI’s recent blog post on research acceleration metrics was a valuable contribution for improving public transparency into the state of research acceleration at frontier AI companies, and we plan to report on many similar metrics soon in a forthcoming public artifact. At a high level, the metrics of this sort we have observed appear consistent with a picture of significant speedup over the course of 2026.

Overall, we think it is clear that we are experiencing significant acceleration in the overall pace of AI capability progress relative to historical (prior to late 2025) rates. Although we are uncertain about the exact degree of this acceleration, it is highly plausible that it exceeds a factor of 2, and our best guess is that this is the case. Our central estimate from AECI is 2.17×, though its confidence interval extends below 2×.

Although we don’t think this acceleratory trend was significantly AI-driven when it first started in 2025, the acceleration we observe in late 2026 seems likely to be substantially AI-driven, and it seems very plausible (though with significant uncertainty) that we are sped up in aggregate by a factor of 2 or more as well. This suggests that in the absence of AI acceleration, the non-AI factors driving increased progress in late 2025 would likely have diminished and led progress to slow back down, perhaps returning to historical progress rates.

Given that we believe current elevated rates of progress are driven substantially by AI acceleration, we expect that assistance from future, more capable models could plausibly dramatically increase such acceleration in the coming months, absent deliberate measures to pace the frontier (such as those we have already taken, described more in Section 3).

It may seem surprising that progress could speed up this much when we believe many areas of research are still heavily bottlenecked by human labor. We don’t think these are in tension. In theoretical models of these dynamics (e.g., Jones and Tonetti 2026), progress can accelerate well before the loop is closed: when AI takes over parts of the research process, the researchers who were doing that work can spend more of their time on the parts AI can’t yet do. This matches what our researchers describe. Coming up with promising ideas is one of the hardest parts of AI research, and as Claude has taken on more of the implementation and experimentation, researchers have been able to try more of their ideas, or revisit ones they had previously dropped because they were too costly to pursue.

Pacing the rate of AI development complicates the analysis of these risks. Until recently, while catastrophic risks remained low and AI’s capabilities at AI R&D were weaker, our observed rate of progress was generally a reliable proxy for the maximum rate of progress our models could support. 8 We could therefore assess AI-driven acceleration against a single counterfactual: the rate of progress without AI assistance. But under a pacing regime, the maximum potential rate of AI acceleration may increase even if observed rates 8 Of course, this oversimplifies. Many Anthropic research staff work in areas like alignment or safeguards, which would be a poor allocation of talent for the sole pursuit of capabilities. But these factors have generally been sufficiently consistent over time to allow for the sort of modeling of AI R&D rates we have performed historically.

remain steady or fall back. As we implement stronger measures to pace the frontier, a complete picture of the risks therefore requires assessing a second counterfactual: how fast AI R&D could progress if Anthropic, or a threat actor with access to its models, accelerated as fast as possible without regard for safety. We do not yet have a good way to assess this.

### 3 Risk assessment and mitigations

#### 3.1 Risk assessment

Our August Risk Report addresses the following threat model:

The threat: We believe that AI models could, in the next few years, have a broad range of capabilities that exceed human capabilities. In particular, most or all of the work needed to advance research and development in key domains—from robotics to energy to cyberwarfare to AI R&D itself—may become automatable.

If this is correct, there could be enormous benefits, but these benefits would come with several distinct but related concerns:

1. Sufficiently rapid progress in some areas of technology could change  
power structures both within and between nations. For example, if an  
authoritarian regime built a self-reinforcing lead in AI over the rest of  
the world, this lead could compound into a major advantage in  
science and technology—which could in turn translate to very sudden  
and disruptive advances in the ability to wage war, surveil citizens,  
and/or wield extremely powerful technology over the long term.  
2. If AI models develop dangerous goals while heavily automating R&D in  
key domains, they may cause unbounded harm—up to and including  
humanity losing control over civilization entirely—by leveraging novel  
technology and their access to it.  
3. If AI can be used to automate AI R&D itself, the result may be extreme  
acceleration in AI progress, putting a very broad set of risks on the  
table, including but not limited to those discussed in [the rest of the  
Risk Report].  

This section gives brief updates on how we see the above three risks in light of the growing levels of automation and acceleration of AI R&D that we have observed and expect in the future.

At a high level, we have crossed this threshold sooner—and with less generally capable AIs—than we had expected. We believe our AI systems do not fully substitute for our Research Scientists and Research Engineers, and they have many other weaknesses relative to humans in their general capabilities. However, their ability to autonomously execute on

particular tasks that are helpful for AI R&D—for example, designing and running experiments—has made them a major accelerant in this domain, and we see early signs of fully autonomous end-to-end work on some forms of R&D progress.

As a result, we believe the immediate risks from AI systems are generally moderately lower than we previously expected they would be at the time of crossing this threshold. However, we now believe these risks are best described as generally “uncertain” rather than as “low,” though we also believe that describing them as “medium” or “high” would be an exaggeration.

On the specific risks listed above:

Sufficiently rapid progress in some areas of technology could change power structures both within and between nations. For example, if an authoritarian regime built a self-reinforcing lead in AI over the rest of the world, this lead could compound into a major advantage in science and technology—which could in turn translate to very sudden and disruptive advances in the ability to wage war, surveil citizens, and/or wield extremely powerful technology over the long term.

We believe the most important risk in this category is the possibility that threat actors might use our AI systems (whether through product surfaces 9, compromised internal access, or stolen weights) or our compute multipliers (via leaked or stolen intellectual property) to accelerate their own AI progress. If these actors, once accelerated, proceeded rapidly to much more powerful AI systems, the result could be the sort of geopolitically destabilizing technological lead described above and/or severe loss-of-control incidents. Dramatic acceleration of threat actors beyond the reach of democratic governments could also make it much harder for policymakers to pace the global frontier of AI development effectively. It’s hard to say how the acceleration Anthropic derives from our AI systems compares with the acceleration threat actors might derive, but it broadly seems increasingly important to take precautions against this possibility (through strong security measures and strong safeguards against distillation and frontier AI R&D for externally deployed models).

It is also possible that our models could have relevant capabilities in other domains of R&D. We have begun building evaluations to assess this, but have not yet settled on a policy about how much information about these evaluations we will publish. Unlike analysis of risks from misaligned AI, public analysis of how threat actors might use our systems for

9 Note that this risk vector is not applicable to Model 7, as it is not externally deployed.

military or otherwise geopolitically destabilizing purposes will very often not be in the public interest, as it may serve as an advertisement and guide for such threat actors to cause harm.

As discussed below, we have made—and expect to further make—rapid progress on mitigations against misuse by even the most sophisticated threat actors. With this in mind, and with what we know of our models’ capabilities, we think it would be an exaggeration to call risks “medium” or “high,” but we lack the confidence to call them “low.”

If AI models develop dangerous goals while heavily automating R&D in key domains, they may cause unbounded harm—up to and including humanity losing control over civilization entirely—by leveraging novel technology and their access to it.

We believe risks from our current models remain low on this front: we believe our models remain sufficiently monitorable and lacking in the most dangerous forms of misalignment, although it is now difficult to argue these risks are low with the level of rigor we would prefer. We discuss these considerations further in our Alignment Risk Update.

However, we believe this situation could change substantially (and potentially rapidly) in the coming months. A slower rate of capability progress, potentially through deliberate pacing, would give us more time to implement and validate mitigations and develop a clearer scientific understanding of some of these risk factors. Without it, we are not confident that we will continue to assess this risk as low in future risk reports.

If AI can be used to automate AI R&D itself, the result may be extreme acceleration in AI 

[Showing characters 0 to 39505. Call web_fetch_exa with this URL and offset=39505 to read more.]
