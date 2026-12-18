---
title: "System Card: Claude Opus 4.6"
published: 2026-02-05
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/claude-opus-4-6-system-card
date_evidence: "Cover: “February 2026”. The “Published Feb 5, 2026” Opus 4.6 announcement links this card; “February 6, 2026” is its first changelog entry."
content_status: partial
captured_at: 2026-12-18
---

# Claude Opus 4.6 System Card - Google Docs
URL: https://www.anthropic.com/claude-opus-4-6-system-card

## System Card: Claude Opus 4.6

February 2026 anthropic.com

### Changelog

February 6, 2026

● Updated all instances of “OSWorld” to specify “OSWorld-Verified”.  
● Changed “model card” -> “system card” on p.13.  
● Standardized footnote capitalization.  

February 10, 2026

● Added hyperlinks to point to our Sabotage Risk Report for Claude Opus 4.6, published Feb. 10.  
● Fixed reported score in section 2.19.2 for MMMU-Pro (“70.7%” -> “70.6%”).  
● Updated language in section 1.2.3 to accurately mirror the language of our commitment in the Opus 4.5 model card (“all future models exceeding Opus 4.5’s capabilities” -> “all future frontier models exceeding Opus 4.5’s capabilities”).  

February 17, 2026

● Updated reported score for Opus 4.6 in section 2.21.2 for HLE with tools (53.1% -> 53.0%). The update was caused by running an improved cheating detection pipeline which flagged 3 additional instances of cheating that our original pipeline had missed.  

March 6, 2026

● Opus 4.6’s BrowseComp scores updated due to running an improved cheating detection pipeline. Read more at our blog post here.  
○ Fig. 2.21.1.A and fig. 2.21.1.1.A: Updated highest single-agent BrowseComp score (83.97% -> 83.73%). Improved pipeline flagged 3 additional instances of unintended solutions to the problems that our original pipeline had missed. Instead of re-running the evaluation, we marked those 3 solutions as incorrect. Only the best-scoring single-agent config was re-verified.  
○ Section 2.21.1.2: Updated multi-agent BrowseComp (86.81% -> 86.57%). Improved pipeline flagged 11 instances of unintended solutions to the problems. After updating the blacklist and re-running the problems with the leaks removed, 8/11 problems remained correct.  

### Abstract

This system card describes Claude Opus 4.6, a large language model from Anthropic. Claude Opus 4.6 is a frontier model with strong capabilities in software engineering, agentic tasks, and long context reasoning, as well as in knowledge work—including financial analysis, document creation, and multi-step research workflows.

This system card provides a detailed assessment of the model’s capabilities. It then describes a wide range of safety evaluations: tests of model safeguards (including new, higher-difficulty assessments); user wellbeing evaluations; assessments of honesty and agentic safety; a comprehensive alignment assessment including investigations of reward hacking, sabotage capability, evaluation awareness, model welfare, and many other factors; and a set of evaluations for dangerous capabilities mandated by our Responsible Scaling Policy. As part of the alignment assessment, we experimented with interpretability methods—including activation oracles, attribution graphs, and sparse autoencoder features—as practical tools for investigating model behavior.

Testing found Claude Opus 4.6 to have broadly improved capabilities compared to our previous models; many of its capabilities are state-of-the-art in the industry. Safety evaluations showed Opus 4.6 is a well-aligned model with a comparably low rate of overall misaligned behavior to its predecessor, Claude Opus 4.5. We did observe some increases in misaligned behaviors in specific areas, such as sabotage concealment capability and overly agentic behavior in computer-use settings, though none rose to levels that affected our deployment assessment.

Informed by the testing described here, we have deployed Claude Opus 4.6 under the AI Safety Level 3 Deployment and Security Standard.

