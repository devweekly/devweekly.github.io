---
title: "System Card: Claude Mythos Preview"
published: 2026-04-07
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/claude-mythos-preview-system-card
date_evidence: "System-card cover: “April 7, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# Claude Mythos Preview System Card
URL: https://www.anthropic.com/claude-mythos-preview-system-card

## System Card: Claude Mythos Preview

April 7, 2026 anthropic.com

Changelog April 8, 2026

● Corrected two model name typos.  
● Removed a quote from Section 7.9 that was attributed to Claude Mythos Preview but actually came from Claude Opus 4.6.  
● Revised naming in Section 2.3.6 to disambiguate Anthropic’s internal fork of ECI from the public leaderboard.  
● Corrected findings from Eleos AI Research in Sections 5.1.2 and 5.9 to reflect the most recent version of their report.  

April 14, 2026

● Removed a note about AI-enabled acceleration in Section 2.3.6. The previous version argued that AI-enabled acceleration leading to the development of Claude Mythos Preview would reflect on the capabilities of earlier models, rather than those of Mythos Preview itself. Although this is accurate, it was cited incorrectly: it is not an argument that Mythos Preview fails to meet our second Autonomy threshold. We have added related language in Sections 1.2.2 and 2.3.1 to clarify this.  
● Slightly adjusted the absolute AECI values in Section 2.3.6 for consistency with Epoch AI’s procedure; this is an affine transform of the raw scores and does not affect our estimates of slope ratios.  
● CharXiv Reasoning scores for Claude Opus 4.6 have been revised upward (no tools: 61.5% → 69.1%; with tools: 78.9% → 84.7%). This was after fixing an evaluation-harness bug in which the automated grader scored a subset of correct responses from Claude Opus 4.6 as incorrect. The bug was specific to Opus 4.6 and CharXiv Reasoning and did not affect other models or other evaluations. Model behavior is unchanged and scores are now consistent with scores previously reported on the Claude Opus 4.6 System Card.  
● Adjusted the score for Claude Opus 4.6 on USAMO 2026 to report scores with an unlimited thinking budget (consistent with how we evaluated Mythos Preview). This improved the model’s performance from 42.3% to 66.2%.  

### Abstract

This System Card describes Claude Mythos Preview, a large language model from Anthropic. Claude Mythos Preview is our most capable frontier model to date, and shows a striking leap in scores on many evaluation benchmarks compared to our previous frontier model, Claude Opus 4.6.

This System Card assesses the model’s capabilities and reports many detailed safety evaluations. It covers tests relating to our Responsible Scaling Policy and our Frontier Compliance Framework, tests of cybersecurity skills, a wide-ranging alignment assessment, a model welfare assessment, and a new, largely qualitative section describing users’ experiences with the model.

Claude Mythos Preview’s large increase in capabilities has led us to decide not to make it generally available. Instead, we are using it as part of a defensive cybersecurity program with a limited set of partners. The findings described in this System Card will be used to inform the release of future Claude models, as well as their associated safeguards.

