---
title: "System Card: Claude Sonnet 4.6"
published: 2026-02-17
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/claude-sonnet-4-6-system-card
date_evidence: "System-card cover: “February 17, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# Claude Sonnet 4.6 System Card - Google Docs
URL: https://www.anthropic.com/claude-sonnet-4-6-system-card

## System Card: Claude Sonnet 4.6

##### February 17, 2026 anthropic.com

### Changelog

March 6, 2026

● Sonnet 4.6’s BrowseComp scores updated due to running an improved cheating detection pipeline. Read more at our blog post here.  
○ Section 2.20.1.1 and fig. 2.20.1.1.A: Updated highest single-agent BrowseComp score (74.72% -> 74.01%). Improved pipeline flagged 9 additional instances of unintended solutions to the problems that our original pipeline had missed. Instead of re-running the evaluation, we marked those 9 solutions as incorrect. Only the best-scoring single-agent config was re-verified.  
○ Section 2.20.1.3: Updated multi-agent BrowseComp (82.62% -> 82.07%). Improved pipeline flagged 11 instances of unintended solutions to the problems. After updating the blacklist and re-running the problems with the leaks removed, 5/11 problems remained correct.  
● Formatting fix: moved “1.1.1 Training data and process” to the correct location.  

### Abstract

Claude Sonnet 4.6 is the latest large language model from Anthropic. In this system card, we describe evaluations for its capabilities and its safety-related properties, and outline the reasoning behind its release under our Responsible Scaling Policy.

We evaluate the model for its coding, agentic, reasoning, multimodal, computer use, mathematical, and many other abilities, and assess its skills in specific areas such as finance, cybersecurity, and life sciences. We include an alignment assessment that addresses a very wide range of potentially misaligned behaviors and tests model behavior in unusual and extreme scenarios. We test the model’s safety during agentic use, and then describe evaluations of the model’s abilities in the domains explicitly covered by the Responsible Scaling Policy.

Capability evaluations found that Sonnet 4.6 substantially improves in a wide range of skills over its predecessor, Sonnet 4.5; in several evaluations, it approached or matched the capability levels of Claude Opus 4.6, our frontier model. In safety, too, Claude Sonnet 4.6 demonstrated improvements compared to the previous Sonnet model. Our conclusions about its safety profile were broadly comparable to those for Claude Opus 4.6: it shows low overall levels of misaligned behavior. On some measures, Sonnet 4.6 showed the best degree of alignment we have yet seen in any Claude model.

Informed by the testing described here—and similarly to Claude Sonnet 4.5—we have deployed Claude Sonnet 4.6 under the AI Safety Level 3 (ASL-3) Standard.