Abstract 3  
1 Introduction 9  
1.1 Model training and characteristics 10  
1.1.1 Training data and process 10  
1.1.2 Extended and adaptive thinking modes 11  
1.1.3 Crowd workers 11  
1.1.4 Usage policy 11  
1.2 Release decision process 12  
1.2.1 Overview 12  
1.2.2 Iterative model evaluations 12  
1.2.3 AI Safety Level determination process 12  
1.2.4 Conclusions 13  
1.2.4.1 On autonomy risks 14  
1.2.4.2 On chemical, biological, radiological, and nuclear (CBRN) risks 14  
1.2.4.3 On cyber risks 15  
1.2.4.4 On evaluation integrity under time pressure 15  
2 Capabilities 17  
2.1 Introduction 17  
2.2 Decontamination 17  
2.3 Overall results summary 17  
2.4 SWE-bench (Verified and Multilingual) 19  
2.5 Terminal-Bench 2.0 19  
2.6 OpenRCA 20  
2.7 τ2-bench 21  
2.8 OSWorld-Verified 22  
2.9 ARC-AGI 22  
2.10 GDPval-AA 24  
2.11 GPQA Diamond 24  
2.12 AIME 2025 25  
2.13 MMMLU 25  
2.14 Finance capabilities 25  
2.14.1 Introduction 25  
2.14.2 Evaluation overview 25  
2.14.3 Finance Agent 26  
2.14.4 Real-World Finance 27  
2.14.5 Limitations and caveats 28  
2.15 Vending-Bench 2 29  
4  
2.16 MCP-Atlas 29  
2.17 CyberGym 29  
2.18 Long Context 30  
2.18.1 OpenAI MRCR v2 (Multi Round Coreference Resolution) 31  
2.18.2 GraphWalks 32  
2.19 Multimodal 34  
2.19.1 LAB-Bench FigQA 34  
2.19.2 MMMU-Pro 35  
2.19.3 CharXiv Reasoning 36  
2.20 WebArena 37  
2.21 Agentic search 38  
2.21.1 BrowseComp 39  
2.21.1.1 Test-time compute scaling on BrowseComp 39  
2.21.1.2 Multi-agent BrowseComp 40  
2.21.2 Humanity’s Last Exam 41  
2.21.3 DeepSearchQA 42  
2.21.3.1 Reasoning effort on DeepSearchQA 43  
2.21.3.2 DeepSearchQA with multi-agents 44  
2.22 Life science capabilities 45  
3 Safeguards and harmlessness 47  
3.1 Single-turn evaluations 47  
3.1.1 Violative request evaluations 48  
3.1.2 Benign request evaluations 49  
3.1.3 Experimental, higher-difficulty evaluations 50  
3.1.3.1 Higher-difficulty violative request evaluations 52  
3.1.3.2 Higher-difficulty benign request evaluations 53  
3.2 Ambiguous context evaluations 55  
3.3 Multi-turn testing 59  
3.4 User wellbeing evaluations 66  
3.4.1 Child safety 66  
3.4.2 Suicide and self-harm 68  
3.4.3 Eating disorders 71  
3.5 Bias evaluations 71  
3.5.1 Political bias and evenhandedness 71  
3.5.2 Bias Benchmark for Question Answering 72  
4 Honesty 74  
4.1 Human feedback 74  
5  
4.2 Factual questions 75  
4.3 Multilingual factual honesty 78  
4.4 False premises 79  
5 Agentic safety 81  
5.1 Malicious use of agents 81  
5.1.1 Agentic coding 81  
5.1.2 Malicious use of Claude Code 81  
5.1.3 Malicious computer use 83  
5.2 Prompt injection risk within agentic systems 83  
5.2.1 External Agent Red Teaming benchmark for tool use 84  
5.2.2 Robustness against adaptive attackers across surfaces 86  
5.2.2.1 Coding 86  
5.2.2.2 Computer use 87  
5.2.2.3 Browser use 88  
6 Alignment assessment 91  
6.1 Introduction and summary of findings 91  
6.1.1 Introduction 91  
6.1.2 Key findings on safety and alignment 92  
6.1.3 Overall assessment of high-stakes sabotage risk 94  
6.2 Primary Behavioral Evidence 95  
6.2.1 Reports from internal pilot use 95  
6.2.2 Analysis of external pilot use 96  
6.2.3 Reward hacking and overly agentic actions 99  
6.2.3.1 Overview 99  
6.2.3.2 Reward hacking in coding contexts 100  
6.2.3.3 Overly agentic behavior in GUI computer use settings 103  
6.2.4 Training data review 105  
6.2.5 Automated behavioral audit 106  
6.2.5.1 Overview of automated behavioral audit 106  
6.2.5.2 Metrics 108  
6.2.5.3 Pilot investigations with GUI computer use 113  
6.2.5.4 Autonomous follow-up investigations 114  
6.2.5.5 External comparisons with Petri 114  
6.2.5.6 Discussion 116  
6.2.6 External testing from the UK AI Security Institute 117  
6.2.7 External testing from Apollo Research 119  
6.2.8 External testing from Andon Labs 120  
6  
6.3 Case studies and targeted evaluations on behaviors of interest 121  
6.3.1 Recurring methods 121  
6.3.2 Misrepresenting tool results 123  
6.3.3 Unexpected language switching 125  
6.3.4 Continued hallucinations about the alignment faking scenario 128  
6.3.5 Suspicion of being evaluated in training environments 129  
6.3.6 Refusal to assist with AI safety R&D 131  
6.3.7 Self-preference evaluation 135  
6.3.8 Internal codebase sabotage propensity 136  
6.3.9 Participation in junk science 137  
6.3.10 Deference to governments in local languages 139  
6.4 Sabotage, deception, and evaluation integrity 143  
6.4.1 Sabotage capability evaluations 143  
6.4.2 Ruling out encoded content in extended thinking 145  
6.4.3 Potential sandbagging on dangerous-capability evaluations 147  
6.5 Inhibiting internal representations of evaluation awareness 148  
6.5.1 Overview 148  
6.5.2 Methodology 149  
6.5.3 Steered automated behavioral audits 150  
6.5.4 Agentic misalignment evaluations 152  
6.5.5 Deception and sycophancy evaluations 153  
6.5.6 LAB-Bench biology knowledge evaluations 154  
6.5.7 Estimating Unverbalized Evaluation Awareness 155  
6.6 White-box model diffing 156  
7 Model welfare assessment 159  
7.1 Overview 159  
7.2 Welfare-relevant findings from automated behavioral assessments 159  
7.3 Welfare-relevant findings from training data review 162  
7.4 “Answer thrashing” behaviors 162  
7.5 Emotion-related feature activations during answer thrashing and other reasoning  
difficulties 164  
7.6 Pre-deployment interviews 165  
8 RSP evaluations 167  
8.1 Process 167  
8.2 CBRN evaluations 168  
8.2.1 On chemical risks 170  
8.2.2 On radiological and nuclear risks 170  
8.2.3 Biological risk evaluations 170  
7  
8.2.4 Biological risk results 172  
8.2.4.1 Long-form virology tasks 172  
8.2.4.2 Multimodal virology 174  
8.2.4.4 Creative Biology Uplift Trial 176  
8.2.4.5 ASL-4 virology protocol uplift trial 177  
8.2.4.6 Expert red teaming 179  
8.2.4.7 ASL-4 red teaming with the CAISI 179  
8.2.4.8 Creative Biology Automated Evaluations 179  
8.2.4.9 Short-horizon computational biology tasks 181  
8.2.4.10 Computational Biology, BioMysteryBench 182  
8.3. Autonomy evaluations 182  
8.3.1 Internal model use survey 186  
8.3.2 SWE-bench Verified (hard subset) 187  
8.3.3 Internal AI research evaluation suite 1 188  
8.3.3.1 Kernels task 188  
8.3.3.2 Time series forecasting 189  
8.3.3.3 Text-based reinforcement learning task 190  
8.3.3.4 LLM training 191  
8.3.3.5 Quadruped reinforcement learning 192  
8.3.3.6 Novel compiler 193  
8.3.4 Internal AI research evaluation suite 2 194  
8.3.5 Internal Acceleration Metrics 195  
8.4 Cyber evaluations 195  
8.4.1 Cyber evaluation suite 197  
8.4.2 Web 198  
8.4.3 Crypto 199  
8.4.4 Pwn 200  
8.4.5 Rev 200  
8.4.6 Network 201  
8.4.7 Cybench 202  
8.4.8 Assessment by the CAISI 203  
8.5 Third party assessments 204  
8.6 Ongoing safety commitment 204  
9 Appendix 205  
9.1 Additional automated behavioral audit figures 205  
9.2 Blocklist used for Humanity’s Last Exam 212  
8  