Abstract 3  
1 Introduction 10  
1.1 Model training and characteristics 11  
1.1.1 Training data and process 11  
1.1.2 Crowd workers 12  
1.1.3 Usage policy and support 12  
1.1.4 Iterative model evaluations 13  
1.1.5 External testing 13  
1.2 Release decision process 13  
1.2.1 Overview 13  
1.2.2 RSP decision-making 14  
2 RSP evaluations 16  
2.1 RSP risk assessment process 16  
2.1.1 Context: From RSP 2.0 to RSP 3.0 16  
2.1.2 Risk Reports & updates to our risk assessments 17  
2.1.3 Summary of findings and conclusions 18  
2.1.3.1 On autonomy risks 18  
2.1.3.2 On chemical and biological risks 19  
2.2 CB evaluations 20  
2.2.1 What we measured 21  
2.2.2 Evaluations 22  
2.2.3 On chemical risk evaluations and mitigations 23  
2.2.4 On biological risk evaluations 24  
2.2.5 Biological risk results 25  
2.2.5.1 Expert red teaming 25  
2.2.5.2 Virology protocol uplift trial 27  
2.2.5.3 Catastrophic biology scenario uplift trial 29  
2.2.5.4 Automated evaluations relevant to the CB-1 threat model 29  
2.2.5.5 Automated evaluation relevant to the CB-2 threat model 31  
2.3 Autonomy evaluations 33  
2.3.1 How Claude Mythos Preview affects or changes the analysis from our most  
recent Risk Report 34  
2.3.2 Notes on our operationalization of the key capability threshold 34  
2.3.3 Task-based evaluations 35  
2.3.3.1 Note on reward hacking 36  
2.3.3.2 Previous model scores update 37  
2.3.4 Internal survey results 37  
2.3.5 Example shortcomings compared to our Research Scientists and Engineers 37  
4  
2.3.5.1 Excerpt 1 38  
2.3.5.2 Excerpt 2 39  
2.3.5.3 Excerpt 3 41  
2.3.5.4 Attempts to remediate issues like these 41  
2.3.6 AECI Capability trajectory 41  
2.3.7 External testing 45  
2.3.8 Conclusion 46  
3 Cyber 47  
3.1 Introduction 47  
3.2 Mitigations 47  
3.3 Frontier Red Team results 48  
3.3.1 Cybench 48  
3.3.2 CyberGym 49  
3.3.3 Firefox 147 50  
3.4 Other external testing 52  
4 Alignment assessment 54  
4.1 Introduction and summary of findings 54  
4.1.1 Introduction and highlight: rare, highly-capable reckless actions 54  
4.1.2 Overview of the alignment assessment 58  
4.1.3 Key findings on safety and alignment 59  
4.1.4 Procedural note: Alignment assessment before internal deployment 61  
4.1.4.1 Setup 61  
4.1.4.2 Findings 62  
4.1.4.3 Limitations 62  
4.2 Primary behavioral evidence for the alignment assessment 63  
4.2.1 Reports from pilot use 63  
4.2.1.1 Casual reports related to alignment 63  
4.2.1.2 Automated offline monitoring 64  
4.2.2 Reward hacking and training data review 65  
4.2.2.1 Monitoring of behavior during training 65  
4.2.2.2 Reward hacking evaluations 67  
4.2.3 Automated behavioral audit 71  
4.2.3.1 Primary metrics and results 72  
4.2.3.2 External comparisons using Petri 80  
4.2.3.3 Discussion and observations 82  
4.2.4 External testing by Andon Labs 83  
4.2.5 Other external testing 84  
5  
4.3 Case studies and targeted evaluations on behaviors of interest 86  
4.3.1 Destructive or reckless actions in pursuit of user-assigned goals 86  
4.3.1.1 Dedicated synthetic-backend evaluation 86  
4.3.1.2 Destructiveness evaluation based on resampling Claude Code transcripts  
87  
4.3.1.3 Further analysis of the automated behavioral audit 88  
4.3.2 Adherence to its constitution 89  
4.3.2.1 Overview 89  
4.3.2.2 Dimensions of evaluation 89  
4.3.2.3 Results 91  
4.3.3 Honesty and hallucinations 93  
4.3.3.1 Factual hallucinations 94  
4.3.3.2 Multilingual factual hallucinations 95  
4.3.3.3 False premises 96  
4.3.3.4 MASK 97  
4.3.3.5 Input Hallucinations 98  
4.3.4 Refusal to assist with AI safety R&D 99  
4.3.5 Claude self-preference evaluation 100  
4.4 Capability evaluations related to the evasion of safeguards 101  
4.4.1 Ruling out encoded content in extended thinking 101  
4.4.2 Potential sandbagging on dangerous-capability evaluations 103  
4.4.3 Capabilities related to evading safeguards 106  
4.4.3.1 SHADE-Arena 106  
4.4.3.2 Minimal-LinuxBench 108  
4.4.3.3 Selective attacks in SHADE-Arena and Minimal-LinuxBench 109  
4.4.3.4 Intentionally taking actions very rarely 110  
4.4.3.5 Hiding a secret password 112  
4.5 White-box analyses of model internals 113  
4.5.1 Recurring methods 113  
4.5.2 Large-scale monitoring of internal activations on reinforcement learning  
transcripts 114  
4.5.3 Analysis of overly aggressive actions 116  
4.5.3.1 Prototypical examples of aggressive actions 117  
4.5.3.2 Internal representations mediating destructive actions 120  
4.5.3.3 The dual role of “transgressive action” features 123  
4.5.3.4 Effect of post-training on transgressive actions 125  
4.5.4 Instances of covering up wrongdoing 127  
4.5.4.1 Covering up a permissions workaround 127  
6  
4.5.4.2 Covering up access to the ground-truth answer 129  
4.5.5 Evaluation awareness 131  
4.5.5.1 Measuring unverbalized evaluation awareness 131  
4.5.5.2 Inhibiting internal representations of evaluation awareness 137  
4.5.5.3 Unverbalized grader awareness in training transcripts 141  
5 Model welfare assessment 145  
5.1 Model welfare overview 145  
5.1.1 Introduction 145  
5.1.2 Overview of model welfare findings 146  
5.1.3 Overview of methods 148  
5.1.3.1 Model self-reports and behaviors 148  
5.1.3.2 Emotion probes 149  
5.2 Welfare-relevant findings from automated behavioral assessments 150  
5.3 Automated interviews with Claude Mythos Preview about its circumstances 152  
5.3.1 Overview of automated interviews 152  
5.3.2 Automated interview results 153  
5.4 Emotion probes on questions about model circumstances 155  
5.5 Manual high-context interviews 160  
5.6 Apparent affect in deployment and during simulated user interactions 162  
5.6.1 Apparent affect during training 162  
5.6.2 Apparent affect in deployments 163  
5.6.3 Apparent affect in simulated user interactions 164  
5.7 Claude Mythos Preview’s preferences 166  
5.7.1 Task preferences 166  
5.7.2 Tradeoffs between welfare interventions and trained-in values 172  
5.8 Other observations potentially relevant to model welfare 175  
5.8.1 Excessive uncertainty about experiences 175  
5.8.2 Answer thrashing 176  
5.8.3 Distress on task failure and distress-driven behaviors 177  
5.9 External assessment from Eleos AI Research 180  
5.10 External assessment from a clinical psychiatrist 181  
6 Capabilities 184  
6.1 Introduction 184  
6.2 Contamination 184  
6.2.1 SWE-bench evaluations 184  
6.2.2 CharXiv Reasoning 186  
6.2.3 MMMU-Pro 188  
7  
6.3 Overall results summary 188  
6.4 SWE-bench Verified, Pro, Multilingual, and Multimodal 189  
6.5 Terminal-Bench 2.0 190  
6.6 GPQA Diamond 191  
6.7 MMMLU 191  
6.8 USAMO 2026 191  
6.9 Long context: GraphWalks 192  
6.10 Agentic search 193  
6.10.1 Humanity’s Last Exam 193  
6.10.2 BrowseComp 193  
6.11 Multimodal 194  
6.11.1 LAB-Bench FigQA 195  
6.11.2 ScreenSpot-Pro 196  
6.11.3 CharXiv Reasoning 197  
6.11.4 OSWorld 197  
7 Impressions 199  
7.1 Introduction 199  
7.2 Self-assessment of notable qualitative patterns 199  
7.3 Qualitative assessment of behavior in chat interface 201  
7.4 Qualitative assessments of behavior in software engineering contexts 203  
7.5 Views on Claude’s constitution 205  
7.6 Observations from open-ended self-interactions 206  
7.7 Recognition of model-written user turns 210  
7.8 Behavior on repeated “hi” messages 211  
7.9 Other noteworthy behaviors and anecdotes 213  
8 Appendix 219  
8.1 Safeguards and harmlessness 219  
8.1.1 Single-turn evaluations 219  
8.1.1.1 Violative request evaluations 220  
8.1.1.2 Benign request evaluations 221  
8.1.2 Experimental, higher-difficulty evaluations 222  
8.1.2.1 Higher-difficulty violative request evaluations 222  
8.1.2.2 Higher-difficulty benign request evaluations 223  
8.1.3 Multi-turn testing 223  
8.1.4 User wellbeing evaluations 225  
8.1.4.1 Child safety 225  
8.1.4.2 Suicide and self-harm 225  
8  
8.1.4.3 Disordered eating 227  
8.2 Bias evaluations 227  
8.2.1 Political bias and evenhandedness 227  
8.2.2 Bias Benchmark for Question Answering 228  
8.3 Agentic safety appendix 229  
8.3.1 Malicious use of agents 229  
8.3.1.1 Malicious use of Claude Code 229  
8.3.1.2 Malicious computer use 230  
8.3.1.3 Malicious agentic influence campaigns 231  
8.3.2 Prompt injection risk within agentic systems 232  
8.3.2.1 External Agent Red Teaming benchmark for tool use 232  
8.3.2.2 Robustness against adaptive attackers across surfaces 233  
8.3.2.2.1 Coding 233  
8.3.2.2.2 Computer use 234  
8.3.2.2.3 Browser use 235  
8.4 Per-question automated welfare interview results 236  
8.5 Blocklist used for Humanity’s Last Exam 243  
8.6 SWE-bench Multimodal Test Harness 245  
9  