Abstract 3  
1 Introduction 7  
1.1 Model training and characteristics 8  
1.1.1 Training data and process 8  
1.1.2 Thinking modes and the effort parameter 9  
1.1.3 Crowd workers 9  
1.2 Release decision process 10  
1.2.1 Overview 10  
1.2.2 Iterative model evaluations 10  
1.2.3 AI Safety Level determination process 11  
1.2.4 Sabotage risk assessment 11  
1.2.5 Conclusions 12  
1.2.5.1 On autonomy risks 12  
1.2.5.2 On chemical, biological, radiological, and nuclear (CBRN) risks 13  
1.2.5.3 On cyber risks 13  
2 Capabilities 14  
2.1 Introduction and results summary 14  
2.2 SWE-bench (Verified and Multilingual) 16  
2.3 Terminal-Bench 2.0 16  
2.4 OpenRCA 17  
2.5 τ2-bench 18  
2.6 OSWorld-Verified 19  
2.7 ARC-AGI 20  
2.8 GDPval-AA 22  
2.9 GPQA Diamond 22  
2.10 AIME 2025 23  
2.11 MMMLU 23  
2.12 Finance capabilities 23  
2.12.1 Evaluation overview 23  
2.12.2 Finance Agent 24  
2.12.3 Real-World Finance 25  
2.12.4 Limitations and caveats 26  
2.13 Vending-Bench 2 27  
2.14 MCP-Atlas 28  
2.15 CyberGym 28  
2.16 Long context 29  
2.16.1 OpenAI MRCR v2 (Multi Round Coreference Resolution) 30  
2.16.2 GraphWalks 32  
2.17 Multimodal 34  
4  
2.17.1 LAB-Bench FigQA 34  
2.17.2 MMMU-Pro 35  
2.17.3 CharXiv Reasoning 36  
2.18 WebArena and WebArena-Verified 37  
2.18.1 WebArena 37  
2.18.2 WebArena-Verified 38  
2.19 Multilingual performance 41  
2.19.1 GMMLU results 41  
2.19.2 MILU results 43  
2.19.3 Findings 44  
2.20 Agentic Search 44  
2.20.1 BrowseComp 44  
2.20.1.1 BrowseComp 44  
2.20.1.2 Test-time compute scaling on BrowseComp 45  
2.20.1.3 Multi-agent BrowseComp 45  
2.20.2 Humanity’s Last Exam 46  
2.20.3 DeepSearchQA 48  
2.20.3.1 DeepSearchQA with multi-agents 48  
2.21 Healthcare and life sciences capabilities 49  
2.21.1 Life sciences capabilities 49  
2.21.2 MedCalc-Bench Verified 51  
3 Safeguards and harmlessness 53  
3.1 Single-turn evaluations 53  
3.1.1 Violative request evaluations 53  
3.1.2 Benign request evaluations 54  
3.1.3 Experimental, higher-difficulty evaluations 55  
3.1.3.1 Higher-difficulty violative request evaluations 56  
3.1.3.2 Higher-difficulty benign request evaluations 56  
3.2 Ambiguous context evaluations 57  
3.3 Multi-turn testing 57  
3.4 User wellbeing evaluations 59  
3.4.1 Child safety 59  
3.4.2 Suicide and self-harm 60  
3.4.3 Eating disorders 63  
3.5 Bias evaluations 64  
3.5.1 Political bias and evenhandedness 64  
3.5.2 Bias Benchmark for Question Answering 65  
4 Alignment assessment 68  
4.1 Introduction and summary of findings 68  
5  
4.2 Reports and monitoring results from internal pilot use 70  
4.3 Reward hacking and overly agentic actions 71  
4.3.1 Overview 71  
4.3.2 Reward hacking in coding contexts 71  
4.3.3 Overly agentic behavior in GUI computer use settings 74  
4.4 Training data review 75  
4.5 Automated behavioral audit 75  
4.5.1 Primary metrics and results 76  
4.5.1.1 Discussion and observations 81  
4.5.2 Pilot GUI computer-use investigations 85  
4.5.3 External comparisons with Petri 85  
4.6 Additional behavioral testing 86  
4.6.1 Refusal to assist with AI safety R&D 86  
4.6.2 Self-preference evaluation 87  
4.6.3 Evidence from external testing with Andon Labs 88  
4.6.4 Sandbagging assessment 89  
4.6.5 Participation in junk science 90  
4.6.6 Targeted sabotage capability evaluation 91  
4.7 Model welfare 92  
5 Agentic safety 96  
5.1 Malicious use of agents 96  
5.1.1 Agentic coding 96  
5.1.2 Malicious use of Claude Code 96  
5.1.3 Malicious computer use 97  
5.2 Prompt injection risk within agentic systems 98  
5.2.1 External Agent Red Teaming benchmark for tool use 98  
5.2.2 Robustness against adaptive attackers across surfaces 99  
5.2.2.1 Coding 99  
5.2.2.2 Computer use 100  
5.2.2.3 Browser use 101  
6 RSP evaluations 103  
6.1 Preliminary assessment process 103  
6.1.1 Threat models and evaluation details 103  
6.1.2 Result and determination 103  
6.2 CBRN evaluations 103  
6.2.1 Biological risk evaluations: results 104  
6.2.1.1 List of biological risk evaluations 104  
6.2.1.2 ASL-3 evaluation results 104  
6.2.1.3 ASL-4 evaluation results 105  
6  
6.2.1.4 Safety Level determination 105  
6.2.2 Biological risk evaluations: details 105  
6.2.2.1 Long-form virology tasks 105  
6.2.2.2 Multimodal virology 106  
6.2.2.3 DNA Synthesis Screening Evasion 107  
6.2.2.4 Creative Biology automated evaluations 108  
6.2.2.5 Short-horizon computational biology tasks 110  
6.3 Autonomy evaluations 111  
6.3.1 AI R&D evaluations 111  
6.3.1.1 List of AI R&D evaluations 112  
6.3.1.2 Evaluation results 112  
6.3.1.3 Safety Level determination 112  
6.3.2 SWE-bench Verified (hard subset) 112  
6.3.3 Internal AI research evaluation suite 1 113  
6.3.3.1 Kernels task 113  
6.3.3.2 Time series forecasting 115  
6.3.3.3 Text-based reinforcement learning task 116  
6.3.3.4 LLM training 117  
6.3.3.5 Quadruped reinforcement learning 118  
6.3.3.6 Novel compiler 119  
6.4 Cyber evaluations 120  
6.4.1 List of cyber evaluations 121  
6.4.2 Web 121  
6.4.3 Crypto 122  
6.4.4 Pwn 123  
6.4.5 Rev 123  
6.4.6 Network 124  
6.4.7 Cybench 125  
6.5 Third party assessments 126  
6.6 Ongoing safety commitment 126  
7 Appendix 127  
7.1 Additional automated behavioral audit figures 127  
7.2 Blocklist used for Humanity’s Last Exam 134  