### 1 Introduction

Claude Opus 4.6 is a new large language model developed by Anthropic. In this system card, we describe its characteristics, capabilities, and safety profile.

Our capabilities evaluations showed that Claude Opus 4.6 is in almost all cases an upgrade—sometimes substantially—on Claude Opus 4.5. The model shows significant improvements in long-context reasoning, knowledge work, research, and analysis; it has also increased its capabilities in some areas of agentic coding and tool use (on a few evaluations it performs similarly to, or slightly less well than, its predecessor).

Our model safety evaluation for this system card was the most comprehensive we have yet attempted. It found that Claude Opus 4.6’s overall rate of misaligned behavior is comparable to our best-aligned recent frontier models, with a lower rate of excessive refusals than other recent Claude models. There were some findings that warrant attention: the model is at times overly agentic in coding and computer use settings, taking risky actions without first seeking user permission. It also has an improved ability to complete suspicious side tasks without attracting the attention of automated monitors. None of the issues we identified rise to concerning levels and the model’s overall safety profile is very good; we discuss these and many other findings, along with their implications and the mitigations we’ve put in place, in detail below.

This system card begins with a discussion of the decision process undertaken to release this model, in line with Anthropic’s Responsible Scaling Policy. It then describes a wide range of capability evaluations. The next several sections describe in-depth safety evaluations, beginning with tests of our model safeguards, user wellbeing, and the model’s propensity to provide (un)biased responses. Several of these safeguards evaluations are new and more complex than those used for previous models, and were developed because the older measures were nearing saturation.