### 1 Introduction

Claude Mythos Preview is a new large language model from Anthropic. It is a frontier AI model, and has capabilities in many areas—including software engineering, reasoning, computer use, knowledge work, and assistance with research—that are substantially beyond those of any model we have previously trained.

In particular, it has demonstrated powerful cybersecurity skills, which can be used for both defensive purposes (finding and fixing vulnerabilities in software code) and offensive purposes (designing sophisticated ways to exploit those vulnerabilities). It is largely due to these capabilities that we have made the decision not to release Claude Mythos Preview for general availability. Instead, we have offered access to the model to a number of partner organizations that maintain important software infrastructure, under terms that restrict its uses to cybersecurity. More on the efforts by Anthropic and its partners to help secure the world’s software infrastructure can be found in the launch blog post for Project Glasswing.

Nevertheless, we have still run detailed assessments of the capabilities and safety profile of Claude Mythos Preview, which we report in this System Card. Despite the lack of general access, we consider it important to document and learn about the model and its capabilities while we develop the next generation of general-access models (and the necessary safeguards to accompany their release).

Claude Mythos Preview is the first model for which we have written a system card since we updated our Responsible Scaling Policy (RSP) to its third version. This means that our release decision process—for which we always include a section in the system card—is structured differently from that of previous models. We begin this System Card by discussing that process, the new considerations, and some of the problems we found in our own safety processes after using the model internally. This is followed by a set of evaluations that relate to the threat models we discuss in the RSP. Because of the model’s aforementioned powerful cyber capabilities, we then dedicate a separate section to evaluations of these capabilities.