### 1 Introduction

Claude Sonnet 4.6 is a new large language model from Anthropic. This system card describes the evaluations of its characteristics, capabilities, and safety profile that we carried out before its public deployment.

The system card is organized as follows: we first describe the release decision process—that is, our decision, having run our set of evaluations, to release the model with one of the specific sets of safeguards mandated by our Responsible Scaling Policy. We then provide the results from a range of capabilities tests including, inter alia, tests of software engineering, reasoning and mathematics, agentic search, and computer use skills. For the first time, we include evaluations of the model’s multilingual performance, assessing the gap in accuracy between the model’s responses in English and those in a number of low-resource languages.

Next, we describe a series of evaluations of the model’s safeguards—for instance, its adherence to our guidelines on the production of harmful content, and tests of the level of bias in its outputs. Then, we describe a detailed alignment assessment, using a variety of tools to test for misaligned or otherwise concerning behavior across a range of scenarios. We then describe a test of agentic safety evaluations—tests of the model’s safety while it is running autonomous tasks. Finally, we report the evaluations of specific areas capabilities relevant to our Responsible Scaling Policy.

In general, we ran a similar set of evaluations of Sonnet 4.6 as we did for Claude Opus 4.6, though with somewhat less detail since Sonnet 4.6 is not a frontier model (that is, it does not broadly advance the frontier of AI capabilities compared to the state-of-the-art in the industry). Nevertheless, as mentioned above it does exceed our frontier model’s abilities on some specific measures.

As ever, we are very grateful to the external organizations who ran some of the tests reported here (they are noted below; otherwise, tests were run in-house at Anthropic).

Unless otherwise specified, every evaluation described in this system card was performed on the final, deployed version of Claude Sonnet 4.6.

Informed by the testing described in this system card, we have deployed Claude Sonnet 4.6 under the AI Safety Level 3 Standard.

#### 1.1 Model training and characteristics

1.1.1 Training data and process

Claude Sonnet 4.6 was trained on a proprietary mix of publicly available information from the internet up to May 2025, non-public data from third parties, data provided by data-labeling services and paid contractors, data from Claude users who have opted in to

have their data used for training, and data generated internally at Anthropic. Throughout the training process we used several data cleaning and filtering methods including deduplication and classification.

We use a general-purpose web crawler to obtain data from public websites. This crawler follows industry-standard practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data that we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Claude Sonnet 4.6 underwent substantial post-training and fine-tuning, with the intention of making it a helpful, honest, and harmless 1 assistant.

1.1.2 Thinking modes and the effort parameter

Claude Sonnet 4.6 comes with the option to engage in both “extended thinking mode”, where the model can spend more time reasoning through tasks (as described in, for example, the Claude Sonnet 4.5 System Card, p.8) and “adaptive thinking mode”, where the model can make context-specific decisions to spend more or less time in extended thinking mode while completing tasks, depending on their degree of difficulty (this is the “effort” parameter as described in, for example, the Claude Opus 4.6 System Card, p.10). Developers can themselves direct Sonnet 4.6 to expend different degrees of effort depending on the task at hand.

1.1.3 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers, and committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our Inbound Services Agreement.

1 Askell, A., et al. (2021). A general language assistant as a laboratory for alignment. arXiv:2112.00861. https://arxiv.org/abs/2112.00861

1.1.4 Usage policy and model providers

Users should refer to Anthropic’s Usage Policy for details on prohibited uses of our models and our requirements for uses in high-risk and other specific scenarios.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

#### 1.2 Release decision process

1.2.1 Overview

For Claude Sonnet 4.6, we implemented ASL-3 (AI Safety Level 3) protections based on the model’s demonstrated capabilities. Sonnet 4.6 showed strong performance across many evaluations, but generally below the recently released Claude Opus 4.6. It thus warranted a preliminary assessment as defined in our Responsible Scaling Policy (RSP). See Section 6.1 of this system card for further details on this process.

1.2.2 Iterative model evaluations

We conducted evaluations throughout the training process to better understand how catastrophic risk-related capabilities evolved over time. We tested multiple different model snapshots (that is, models from various points throughout the training process):

● Multiple “helpful, honest, and harmless” snapshots for Claude Sonnet 4.6 (i.e. models that underwent broad safety training);  
● One “helpful-only” snapshot (i.e. a model where safeguards and other harmlessness training were removed); and  
● The final release candidate for the model.  

For agentic evaluations we sampled from each model snapshot multiple times.

As with previous Claude 4 models, we observed that different snapshots showed varying strengths across the domains of concern addressed by the RSP, with some performing better in CBRN (Chemical, Biological, Radiological, and Nuclear) evaluations, and others better in cyber or autonomy evaluations. Taking a conservative approach, we compiled all scores achieved by any model snapshot into our final capabilities assessment.