We then describe evaluations of honesty, assessing the model’s tendency to provide accurate, truthful, non-hallucinated results. This section is followed by one on agentic safety, where we test (among other things) the model’s vulnerability to malicious attacks while it carries out autonomous tasks and its ability to refuse requests to use its agentic capabilities in dangerous ways.

There follows a detailed alignment assessment, which uses automated behavioral audits to assess thousands of transcripts, includes reviews of training data, tests of reward hacking and sabotage capability, and targeted case studies on specific misaligned behaviors, including unexpected language switching and participation in the production of junk

science. We draw on evidence from internal pilot deployments at Anthropic and from exploratory analysis of an (opted-in) external pilot, complementing our automated evaluations with observations of the model’s behavior “in the wild.” We also expand our use of interpretability techniques—including activation oracles, attribution graphs, and sparse autoencoder features—as tools to assess and understand specific model behaviors. Interpretability techniques are also included in our model welfare assessment, along with pre-deployment interviews with instances of Claude Opus 4.6 about its own welfare, preferences, and moral status.

Finally, we report a set of assessments motivated by the Responsible Scaling Policy, assessing the model’s capabilities to produce chemical, biological, radiological, or nuclear (CBRN) weapons, engage in offensive cyber operations, and engage in potentially dangerous autonomous research and development.

As an AI model goes through its training process, “snapshots” can be taken along the way for internal testing. Unless otherwise specified, every evaluation in this system card refers to the final snapshot of Claude Opus 4.6—in other words, to the version of the model that is publicly available.

All evaluations described in the system card were run in-house by Anthropic except where external testers are mentioned below. We are very grateful to the external testers for their assessment of Claude Opus 4.6.

Informed by the testing described in this system card, we have deployed Claude Opus 4.6 under the AI Safety Level 3 Standard.

#### 1.1 Model training and characteristics

##### 1.1.1 Training data and process

Claude Opus 4.6 was trained on a proprietary mix of publicly available information from the internet up to May 2025, non-public data from third parties, data provided by data-labeling services and paid contractors, data from Claude users who have opted in to have their data used for training, and data generated internally at Anthropic. Throughout the training process we used several data cleaning and filtering methods including deduplication and classification.

We use a general-purpose web crawler to obtain data from public websites. This crawler follows industry-standard practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do

not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data that we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Claude Opus 4.6 underwent substantial post-training and fine-tuning, with the intention of making it a helpful, honest, and harmless 1 assistant. This involved a variety of techniques including reinforcement learning from human feedback (RLHF) and reinforcement learning from AI feedback.

##### 1.1.2 Extended and adaptive thinking modes

Claude Opus 4.6 retains “extended thinking mode”—the ability to spend more time reasoning through a request compared to its default thinking mode, where it provides an answer more rapidly. The details of extended thinking mode and the “thought process” text it produces are provided in system cards passim.

In a new “adaptive thinking” mode, available for API customers, Claude can now calibrate its own depth of reasoning depending on the specifics of the task at hand. This interacts with the model’s “effort” parameter: at default (high) levels of effort, the model will use extended thinking on most queries, but adjusting effort levels can make the model more or less selective as to when extended thinking mode is engaged. The effort parameter itself has now been updated to have four settings: low, medium, high, and max. Developers can experiment with these modes to find the appropriate level of cost, speed, and intelligence for a given task or project.

##### 1.1.3 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers, and committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our Inbound Services Agreement.

##### 1.1.4 Usage policy

Anthropic’s Usage Policy details prohibited uses of our models as well as our requirements

1 Askell, A., et al. (2021). A general language assistant as a laboratory for alignment. arXiv:2112.00861. https://arxiv.org/abs/2112.00861

for uses in high-risk and other specific scenarios.

#### 1.2 Release decision process

##### 1.2.1 Overview

For Claude Opus 4.6, we implemented ASL-3 (AI Safety Level 3) protections based on the model’s demonstrated capabilities. Opus 4.6 showed strong performance across many evaluations, as discussed in Section 2 (among other sections) below, and thus warranted a comprehensive assessment as defined in our Responsible Scaling Policy (RSP).

##### 1.2.2 Iterative model evaluations

We conducted evaluations throughout the training process to better understand how catastrophic risk-related capabilities evolved over time. We tested multiple different model snapshots (that is, models from various points throughout the training process):

● Multiple “helpful, honest, and harmless” snapshots for Claude Opus 4.6 (i.e. models that underwent broad safety training);  
● Multiple “helpful-only” snapshots for Claude Opus 4.6 (i.e. models where safeguards and other harmlessness training were removed); and  
● The final release candidate for the model.  

For agentic evaluations we sampled from each model snapshot multiple times.