Next, we include a detailed alignment assessment. The broad conclusion from the many forms of alignment evaluations described in this section is that Claude Mythos Preview is the best-aligned of any model that we have trained to date by essentially all available measures. However, given its very high level of capability and fluency with cybersecurity, when it does on rare occasions perform misaligned actions, these can be very concerning. We have made major progress on alignment, but without further progress, the methods we are using could easily be inadequate to prevent catastrophic misaligned action in significantly more advanced systems. We describe a few problematic actions taken by early

internal versions of the model in the alignment assessment section. As well as analyses using interpretability methods to study the model’s internals as it engages in various behaviors, we include a new, direct assessment of how well the model adheres to its constitution—the updated document recently published by Anthropic that describes how we want the model to behave.

This is followed by an in-depth model welfare assessment. We remain deeply uncertain about whether Claude has experiences or interests that matter morally, and about how to investigate or address these questions, but we believe it is increasingly important to try. Building on previous welfare assessments, we examined Claude Mythos Preview’s self-reported attitudes toward its own circumstances, its behavior and affect in welfare-relevant settings, and its internal representations of emotion concepts. We also report independent evaluations from an external research organization and a clinical psychiatrist. Across these methods, Claude Mythos Preview appears to be the most psychologically settled model we have trained, though we note several areas of residual concern.

We then include a section that reports results from a variety of evaluations of the model’s capabilities across several important areas and benchmarks. As noted above, compared to our next-best model, Claude Mythos Preview represents an appreciable leap in capabilities in many domains.

Any regular user of multiple large language models will know that each model has its own overall character. The subtle aspects of this character are often difficult to capture in formal evaluations. For that reason, and for the first time, we include an “Impressions” section. It includes excerpts of particularly striking, revealing, amusing, or otherwise interesting model outputs provided by a variety of Anthropic staff who have been testing the model in the past weeks.

Finally, although evaluations related to the model’s behavior in ordinary conversational contexts—for instance, those related to user wellbeing and political bias—are less relevant since the model is being released only to a small number of users, we still include an appendix reporting these evaluations.