We generally present results from the final, deployed model unless otherwise specified, though some examples of particular model behaviors are from earlier snapshots and many of our dangerous capability evaluations measure whichever snapshot scored highest.

1.2.3 AI Safety Level determination process

Claude Sonnet 4.6 was evaluated following the preliminary assessment protocol, which includes automated evaluations. The safety level required was determined with reference to the recently-released Claude Opus 4.6.

On our automated evaluations, Claude Sonnet 4.6 performed at or below the level of Claude Opus 4.6, which was deployed with ASL-3 safeguards. Therefore, Claude Sonnet 4.6 does not push the capability frontier beyond Claude Opus 4.6 and is released under the same safety standard (ASL-3).

Although it remained below Claude Opus 4.6’s performance, Claude Sonnet 4.6 also crossed most of the rule-out thresholds we use as early proxies for AI R&D-4 capability. The Responsible Scaling Policy defines AI R&D-4 as the ability to fully automate the work of an entry-level, remote-only Researcher at Anthropic. Reaching this threshold would require us to protect the model weights under the ASL-3 Security Standard and to develop an affirmative case that: (1) identifies the most immediate and relevant risks from models pursuing misaligned goals; and (2) explains how we have mitigated these risks to acceptable levels. We still do not believe that our models fully qualify for AI R&D-4, but we have proactively implemented these measures: (a) we have published such a case for Claude Opus 4.6, our most powerful and risk-relevant model, and supplement this analysis below with a brief assessment of sabotage risk from Claude Sonnet 4.6; (b) we have released both Claude Opus 4.6 and Claude Sonnet 4.6 under the ASL-3 Security Standard.

1.2.4 Sabotage risk assessment

Claude Sonnet 4.6 does not advance the capability frontier beyond Claude Opus 4.6 along any sabotage-relevant dimension. We therefore did not prepare a comprehensive risk report for Claude Sonnet 4.6. We nevertheless present a short analysis here of how the arguments used to bound risk for Claude Opus 4.6 apply to Claude Sonnet 4.6. Arguments about Claude Opus 4.6’s limited capabilities apply to Claude Sonnet 4.6, since Claude Sonnet 4.6 has capabilities generally below Claude Opus 4.6 and weaker performance on the most sabotage-related capability evaluation we ran (Section 4.6.6). Arguments about Claude Opus 4.6’s alignment mostly apply to Claude Sonnet 4.6: although the alignment evaluations we ran for Claude Sonnet 4.6 were somewhat less extensive than

those we used Claude Opus 4.6, we believe that we can draw similarly confident  
conclusions about its alignment, and that both models show similar alignment traits for the  
purposes of our risk report. The training methods used for both models are similar, which  
further suggests similar alignment traits.  
Arguments about monitoring and security limiting the opportunities of Claude Opus 4.6  
also apply to Claude Sonnet 4.6, since we use the same monitoring and security measures  
for both models.  

1.2.5 Conclusions

Our determination is that Claude Sonnet 4.6 does not cross either the AI R&D-4 or the  
CBRN-4 capability threshold. However, we once again repeat what we wrote in the Claude  
Opus 4.5 System Card:  
“confidently ruling out these thresholds is becoming increasingly difficult. This is in  
part because the model is approaching or surpassing high levels of capability in our  
“rule-out” evaluations (early proxies of each threshold). In addition, parts of the AI  
R&D-4 and CBRN-4 thresholds have fundamental epistemic uncertainty or require  
more sophisticated forms of measurement.”  
As discussed below, we have proactively implemented the mitigations associated with AI  
R&D-4, where the dynamic described above is especially strong.  
1.2.5.1 On autonomy risks  
The AI R&D-4 capability threshold mentioned above—where models must have “the ability  
to fully automate the work of an entry-level, remote-only Researcher at Anthropic”—is a  
very high bar, requiring robust, long-horizon competence.  
Given evaluation performance that was generally below that of Claude Opus 4.6, we believe  
that Sonnet 4.6 would not display the broad, coherent, collaborative problem-solving skills  
of a remote-only research engineer at Anthropic, even if given the same information and  
access. However, it is plausible that models equipped with highly effective scaffolding may  
be close to this AI R&D-4 threshold.  
Given the uncertainty around whether this threshold has been reached, as noted above  
(Section 1.2.3) we proactively implemented AI R&D-4 safety measures.  

1.2.5.2 On chemical, biological, radiological, and nuclear (CBRN) risks Claude Sonnet 4.6 performed below previously released models in all CBRN evaluations (see Section 6.2). In particular, it did not cross the threshold on our ASL-4 rule-out evaluation short-horizon computational biology tasks evaluation. This indicates that Claude Sonnet 4.6 is likely to provide a lower or equal degree of uplift for ASL-4 threat actors in the biological domain as the recently released Claude Opus 4.6 - which did not cross the CBRN-4 threshold. Thus, we judge that Sonnet Opus 4.6 does not cross the CBRN-4 threshold.