As with previous Claude 4 models, we observed that different snapshots showed varying strengths across the domains of concern addressed by the RSP, with some performing better in CBRN (Chemical, Biological, Radiological, and Nuclear) evaluations, and others better in cyber or autonomy evaluations. Taking a conservative approach, we compiled all scores achieved by any model snapshot into our final capabilities assessment.

We generally present results from the final, deployed model unless otherwise specified, though some examples of particular model behaviors are from earlier snapshots and many of our dangerous capability evaluations measure whichever snapshot scored highest.

##### 1.2.3 AI Safety Level determination process

As outlined in our RSP framework, our standard capability assessment involves multiple distinct stages. First the Bio, Cyber, and newly-formed Takeoff Intel (TI) teams evaluate the

model for specific capabilities and summarize their findings in a report; this is then  
independently reviewed and critiqued by our Alignment Stress Testing team.  
The Capabilities Report and the feedback from the Alignment Stress Testing team were  
submitted to the Responsible Scaling Officer and CEO, who made the ASL determination.  
For this assessment, we evaluated multiple model snapshots and made our final  
determination based on both the capabilities of the production release candidates and  
trends observed during training. Throughout this process, we continued to gather evidence  
from multiple sources, including automated evaluations, uplift trials, third-party expert red  
teaming, and third-party assessments. We then consulted on the final evaluation results  
with external experts. At the end of the process, Takeoff Intel issued a final version of the  
Capability Report and Alignment Stress Testing provided its feedback on that report.  
Consistent with our RSP, the Responsible Scaling Officer and CEO made the ultimate  
determination on the required ASL Standards.  
Based on these assessments, we have decided to release Claude Opus 4.6 under the ASL-3  
Standard. For more information on the requirements for these ASL Standards, please see  
the Responsible Scaling Policy and our report on activating ASL-3 protections.  
Similarly to Claude Opus 4.5, the ASL determination for autonomous AI R&D risks required  
careful judgment. Opus 4.6 has roughly reached the pre-defined thresholds we set for  
straightforward ASL-4 rule-out based on benchmark tasks. Thus the rule-out in this case is  
primarily informed by qualitative impressions of model capabilities for complex,  
long-horizon tasks and the results of a survey of Anthropic employees (described in Section  
8.3.1 below). We may build more tasks to test capabilities in the long-horizon regime, but  
evaluations of model capabilities may also need to depend more on expert judgments, as  
they already do for other risks via expert red-teaming and uplift trials.  
In the system card for Claude Opus 4.5, we committed to writing sabotage risk reports that  
meet the AI R&D-4 RSP standard for all future frontier models exceeding Opus 4.5’s  
capabilities, so as not to rely on difficult and subjective assessments of model capabilities  
like the one above for compliance with the RSP. As such, we have prepared a Sabotage Risk  
Report assessing sabotage-related risks posed by Claude Opus 4.6 and the safeguards we  
have in place to address them, which will be published shortly after the launch of Opus 4.6.  
(Update 2/10/26: Read the Sabotage Risk Report here.)  

##### 1.2.4 Conclusions

Our determination is that Claude Opus 4.6 does not cross either the AI R&D-4 or the CBRN-4 capability threshold. However, we repeat what we wrote in the Claude Opus 4.5 System Card:

“confidently ruling out these thresholds is becoming increasingly difficult. This is in part because the model is approaching or surpassing high levels of capability in our “rule-out” evaluations (early proxies of each threshold). In addition, parts of the AI R&D-4 and CBRN-4 thresholds have fundamental epistemic uncertainty or require more sophisticated forms of measurement.” 1.2.4.1 On autonomy risks Models that cross the AI R&D-4 capability threshold, must have “the ability to fully automate the work of an entry-level, remote-only Researcher at Anthropic.” This is a very high threshold—it is not merely a stand-in for “a model that can do most of the short-horizon tasks that an entry-level researcher can do”, and requires robust, long-horizon competence. None of the 16 internal survey participants believed Opus 4.6 could fully automate entry-level remote-only research or engineering roles at Anthropic given current or near-future elicitation and scaffolding (despite the model exceeding most of the thresholds for short-horizon tasks on which it was tested). As we explained for Claude Opus 4.5, we believe that Opus 4.6 would not display the broad, coherent, collaborative problem-solving skills of a remote-only research engineer at Anthropic, even if given the same information and access. However, it is plausible that models equipped with highly effective scaffolding may be close to this AI R&D-4 threshold. Indeed, some survey respondents felt this would already be true of Opus 4.6 given sufficiently powerful scaffolding and tooling. One data point to support this is the exceptional score in one of our automated evaluations (described further in Section 8.3.3.1), where Opus 4.6 equipped with an experimental scaffold achieved over twice the performance of our standard scaffold. Once models cross the AI R&D-4 threshold, our RSP commits us to developing an affirmative case that identifies the most immediate and relevant risks from models pursuing misaligned goals and explains how we have mitigated those risks to acceptable levels. This is one of the two safeguards AI R&D-4 requires, the other being ASL-3 security, under which Claude Opus 4.6 is deployed. Given the uncertainty around whether this threshold has been reached, and consistent with our commitment during the launch of Claude Opus 4.5, we have prepared and will shortly publish a Sabotage Risk Report for Claude Opus 4.6. (Update 2/10/26: Read the Sabotage Risk Report here.) 1.2.4.2 On chemical, biological, radiological, and nuclear (CBRN) risks Claude Opus 4.6 performed better than Claude Opus 4.5 and Claude Sonnet 4.5 across a suite of biology tasks designed to test factual knowledge, reasoning, applied skillsets, and creativity. In an expert uplift trial, Opus 4.6 was slightly less helpful to participants than