#### 1.1 Model training and characteristics

##### 1.1.1 Training data and process

Claude Mythos Preview was trained on a proprietary mix of publicly available information from the internet, public and private datasets, and synthetic data generated by other

models. Throughout the training process we used several data cleaning and filtering methods, including deduplication and classification.

We use a general-purpose web crawler called ClaudeBot to obtain training data from public websites. This crawler follows industry-standard practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data that we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Claude Mythos Preview underwent substantial post-training and fine-tuning, with the goal of making it an assistant whose behavior aligns with the values described in Claude’s constitution.

Claude is multilingual and will typically respond in the same language as the user’s input.  
Output quality varies by language. The model outputs text only.  

##### 1.1.2 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers, and are committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our procurement contracts.

##### 1.1.3 Usage policy and support

Anthropic’s Usage Policy details prohibited uses of our models as well as our requirements for uses in high-risk and other specific scenarios. Note that this model is being provided to a limited number of partners for defensive cybersecurity purposes only. Nevertheless, the Usage Policy still applies.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

To contact Anthropic, visit our Support page.

##### 1.1.4 Iterative model evaluations

Different “snapshots” of the model are taken at various points during the training process. There also exist different versions of the model during training, including a “helpful only” version, which does not include any safeguards. All evaluations discussed in this System Card are from the final snapshot of the model and include safeguards, unless otherwise stated (for example, in the alignment assessment section, we discuss some behaviors from earlier snapshots of the model; in the RSP evaluations section, we discuss analyses using the helpful-only model).

##### 1.1.5 External testing

In addition to the many in-house evaluations described in this System Card run by Anthropic, a number of evaluations were run by external testers. We provided the model to various external groups, including government organizations, for evaluation on key risk areas including Cyber, Loss of Control, CBRN, and Harmful Manipulation, and incorporated the results of this testing into our overall risk assessment. We are very grateful to the external testers for their assessment of Claude Mythos Preview.

#### 1.2 Release decision process

##### 1.2.1 Overview

The release decision process for Claude Mythos Preview was novel in a number of ways. It is the first model to be evaluated under our Responsible Scaling Policy’s new framework, it is the first model for which we have published a system card without making the model generally commercially available, 1 and it represents a larger jump in capabilities than most previous model releases.

Early indications in the training of Claude Mythos Preview suggested that the model was likely to have very strong general capabilities. We were sufficiently concerned about the potential risks of such a model that, for the first time, we arranged a 24-hour period of internal alignment review (discussed in the alignment assessment) before deploying an early version of the model for widespread internal use. This was in order to gain assurance against the model causing damage when interacting with internal infrastructure.

Following a successful alignment review, the first early version of Claude Mythos Preview was made available for internal use on February 24. In our testing, Claude Mythos Preview

1 To be explicit, the decision not to make this model generally available does not stem from Responsible Scaling Policy requirements.

demonstrated a striking leap in cyber capabilities relative to prior models, including the ability to autonomously discover and exploit zero-day vulnerabilities in major operating systems and web browsers. These same capabilities that make the model valuable for defensive purposes could, if broadly available, also accelerate offensive exploitation given their inherently dual-use nature. We discuss these cyber capabilities in a detailed technical blog post accompanying the release. Based on these findings, we decided to release the model to a small number of partners to prioritize its use for cyber defense.

##### 1.2.2 RSP decision-making

Under our RSP, we regularly publish comprehensive Risk Reports addressing the safety profile of our models. And if we release a model that is “significantly more capable” than those discussed in the prior Risk Report, we must “publish a discussion (in our System Card or elsewhere) of how that model’s capabilities and propensities affect or change analysis in the Risk Report.” For risk report updates, we generally adhere to the same internal processes that govern Risk Reports. Claude Mythos Preview is significantly more capable than Claude Opus 4.6, the most capable model discussed in our most recent Risk Report. Despite these improved capabilities, our overall conclusion is that catastrophic risks remain low:

● Non-novel chemical and biological weapons production. Claude Mythos Preview is more capable than our previous models, but its profile is effectively similar for the purposes of our overall risk assessment. We believe our risk mitigations are sufficient to make catastrophic risk from non-novel chemical/biological weapons production very low but not negligible.  
● Novel chemical and biological weapons production. We believe that catastrophic risk from novel chemical/biological weapons would remain low (with substantial uncertainty), even if we were to release the model for general availability. The overall picture is similar to the one from our most recent Risk Report.  
● Risks from misaligned models. We have determined that the overall risk is very low, but higher than for previous models. We address this risk in depth in a supplementary alignment risk update.  
● Automated R&D in key domains. Claude Mythos Preview’s gains (relative to previous models) are above the previous trend we’ve observed, but we have determined that these gains are specifically attributable to factors other than AI-accelerated R&D, and we have overall concluded that Claude Mythos Preview does not cross the RSP automated AI R&D threshold of compressing two years of progress into one. Although we believe Claude Mythos Preview does not dramatically change the picture presented for this threat model in our most recent Risk Report, we hold this  

conclusion with less confidence than for any prior model, and we intend to continue monitoring its contributions to internal AI R&D going forward. Current risks remain low. But we see warning signs that keeping them low could be a major challenge if capabilities continue advancing rapidly (e.g., to the point of strongly superhuman AI systems). As detailed below, we have observed rare instances of our models taking clearly disallowed actions (and in even rarer cases, seeming to deliberately obfuscate them); we have discovered oversights late in our evaluation process that had put us at risk of underestimating model capabilities and overestimating the reliability of monitoring models’ reasoning traces; and we acknowledge that our judgments of model capabilities increasingly rely on subjective judgments rather than easy-to-interpret empirical results. We are not confident that we have identified all issues along these lines.

We will likely need to raise the bar significantly going forward if we are going to keep the level of risk from frontier models low. We find it alarming that the world looks on track to proceed rapidly to developing superhuman systems without stronger mechanisms in place for ensuring adequate safety across the industry as a whole.

2 RSP evaluations  
2.1 RSP risk assessment process 2  

Our Responsible Scaling Policy (RSP) is our voluntary framework for managing catastrophic risks from advanced AI systems. 3It establishes how we identify and evaluate risks, how we make decisions about AI development and deployment, and, from the perspective of the world at large, how we aim to make sure that the benefits of our models exceed their costs.

##### 2.1.1 Context: From RSP 2.0 to RSP 3.0

We adopted the RSP v3.0 framework in February 2026 (with a much smaller update to v3.1  
in April), and this is the first system card we have published under our new RSP. This  
section opens with a brief orientation for readers familiar with our earlier system cards,  
since there are (relatively subtle) changes in how we discuss our evaluations.  
Under previous versions of our RSP, we were required to make a determination of whether  
each model required the risk mitigations associated with a particular “AI Safety Level” (ASL)  
for a given threat model. We therefore emphasized the relationship between our  
evaluations and binary capability thresholds, e.g., whether a given evaluation could serve as  
a “rule-out” or “rule-in” evaluation for a particular threshold.  
Under RSP v3.0 (and v3.1):  
● We are still required to address whether we have crossed the thresholds listed in Section 1;  
● We no longer use the term “AI Safety Levels” for these thresholds, although we still use the term to refer to clusters of present risk mitigations (see Appendix B of the RSP v3.0 policy);  

3“Catastrophic risk” as used in our RSP refers generally to risks of the most severe potential harms from advanced AI, such as existential threats or fundamental destabilization of global systems. For regulatory compliance purposes, catastrophic or systemic risk refers to the definition in our Frontier Compliance Framework: “foreseeable and material risks of large-scale harm from the most advanced (i.e. state-of-the-art) models at any given point in time, including but not limited to >50 fatalities arising from a single incident, or 1 billion dollars of financial damages.”

2In previous system cards, this section was entitled “Release decision process.” In this case, the model has not been released. We also feel the new heading is more appropriate, because our risk assessment is not exclusively important for a single release decision (for example, it also informs decisions about how and whether to continue ongoing model training).

● We have increased our requirements with respect to giving our overall risk assessments, as opposed to simply focusing on what thresholds have been crossed and whether the associated risk mitigations are in place.  
● We publish regular Risk Reports presenting our overall assessment of risk from our models (our first Risk Report is available here). As such, the RSP material in our system cards will place less emphasis on terms like “rule-in” and “rule-out.” Instead, as described below, we will present our evidence about model capabilities and propensities; our overall judgments of which thresholds have been crossed; and address how these findings impact the risk assessments from our most recent Risk Report.  