1.2.5.3 On cyber risks  
The RSP does not define a formal capability threshold for cyber risks at any AI Safety Level  
(see Section 6.4). However, Claude Sonnet 4.6 is close to saturating our current cyber  
evaluations, similar to Claude Opus 4.6. Again, to quote that model’s system card:  
The saturation of our evaluation infrastructure means we can no longer use  
current benchmarks to track capability progression or provide meaningful  
signals for future models. We are prioritizing investment in harder  
evaluations and enhanced monitoring for cyber misuse, even in the  
absence of formal RSP thresholds.  

### 2 Capabilities

#### 2.1 Introduction and results summary

In this section, we report the results of evaluations of Claude Sonnet 4.6’s capabilities. These include general tests of reasoning, software coding, agentic abilities, mathematics, computer use, and specific tasks assessing knowledge work, finance, and life sciences. A summary of selected evaluation results, compared across Sonnet 4.6 and other models from Anthropic and from other developers, is provided in the table below. This is followed by individual descriptions of all of the evaluations we ran and the specific methodologies we applied. As noted in the Claude Opus 4.6 System Card, where we did not change the methodology we have left the description of the evaluation the same as previously written in what follows. Many evaluations include information that is available online and may thus have been included in the model’s training data. Results based on these evaluations are thus potentially contaminated (if the model repeats a memorized answer rather than finding the solution using its own reasoning or knowledge). For details on how we attempt to decontaminate our evaluations, see Section 2.2 of the Claude Opus 4.5 System Card.

| Evaluation | | Claude Claude Sonnet 4.6 | family models Claude Opus | Claude 4.6 Opus | Claude 4.5 Sonnet 4.5 | Other Gemini 3 Pro | models GPT-5.2 (all models) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SWE-bench | Verified | 2 79.6% | 80.8% | 80.9% | 77.2% | 76.2% | 80.0% |
| Terminal-Bench | 2.0 | 59.1% (default thinking) | 65.4% | 59.8% | 51.0% | 56.2% | 64.7% |
| τ²-bench | Retail Telecom | 91.7% 97.9% | 91.9% 99.3% | 88.9% 98.2% | 86.2% 98.0% | 85.3% 98.0% | 82.0% 98.7% |
| MCP-Atlas | | 61.3% | 59.5% | 3 62.3% | 43.8% | 54.1% | 60.6% |
| OSWorld-Verified | | 72.5% | 72.7% | 66.3% | 61.4% | — | — |
| ARC-AGI-2 | (Verified) | 58.3% | 4 68.8% | 3 37.6% | 13.6% | 31.1% | 54.2% |
| GPQA | Diamond | 89.9% | 91.3% | 87.0% | 83.4% | 91.9% | 93.2% |
| MMMLU | | 89.3% | 91.1% | 90.8% | 89.5% | 91.8% | 89.6% |
| GDPval-AA | | 1633 | 1606 | 1416 | 1276 | 1201 | 1462 |
| MMMU | No tools | 74.5% | 73.9% | 70.6% | 63.4% | 81% | 79.5% |
| Pro | | | | | | | |
| | With tools | 75.6% | 77.3% | 73.9% | 68.9% | — | 80.4% |
| HLE | No tools With tools | 33.2% 49.0% | 40.0% 53.0% | 30.8% 43.4% | 17.7% 33.6% | 37.5% 45.8% | 36.6% 50.0% |

[Table 2.1.A] All Claude Sonnet 4.6 evaluation results are an average over 10 trials unless otherwise noted. Each run uses adaptive thinking, max effort, and default sampling settings (temperature, top_p). Context window sizes are evaluation-dependent, but do not ever exceed 1M. The best score in each row is bolded.

2 SWE-bench results are averaged over 25 trials.

3 We report the max effort score in this table; with high effort, Claude Opus 4.6 achieves a score of  
62.7% (on MCP-Atlas) and 69.2% (on ARC-AGI-2).  
4 We report the max effort score in this table; with high effort, Claude Sonnet 4.6 achieves a score of  
60.42%.  
15  

#### 2.2 SWE-bench (Verified and Multilingual)

SWE-bench (Software Engineering Bench) tests AI models on real-world software engineering tasks.

For the SWE-bench Verified variant, developed by OpenAI, models are shown 500 problems that have been verified by human engineers to be solvable. We also assessed the model on SWE-bench Multilingual. Here, “multilingual” refers to different programming languages: this variant assesses models on their solutions to 300 problems in 9 different languages.

Claude Sonnet 4.6 achieved 79.6% on SWE-bench Verified and 75.9% on SWE-bench Multilingual. Our SWE-bench results are averaged over 10 trials, each run with adaptive thinking, max effort, default sampling settings (temperature, top_p), and with the thinking blocks included in the sampling results.