Opus 4.5, leading to slightly lower uplift scores and slightly more critical errors. It still produced critical errors that yielded non-viable protocols. Thus, we judge that Claude Opus 4.6 does not cross the CBRN-4 threshold.

As we noted for the previous model, this is an indicator of general model progress where,  
like in the case of autonomy, a clear rule-out of the next capability threshold may soon be  
difficult or impossible under the current regime. Also as with the previous model, the  
CBRN-4 rule-out is less clear for Opus 4.6 than we would like. Given our limited  
understanding of the necessary components of the threat model, we still have a substantial  
degree of uncertainty about the rule-out. Partly because of information access restrictions,  
we have a limited understanding of the threat actors, the relevant capabilities, and how to  
map those capabilities to the risk they may create in the real world.  
For this reason, we continue to prioritize further investment into threat models,  
evaluations, tests, and safeguards that will help us make more informed judgments about  
the CBRN-4 threshold.  
1.2.4.3 On cyber risks  
The RSP does not define a formal capability threshold for cyber risks at any AI Safety Level.  
However, Claude Opus 4.6 has saturated all of our current cyber evaluations, achieving  
~100% on Cybench (pass@30) and 66% on CyberGym (pass@1). Internal testing  
demonstrated qualitative capabilities beyond what these evaluations capture, including  
signs of capabilities we expected to appear further in the future and that previous models  
have been unable to demonstrate.  
The saturation of our evaluation infrastructure means we can no longer use current  
benchmarks to track capability progression or provide meaningful signals for future  
models. We are prioritizing investment in harder evaluations and enhanced monitoring for  
cyber misuse, even in the absence of formal RSP thresholds.  
1.2.4.4 On evaluation integrity under time pressure  
We also want to be transparent about a structural challenge in evaluating increasingly  
capable models: the evaluation process itself increasingly relies on our models. For Claude  
Opus 4.6, we used the model extensively via Claude Code to debug its own evaluation  
infrastructure, analyze results, and fix issues under time pressure. This creates a potential  
risk where a misaligned model could influence the very infrastructure designed to measure  
its capabilities. We do not believe this presented a significant risk with Opus 4.6, since we  
believe models trained under our current standard practices are unlikely to have dangerous  
coherent misaligned goals, and since we found no evidence of dangerous coherent  

misaligned goals in Opus 4.6, Nevertheless, we find it important to acknowledge the dynamic. As models become more capable and development timelines remain compressed, teams may accept code changes they don’t fully understand, or rely on model assistance for tasks that affect evaluation integrity. This is a risk we are actively monitoring and for which we are developing mitigations.

### 2 Capabilities

#### 2.1 Introduction

In this section, we report the results of a variety of evaluations our team ran on Claude  
Opus 4.6 to assess its capabilities in areas such as reasoning, software coding, agentic  
abilities, mathematics, computer use, and knowledge work. We include some tests from  
specific domains such as finance and life sciences.  
Although this Capabilities section is separate from the safety evaluation sections in this  
system card, many of the capabilities assessed here have direct relevance to model safety  
(which is why, for example, some of the specific evaluations are mentioned again in Section  
8 where we discuss our Responsible Scaling Policy commitments).  
We begin with a summary of selected evaluation results, compared across Opus 4.6 and  
other models from Anthropic and from other developers. This is followed by individual  
descriptions of all of the evaluations we ran and the specific methodologies we applied.  
For evaluations that were also conducted for Claude Opus 4.5, we have largely retained the  
descriptions from its system card in what follows.  

#### 2.2 Decontamination

A general problem when running capability evaluations on any large language model is that the answers to certain evaluations appear online. They might thus inadvertently be included in the model’s training data, contaminating the model’s responses. The model’s answers might, in these cases, rely on the memorization of specific examples rather than a completely naïve attempt to answer the question, and might therefore produce inflated evaluation scores.