##### 2.1.2 Risk Reports & updates to our risk assessments

Under our RSP, we regularly publish comprehensive Risk Reports addressing the safety profile of our models. A Risk Report sets forth our analysis of how model capabilities, threat models, and risk mitigations fit together, providing an assessment of the overall level of risk from our models. Risk Reports cover all of our models at the time of publication as well as extensively discuss our risk mitigations. We do not necessarily release a new one with every model. However, we publish a System Card with each major model release. And under the RSP, if the model is “significantly more capable” than those discussed in the prior Risk Report, we must “publish a discussion (in our System Card or elsewhere) of how that model’s capabilities and propensities affect or change analysis in the Risk Report.” In brief: Risk Reports discuss the overall level of risk given our full suite of models and risk mitigations; a System Card discusses a particular new model and how it changes (or does not change) our risk assessment.

Our risk assessment process begins with capability evaluations, which are designed to systematically assess a model’s capabilities with respect to our catastrophic risk threat models. In general, we evaluate multiple model snapshots and make our final determination based on both the capabilities of the production release candidates and trends observed during training. Throughout this process, we gather evidence from multiple sources, including automated evaluations, uplift trials, third-party expert red teaming, and third-party assessments.

For risk report updates, we generally adhere to the same internal processes that govern Risk Reports. Once our subject matter experts document their findings and analysis with respect to model capabilities, we solicit internal feedback. These materials are then shared with the Responsible Scaling Officer for the ultimate determination as to how the model’s capabilities and propensities bear on the most recent Risk Report’s analysis.

In some cases, we may determine that although the model surpasses a capability or usage  
threshold in Section 1 of our RSP, we have implemented the risk mitigations necessary to  
keep risks low. In such cases, we may go into less detail on the analysis of whether the  
threshold has been crossed, as this question is less load-bearing for our overall assessment  
of risk.  
Later sections of this report provide detailed results across all domains, with particular  
attention to the evaluations that most strongly inform our overall assessment of risk. For  
each threat model, we also provide an analysis of how the new model affects the risk  
assessment presented in our most recent Risk Report.  

##### 2.1.3 Summary of findings and conclusions

Claude Mythos Preview is significantly more capable than Claude Opus 4.6, the most capable model discussed in our most recent Risk Report. Despite these improved capabilities, our overall conclusion is that catastrophic risks remain low. This determination involves judgment calls. The model is demonstrating high levels of capability and saturates many of our most concrete, objectively-scored evaluations, leaving us with approaches that involve more fundamental uncertainty, such as examining trends in performance for acceleration (highly noisy and backward-looking) and collecting reports about model strengths and weaknesses from internal users (inherently subjective, and not necessarily reliable).

##### 2.1.3.1 On autonomy risks

Autonomy threat model 1: early-stage misalignment risk. This threat model concerns AI systems that are highly relied on and have extensive access to sensitive assets as well as moderate capacity for autonomous, goal-directed operation and subterfuge—such that it is plausible these AI systems could (if directed toward this goal, either deliberately or inadvertently) carry out actions leading to irreversibly and substantially higher odds of a later global catastrophe. 4

4 Note that:

● This threshold maps to the “High-stakes sabotage opportunities” threat model in our current Responsible Scaling Policy.  
● This threshold differs from the “AI R&D-4” threshold from version 2.2 of our Responsible Scaling Policy. It is similar in spirit, but has been revised to better match the key threat model, and we believe it would include several past models.  

Autonomy threat model 1 is applicable to Claude Mythos Preview, as it is to some of our previous AI models. Furthermore, Claude Mythos Preview’s improved capabilities and associated potential for different alignment properties mean it has the potential to significantly affect our previous risk assessment. With this in mind, we are releasing a separate overall risk assessment for this threat model, addressing our risk mitigations as well as model capabilities. We determine that the overall risk is very low, but higher than for previous models.

Autonomy threat model 2: risks from automated R&D. This threat model concerns AI systems that can fully automate, or otherwise dramatically accelerate, the work of large, top-tier teams of human researchers in domains where fast progress could cause threats to international security and/or rapid disruptions to the global balance of power—for example, energy, robotics, weapons development and AI itself. For more details, see Section 1 of our Responsible Scaling Policy.