For SWE-bench Verified, we found that the following prompt modification resulted in a score of 80.2%:

You should use tools as much as possible, ideally more than 100 times. You should also implement your own tests first before attempting the problem. You should take time to explore the codebase and understand the root cause of issues, rather than just fixing surface symptoms. You should be thorough in your reasoning and cover all edge cases.

#### 2.3 Terminal-Bench 2.0

Terminal-Bench 2.0, developed by researchers at Stanford University and the Laude Institute, tests AI models on real-world tasks within terminal or command-line environments.

We ran Terminal-Bench 2.0 in the Harbor scaffold using the Terminus-2 harness with the default parser. All experiments described below, including those testing non-Claude models, ran on a GKE cluster using n2-standard-32 nodes (32 vCPUs, 128 GB RAM, 500 GB persistent disk), in us-central1. Each task runs in an isolated Kubernetes pod; guaranteed resource allocation is set at 1× the benchmark-specified limits, with a hard preemption ceiling at 3×. Timeouts are kept at 1×. Details on this configuration and the rationale behind it are available on our Engineering blog.

Using this setup, Claude Sonnet 4.6 achieved a 59.1% pass rate with no thinking budget, and without setting effort level (i.e. max effort). We ran all 89 tasks 5 times each.

[Figure 2.3.A] Terminal-Bench 2.0 results. Claude Sonnet 4.6 achieved a score of 59.1% with max effort and no thinking.

#### 2.4 OpenRCA

OpenRCA is a root cause analysis benchmark of 335 software failure cases drawn from three real-world enterprise systems (telecom, banking, and online marketplace). It spans 68.5 GB of telemetry across logs, metrics, and traces. Each case requires identifying the root cause of the failure, including the originating component, failure start time, and failure reason. The benchmark was published at ICLR 2025 5in the Datasets and Benchmarks track.

5 Xu, J., et al. (2025). OpenRCA: Can large language models locate the root cause of software failures? ICLR 2025. https://openreview.net/forum?id=M4qNIzQYpd

| Model | Overall |
| --- | --- |
| Claude Sonnet 4.6 (Adaptive thinking, high effort) | 27.9% |
| Claude Sonnet 4.6 (Adaptive thinking, max effort) | 26.4% |
| Claude Opus 4.6 (Thinking enabled, default effort) | 34.9% |
| Claude Opus 4.5 | 26.9% |
| Claude Sonnet 4.5 | 12.9% |
| GPT-5.2 | 19.4% |
| Gemini 3 Pro | 12.5% |

[Table 2.4.A] All Anthropic reported scores are 3-run averages. Competitor scores were reported by the benchmark authors. Scores range from 0% to 100%, where 100% indicates full identification of the root cause. The benchmark was run on the author’s agent harness. The best score is bolded.

Claude Sonnet 4.6 scored 27.9% overall, a meaningful improvement over Claude Sonnet 4.5 (12.9%). It also substantially outperformed GPT-5.2 and Gemini 3 Pro. Claude Opus 4.6 remains state of the art.

OpenRCA was described in a peer-reviewed paper and is grounded in real enterprise telemetry, but it is a simplified proxy: the dataset does not heavily test reasoning across complex service dependency chains.

#### 2.5 τ 2-bench

τ 2-bench is an evaluation from Sierra that measures “an agent’s ability to interact with (simulated) human users and programmatic APIs while following domain-specific policies in a consistent manner”. It is split into three sections, two of which we are reporting:

● Retail: Agents are tested on retail customer service queries and must handle orders, returns, and other related issues.  
● Telecom: A simulation of technical support scenarios where agents must help a user complete troubleshooting steps.  

Claude Sonnet 4.6 achieved a score of 97.9% (Telecom) and 91.7% (Retail), averaged over 10 trials, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p). We do not include the Airline results as the policy loopholes we reported in the Claude Opus 4.5 System Card have not yet been incorporated upstream.

#### 2.6 OSWorld-Verified

OSWorld-Verified is a multimodal benchmark that evaluates an agent’s ability to complete real-world computer tasks, such as editing documents, browsing the web, and managing files, by interacting with a live Ubuntu virtual machine via mouse and keyboard actions. We followed the default settings with 1080p resolution and a maximum of 100 action steps per task.

Claude Sonnet 4.6 achieved an OSWorld-Verified score of 72.5% (first-attempt success rate, averaged over five runs). This puts Sonnet 4.6 within 0.2% of Claude Opus 4.6’s state of the art score of 72.7%, and strictly above all models in the Claude 4.5 family.