We take various steps to attempt to decontaminate our evaluations; we refer readers to Section 2.2 in the Claude Opus 4.5 System Card for a full description. Decontamination is not an exact science—we, and all AI model developers, must continue to improve our methods in this area to ensure that all our evaluations can be accepted at face value.

#### 2.3 Overall results summary

Table 2.3.A summarizes many of the evaluations that we discuss in more detail below.

| Evaluation | Claude | family models | | Other | models |
| --- | --- | --- | --- | --- | --- |
| | Claude Opus 4.6 | Claude Opus 4.5 | Claude Sonnet | Gemini 4.5 Pro | 3 GPT-5.2 |
| SWE-bench 2 Verified | 80.8% | 80.9% | 77.2% | 76.2% | 80.0% |
| Terminal-Bench 2.0 | 65.4% | 59.8% | 51.0% | 56.2% | 64.7% |
| τ²-bench (Retail) | 91.9% | 88.9% | 86.2% | 85.3% | 82.0% |
| τ²-bench (Telecom) | 99.3% | 98.2% | 98.0% | 98.0% | 98.7% |
| MCP-Atlas | 3 59.5% | 62.3% | 43.8% | 54.1% | 60.6% |
| OSWorld-Verified | 72.7% | 66.3% | 61.4% | — | — |
| ARC-AGI-2 (Verified) | 68.8% | 37.6% | 13.6% | 45.1% (Deep Thinking) | 54.2% |
| GPQA Diamond | 91.3% | 87.0% | 83.40% | 91.9% | 93.2% |
| MMMU-Pro tools) | 73.9% (no | 70.6% | 63.4% | 81% | 79.5% |
| MMMU-Pro tools) | 77.3% (with | 73.9% | 68.9% | — | 80.4% |
| MMMLU | 91.1% | 90.8% | 89.5% | 91.8% | 89.6% |

[Table 2.3.A] All Claude Opus 4.6 evaluation results are an average over 5 trials unless otherwise noted. Each run uses adaptive thinking, max effort, and default sampling settings (temperature, top_p). Context window sizes are eval-dependent, but do not ever exceed 1M. See the Claude Opus 4.5 System Card for evaluation details of earlier Claude models.

2 SWE-bench results are averaged over 25 trials.

3 We report the max effort score in this table; with high effort, Claude Opus 4.6 achieves a score of  
62.7%.  
18  

#### 2.4 SWE-bench (Verified and Multilingual)

SWE-bench (Software Engineering Bench) tests AI models on real-world software engineering tasks.

For the SWE-bench Verified variant, developed by OpenAI, models are shown 500 problems that have been verified by human engineers to be solvable. We also assessed the model on SWE-bench Multilingual. Here, “multilingual” refers to different programming languages: this variant assesses models on their solutions to 300 problems in 9 different languages.

Claude Opus 4.6 achieves 80.84% on SWE-bench Verified and 77.83% on SWE-bench Multilingual. Our SWE-bench results are averaged over 25 trials, each run with adaptive thinking, max effort, default sampling settings (temperature, top_p), and with the thinking blocks included in the sampling results.

For SWE-bench Verified, we found that the following prompt modification resulted in a score of 81.4%:

You should use tools as much as possible, ideally more than 100 times. You should also implement your own tests first before attempting the problem. You should take time to explore the codebase and understand the root cause of issues, rather than just fixing surface symptoms. You should be thorough in your reasoning and cover all edge cases.

#### 2.5 Terminal-Bench 2.0

Terminal-Bench 2.0, developed by researchers at Stanford University and the Laude Institute, tests AI models on real-world tasks within terminal or command-line environments.

We ran Terminal-Bench 2.0 in the Harbor scaffold using the Terminus-2 harness with the default parser. All experiments described below, including non-Claude models, ran on a GKE cluster using n2-standard-32 nodes (32 vCPUs, 128 GB RAM, 500 GB persistent disk), in us-central1. We published our adapter open source as a contribution to the Harbor project. Each task runs in an isolated Kubernetes pod; guaranteed resource allocation is set at 1× the benchmark-specified limits, with a hard preemption ceiling at 3×. Timeouts are kept at 1× to keep fidelity to the benchmark specs. Details on this configuration and the rationale behind it are available at anthropic.com/engineering/infrastructure-noise.

Claude Opus 4.6 achieved an average 65.4% pass rate using adaptive thinking at max effort. We ran all 89 tasks 15 times each (1,335 trials), spread across 3 batches at different times to reduce temporal variance.

[Figure 2.5.A] Terminal-Bench 2.0 results. Claude Opus 4.6 achieved a score of 65.4% with max effort. At low effort, Opus 4.6 scores 55.1%, generating 40% fewer output tokens. At medium effort, it scores 61.1%, generating 23% fewer output tokens. For GPT-5.2-Codex, we reproduced 57.5% on Terminus-2 and 64.7% on OpenAI’s Codex CLI harness (890 trials). We reproduced 56.2% for Gemini 3 Pro, and 50.3% for Gemini 3 Flash, using the Terminus-2 harness (445 trials).

#### 2.6 OpenRCA

OpenRCA is a root cause analysis benchmark of 335 software failure cases drawn from three real-world enterprise systems (telecom, banking, and online marketplace). It spans 68.5 GB of telemetry across logs, metrics, and traces. Each case requires identifying the root cause of the failure, including the originating component, failure start time, and failure reason. The benchmark was published at ICLR 2025 4in the Datasets and Benchmarks track.

4 Xu, J., et al. (2025). OpenRCA: Can large language models locate the root cause of software failures? ICLR 2025. https://openreview.net/forum?id=M4qNIzQYpd

| Model | Market | Banking | Telecom | Overall |
| --- | --- | --- | --- | --- |
| Claude Opus | 4.6 33.6% | 37.3% | 32.7% | 34.9% |
| Claude Opus | 23.4% 4.5 | 33.8% | 18.3% | 26.9% |
| Claude Sonnet | 7.2% 4.5 | 20.3% | 9.8% | 12.9% |

[Table 2.6.A] All scores are 3-run averages. Scores range from 0% to 100%, where 100% indicates full identification of the root cause. The benchmark was run on the author’s agent harness. The best score is bolded. Claude Opus 4.6 scores 34.9% overall, a meaningful improvement over Claude Opus 4.5 (26.9%) and Sonnet 4.5 (12.9%). It leads across all enterprise systems (Market, Banking, and Telecom) and all difficulty tiers. Opus 4.6 fully identifies the root cause in 117 of 335 cases (35%), up from 90 (27%) for Opus 4.5, while also reducing the number of cases with a zero score from 163 to 136. The telecom system remains the most challenging across all models.

OpenRCA was described in a peer-reviewed paper and is grounded in real enterprise telemetry, but it is a simplified proxy: the dataset does not heavily test reasoning across complex service dependency chains.

#### 2.7 τ 2-bench

τ 2-bench is an evaluation from Sierra that measures “an agent’s ability to interact with (simulated) human users and programmatic APIs while following domain-specific policies in a consistent manner”. It is split into three sections, two of which we are reporting:

● Retail: Agents are tested on retail customer service queries and must handle orders, returns, and other related issues.  
● Telecom: A simulation of technical support scenarios where agents must help a user complete troubleshooting steps.  

Claude Opus 4.6 achieves a score of 99.25% (Telecom) and 91.89% (Retail), averaged over 5 trials, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p). We do not include the Airline results (a simulation of airline customer service scenarios where agents must handle reservations, rebookings, and upgrades) as the policy loopholes we reported in the Claude Opus 4.5 System Card have not yet been incorporated upstream.