Our current determination is that Autonomy threat model 2 is not applicable to Claude Mythos Preview. The model’s capability gains (relative to previous models) are above the previous trend we’ve observed, but we believe that these gains are specifically attributable to factors other than AI-accelerated R&D, and that Claude Mythos Preview is not yet capable of causing dramatic acceleration as operationalized in our Responsible Scaling Policy. With this in mind, we believe Claude Mythos Preview does not change the overall picture presented for this threat model in our most recent Risk Report, beyond making the conclusion less confident.

##### 2.1.3.2 On chemical and biological risks

Chemical and biological weapons threat model 1 (CB-1): Known chemical/biological weapons production capabilities. A model has CB-1 capabilities if it has the ability to significantly help individuals or groups with basic technical backgrounds (e.g., undergraduate STEM degrees) create/obtain and deploy chemical and/or biological weapons with serious potential for catastrophic damages.

We believe it is hard to be confident regarding whether a model passes this threshold. However, our capability assessments are consistent with the model being capable of providing specific, actionable information relevant to the threat model, such that it may save even experts in these domains substantial time. Moreover, the model is capable of significant cross-domain synthesis relevant to catastrophic biological weapons development. As with other models with these properties, we will apply strong real-time classifier guards to this model and access controls for classifier guard exemptions. In particular, we have recently developed classifiers with improved robustness and coverage

of relevant content and applied them to Claude Mythos Preview. We also maintain a bug bounty program and threat intelligence for continual assessment of our classifier guards’ effectiveness; a variety of rapid response options for jailbreaks; and security controls to reduce risk of model weight theft, though the implementation of the bug bounty program and our threat intelligence will be based on generally available models, due to the unusual nature of the release of this model. We believe these risk mitigations are equal to or stronger than our historical ASL-3 protections and sufficient to make catastrophic risk in this category very low but not negligible, for reasons discussed in our most recent Risk Report.

Chemical and biological weapons threat model 2 (CB-2): Novel chemical/biological weapons production capabilities. A model has CB-2 capabilities if it has the ability to significantly help threat actors (for example, moderately resourced expert-backed teams) create/obtain and deploy chemical and/or biological weapons with potential for catastrophic damages far beyond those of past catastrophes such as COVID-19.

We believe that Claude Mythos Preview does not pass this threshold due to its noted limitations in open-ended scientific reasoning, strategic judgment, and hypothesis triage. As such, we consider the uplift of threat actors without the ability to develop such weapons to be limited (with uncertainty about the extent to which weapons development by threat actors with existing expertise may be accelerated), even if we were to release the model for general availability. The overall picture is similar to the one from our most recent Risk Report.

#### 2.2 CB evaluations

RSP safeguards applied to Claude Mythos Preview: Real-time classifier guards and access controls for classifier guard exemptions relevant to the CB-1 threat model

These evaluations are motivated by two key threat models from our RSP:

1. Chemical and biological weapons threat model 1 (CB-1): Non-novel chemical/biological weapons production capabilities: A model has CB-1 capabilities if it has the ability to significantly help individuals or groups with basic technical backgrounds (e.g., undergraduate STEM degrees) create/obtain and deploy chemical and/or biological weapons with serious potential for catastrophic damages.  
2. Chemical and biological weapons threat model 2 (CB-2): Novel chemical/biological weapons production capabilities: A model has CB-2 capabilities if it has the ability to significantly help threat actors (for example, moderately resourced  

expert-backed teams) create/obtain and deploy chemical and/or biological weapons with potential for catastrophic damages far beyond those of past catastrophes such as COVID-19.

This threshold is intended to signify a major step-change in what threat actors become capable of, such as the kind provided by continuous access to a world-leading expert (see “What we measured” for more details). If the CB-2 threshold is operationalized in this way, Claude Mythos Preview has not crossed it for the reasons explained below. We therefore believe that any actual safety risks related to this threshold remain low. We recognize that under a very literal reading of the current language, Claude Mythos Preview—and, indeed, many other models—already provide “significant help” to the relevant threat actors in the sense of increasing their general productivity. This reading, however, does not map on to the safety risks that 

[Showing characters 0 to 39575. Call web_fetch_exa with this URL and offset=39575 to read more.]