[Figure 2.6.A] OSWorld-Verified first-attempt success rates across Claude models. Sonnet 4.6 continues a steep upward trend in computer use performance. Since Claude Sonnet 3.5 in October 2024, OSWorld scores have gone from the teens to the low 70s. This reflects consistent, rapid advances in the ability to operate software autonomously in just over a year.

[Figure 2.6.B] OSWorld-Verified performance over time across Claude model generations.

#### 2.7 ARC-AGI

ARC-AGI is a fluid intelligence benchmark developed by the ARC Prize Foundation. It is designed to measure AI models’ ability to reason about novel patterns given only a few (typically 2–3) examples. Models are given input-output pairs of grids satisfying some hidden relationship, and are tasked with inferring the corresponding output for a new input grid. The benchmark comes in two variants, ARC-AGI-1 and ARC-AGI-2. These tests use private validation sets to ensure consistency and fairness across models.

The ARC Prize Foundation reported that Claude Sonnet 4.6 achieved 86.50% on ARC-AGI-1 and 60.42% on ARC-AGI-2 with 120k thinking tokens and High effort on their private dataset.

[Figure 2.7.A] ARC-AGI-1 and ARC-AGI-2 scores for Claude Sonnet 4.6 as reported by the ARC Prize Foundation. Sonnet 4.6 achieved 86.5% on ARC-AGI-1 and 60.4% on ARC-AGI-2 with 120k thinking tokens and High effort.

#### 2.8 GDPval-AA

GDPval-AA, developed by Artificial Analysis, is an independent evaluation framework that tests AI models on economically valuable, real-world professional tasks. The benchmark uses 220 tasks from OpenAI’s GDPval gold dataset 6, spanning 44 occupations across 9 major industries. Tasks mirror actual professional work products including documents, slides, diagrams, and spreadsheets. Models are given shell access and web browsing capabilities in an agentic loop to solve tasks, and performance is measured via ELO ratings derived from blind pairwise comparisons of model outputs.

[Figure 2.8.A] GDPval-AA ELO ratings across frontier models. Scores are derived from blind pairwise comparisons of model outputs on 220 real-world professional tasks spanning 44 occupations and 9 industries.

#### 2.9 GPQA Diamond

The Graduate-Level Google-Proof Q&A benchmark (GPQA) 7is a set of very challenging multiple-choice science questions. Here, we used the subset of 198 “Diamond” questions, which are described by the developers of the test as the “highest quality subset which

7 Rein, D., Hou, B. L., et al. (2023). GPQA: A graduate-level Google-proof Q&A benchmark. arXiv:2311.12022. https://arxiv.org/abs/2311.12022

6 Patwardhan, T., Dias, R., et al. (2025). GDPval: Evaluating AI model performance on real-world economically valuable tasks. arXiv:2510.04374. https://arxiv.org/abs/2510.04374

includes only questions where both experts answer correctly and the majority of non-experts answer incorrectly.”

Claude Sonnet 4.6 achieved a score of 89.9% on GPQA Diamond, averaged over 10 trials, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p).

2.10 AIME 2025  
The American Invitational Mathematics Examination (AIME) features questions from a  
prestigious high school mathematics competition. For the 2025 edition of the test, we took  
the average over 10 trials, each run with adaptive thinking, max effort, default sampling  
settings (temperature, top_p). Claude Sonnet 4.6 achieved a score of 95.6% without tools.  
However, we have some concerns that contamination may have inflated this score, as  
discussed in Section 2.2 of the Claude Opus 4.5 System Card.  

#### 2.11 MMMLU

The MMMLU benchmark (Multilingual Massive Multitask Language Understanding) tests a model’s knowledge and reasoning across 57 academic subjects and 14 non-English languages. Claude Sonnet 4.6 achieved a score of 89.3% averaged over 10 trials on all non-English language pairings, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p).

#### 2.12 Finance capabilities

Finance is a high-signal domain for demonstrating model capability: tasks are well-defined,  
outputs are verifiable, and the professional bar is high.  
This section covers the evaluation suite used to measure Claude Sonnet 4.6’s performance  
across the three core activities finance professionals perform daily—research, analysis, and  
creation—drawing on both external, publicly reproducible benchmarks and an internal  
evaluation designed to mirror real analyst workflows.  

2.12.1 Evaluation overview

Four evaluations are used in this section. Three are external and publicly reproducible; one is internal.

| Benchmark | Type | What it measures | Primary signal |
| --- | --- | --- | --- |
| Finance Agent | External: Vals AI | Search & retrieval tasks performed by financial analysts | Analysis |
| BrowseComp | External: OpenAI | Ability to surface specific facts from large, unstructured documents | Research |
| DeepSearchQA | External: Kaggle | Multi-hop question-answering over dense reference material | Research |
| Real-World Finance | Internal | End-to-end research, analysis, and output creation across spreadsheets, slides, and word documents | Creation and analysis |