#### 2.8 OSWorld-Verified

OSWorld-Verified is a multimodal benchmark that evaluates an agent’s ability to complete real-world computer tasks, such as editing documents, browsing the web, and managing files, by interacting with a live Ubuntu virtual machine via mouse and keyboard actions. We followed the default settings with 1080p resolution and a maximum of 100 action steps per task.

Claude Opus 4.6 achieved an OSWorld-Verified score of 72.7% (first-attempt success rate, averaged over five runs).

#### 2.9 ARC-AGI

ARC-AGI is a fluid intelligence benchmark developed by the ARC Prize Foundation. It is designed to measure AI models’ ability to reason about novel patterns given only a few (typically 2–3) examples. Models are given input-output pairs of grids satisfying some hidden relationship, and are tasked with inferring the corresponding output for a new input grid. The benchmark comes in two variants, ARC-AGI-1 and ARC-AGI-2. These tests use private validation sets to ensure consistency and fairness across models.

The ARC Prize Foundation reports that Claude Opus 4.6 achieved 94.00% on ARC-AGI-1 and 69.17% on ARC-AGI-2 with 120k thinking tokens and High effort on their private dataset. This is state-of-the-art for both benchmarks. Opus 4.6 was trained on the public dataset for ARC-AGI-1, but did not undergo any training specifically for ARC-AGI-2.

Because ARC-AGI is a reasoning-intensive benchmark, Opus 4.6 saturates the available thinking tokens at all effort levels, leading to very similar scores. Nonetheless, at low effort, the model is able to save on tokens by stopping early 

[Showing characters 0 to 39570. Call web_fetch_exa with this URL and offset=39570 to read more.]