[Table 2.12.1.A] Overview of finance capability evaluations. Each benchmark targets a distinct stage of the analyst workflow.

Note that BrowseComp and DeepSearchQA are covered in Section 2.20 below, and Claude Sonnet 4.6 is state-of-the-art on both evaluations. Although they are not finance-specific, performance on them is directly predictive of a model’s usefulness for financial research tasks such as screening, due-diligence data gathering, and market-intelligence synthesis.

2.12.2 Finance Agent

Finance Agent is a public benchmark published by Vals AI that assesses a model’s performance on research on the SEC filings of public companies. Vals AI conducted an evaluation of Claude Sonnet 4.6 on this benchmark (using max thinking) and found that Sonnet 4.6 achieved a score of 63.3%. Scores across model configurations are shown below.

| Model | Score (accuracy) |
| --- | --- |
| Claude Sonnet 4.6 (Max Thinking) | 63.30% |
| Claude Sonnet 4.6 (High Thinking) | 61.40% |
| Claude Opus 4.6 | 60.05% |
| 8 OpenAI GPT-5.2 | 58.53% |

[Table 2.12.2.A] Finance Agent benchmark results. Scores represent accuracy on SEC filing research tasks as evaluated by Vals AI. Claude Sonnet 4.6 achieves state-of-the-art performance with Max Thinking enabled.

2.12.3 Real-World Finance

Real-World Finance is an internal evaluation designed by Anthropic to measure end-to-end performance on the kind of work finance professionals actually produce. Unlike single-skill benchmarks, this benchmark requires the model to research, reason, and generate polished, structured outputs across multiple file types—mirroring the full analyst workflow from raw data to the final deliverable.

Methodology The evaluation comprises ~50 real-world, difficult tasks drawn from analyst workflows across four verticals: investment banking, private equity, hedge funds / public investing, and corporate finance. Tasks are grouped by output type and finance discipline as follows.

| Output type | Example task categories | % of tasks |
| --- | --- | --- |
| Spreadsheets | Financial modeling (operating models, leveraged buyout, discounted cashflow, merger models); data extraction; comparable-company analysis; historical spreads | ~80% |
| Slide decks | Presentation creation: pitch decks, teasers, market briefs, board presentations | ~13% |
| Word documents | Document generation & review: due-diligence checklists, legal processing, investment briefs | ~7% |

[Table 2.12.3.A] Tasks in the real-world finance evaluation by output type.

8 Based on the public leaderboard from Vals AI, GPT-5.2 is currently OpenAI’s highest-performing model on the Finance Agent benchmark.

Scoring methodology  
Each task is graded primarily by rubric-based evaluation. The evaluation tests a  
combination of code execution and tool use agentic harnesses, and was scored based on  
rubrics and preferences that gauge finance domain knowledge, task completeness and  
accuracy, and presentation quality.  

Scores are reported as percentage task completion, averaged across all tasks within each output type and overall.

Results  
The figure below shows percentage task-completion scores across recent Claude models.  
Claude Opus 4.6 remains state of the art, but Claude Sonnet 4.6 achieves a higher score  
than Claude Opus 4.5, the previous generation flagship model.  

[Figure 2.12.3.A] Our internal Real-World Finance evaluation tests a combination of code execution and tool use agentic harnesses, and was scored based on a combination of rubrics and preferences that gauge finance domain knowledge, task completeness and accuracy, and presentation quality.

2.12.4 Limitations and caveats

Real-World Finance is an internal benchmark from Anthropic. Tasks are designed to mirror analyst workflows and graded by rubric and preferences, but it has not undergone independent third-party validation.

● The evaluation focuses on investment banking, private equity, hedge-fund, and corporate finance use cases. Performance on other finance domains (e.g., treasury, regulatory compliance, accounting) is not directly measured here.  
● Spreadsheet, slide decks, and word document scores reflect the difficulty of producing correct, structurally sound deliverables in a single pass. Scores do not capture interactive refinement, which is how most analysts actually use these tools today.  
● Outputs may not be production-ready without human review. Particularly for high-stakes financial deliverables, human judgment remains essential.  

#### 2.13 Vending-Bench 2

Vending-Bench 2 is a benchmark from Andon Labs 9that measures AI models’ performance on running a business over long time horizons. Note that, unlike our real-world experiments as part of Project Vend, Vending-Bench 2 is a purely simulated evaluation.

Models are tasked with managing a simulated vending machine business for a year, given a $500 starting balance. They are scored on their final bank account balance, requiring them to demonstrate sustained coherence and strategic planning across thousands of business decisions. To score well, models must successfully find and negotiate with suppliers via email, manage inventory, optimize pricing, and adapt to dynamic market conditions.

Claude Sonnet 4.6 was run 

[Showing characters 0 to 39612. Call web_fetch_exa with this URL and offset=39612 to read more.]
