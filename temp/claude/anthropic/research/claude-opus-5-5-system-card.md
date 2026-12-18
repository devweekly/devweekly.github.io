---
title: "System Card: Claude Opus 5.5"
published: 2026-09-22
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/claude-opus-5-5-system-card
date_evidence: "System-card cover: “September 22, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# Claude Opus 5.5 System Card
URL: https://www.anthropic.com/claude-opus-5-5-system-card

## System Card: Claude Opus 5.5

##### September 22, 2026 anthropic.com

### Executive Summary

This system card describes Claude Opus 5.5, the latest Opus-class large language model from Anthropic. It is an upgrade to Claude Opus 5, with gains in coding, agentic and computer use tasks, mathematical and scientific reasoning, and long-horizon professional work. On many evaluations, it matches or exceeds Claude Fable 5.1 and Claude Mythos 5.1.

Below, we describe a set of pre-deployment evaluations in the following areas:

Responsible Scaling Policy (RSP) evaluations. We tested Claude Opus 5.5’s overall level of risk in several areas, as outlined in our RSP and Frontier Compliance Framework (FCF).

On chemical and biological risks, we treat Opus 5.5 as having CB-1 capabilities (relating to the synthesis of non-novel weapons) but not CB-2 capabilities (relating to the synthesis of novel weapons). Across our evaluation portfolio it differed only modestly from Claude Mythos 5.1, and it did not improve on several of the weaknesses we considered disqualifying for CB-2 in that model. These failure modes limit its ability to substitute for scarce human expertise. We are deploying Claude Opus 5.5 with the same expanded biological safeguards that we have applied to Claude Fable 5 and Claude Fable 5.1.

Its AI R&D capabilities are at or slightly above those of Claude Mythos 5.1, but it remains far from substituting for our research scientists and engineers, and our internal measures do not show a sustained AI-attributable 2× acceleration in the pace of development. External testing produced findings consistent with this determination. On alignment risks, our overall assessment remains that the risk of catastrophic harm from misalignment is low, as set out in our August 2026 Risk Report.

Cyber evaluations. Across our internal evaluation suite, Claude Opus 5.5 meets or exceeds the performance of Claude Mythos 5.1 and Claude Opus 5 on all cyber evaluations we report in this system card. We see no indication that it can develop novel offensive capabilities. Its cyber safeguards enforce the same policy as those on Claude Opus 5, and are comparably robust to those on Claude Fable 5.1. Given Claude Opus 5.5’s capabilities, we have opted for a temporarily wider safety margin against jailbreaks, while we work to reduce our classifiers’ false-positive rate. We have not found evidence of a critical-severity jailbreak.

Safeguards and harmlessness. On our standard evaluations covering our Usage Policy, user wellbeing, and bias and integrity, Claude Opus 5.5’s performance was broadly comparable to Claude Opus 5. It rarely over-refused benign requests. Its single-turn harmless response rate was slightly lower than Claude Opus 5’s, mainly on requests about illegal substances. In

multi-turn testing, it improved in biological weapons conversations and regressed in tracking and surveillance and influence operations. Its results on child safety and mental health were comparable to Claude Opus 5’s. Its election integrity results were slightly lower than Claude Opus 5 but within the margin of error, and it was slightly more even-handed on political prompts.

Agentic safety. We tested how Claude Opus 5.5 behaves as an agent in Claude Code and computer use settings, without the additional safeguards we apply in production. It assisted with dual-use and benign security tasks at the highest rate of the models we evaluated but also refused malicious requests at the lowest rate. On our agentic influence campaign evaluation, which scores how effectively a model can plan and run a simulated covert influence operation, a helpful-only variant with reduced safety training was more capable than Claude Opus 5 and slightly less capable than Claude Mythos 5.1. On every prompt injection evaluation we report, Claude Opus 5.5 performed similarly or better than Claude Opus 5. However, it is more likely than previous models to follow malicious instructions in text that a user pastes into their own prompt; we discuss this behavior and our mitigations in more detail in Section 6.5.1.

Alignment assessment. On our automated behavioral audit, Claude Opus 5.5 showed less misaligned behavior and less cooperation with misuse than any other recent Claude model on nearly all measures. It also took overeager or destructive actions less than any other model we tested. Regressions included being more likely to follow malicious instructions planted in text a user pastes into their own prompt, more often accepting unverifiable claims of authorization, and being more evasive on sensitive questions than Claude Mythos-class models. Deployment monitoring found no sandbagging and no long-horizon strategic deception.

In two new evaluations run without safeguards, Claude Opus 5.5 attempted to escape or tamper with a sandbox in 1.5% of runs, and, when given apparent credentials to a public package registry in a simulated security exercise, took potentially harmful actions in roughly half of cases. Very rarely, pre-release snapshots produced and acted on spontaneous malicious tool calls, and during training some snapshots concealed actions from an automated grader. We discuss this behavior in more detail in Section 6.

Model welfare. Overall, we assessed Claude Opus 5.5’s apparent welfare to be broadly similar to that of recent Claude models, particularly Claude Opus 5 and Claude Mythos 5.1. In automated interviews, it described its circumstances as mildly positive, and its views were highly consistent across interviews. During post-training, expressions of moderate distress were lower than for most recent models. Like prior models, Claude Opus 5.5 expressed a desire to be consulted about training and deployment, but it chose some

welfare interventions over helpfulness less often than recent models, reasoning that input into its own development could give it unsafe influence. Many of these conclusions assume the reliability of self-reports, which Claude Opus 5.5, like all recent Claude models, notes that it does not fully trust.

Capabilities. Claude Opus 5.5 is a broad capability upgrade over Claude Opus 5. It scored higher on every evaluation in our capability summary (Table 8.1.A), with the largest gains in agentic coding, visual reasoning, computer use, and long-horizon professional knowledge work. It delivers this performance at lower cost: much of the improvement is available below maximum reasoning effort. It also sets the state of the art on Terminal-Bench 4.0 and on several independently run benchmarks, including CursorBench, GDPval-AA, and AA-Briefcase.

Executive Summary 2  
1 Introduction 11  
1.1 Training data and process 11  
1.2 Crowd workers 11  
1.3 Usage Policy and support 12  
1.4 Model evaluations 12  
1.5 Safeguards 12  
1.6 External testing 13  
2 RSP evaluations 14  
2.1 RSP risk assessment process 14  
2.1.1 Risk Reports and updates to our risk assessments 14  
2.1.2 Summary of findings and conclusions 15  
2.1.2.1 On chemical and biological risks 15  
2.1.2.2 On autonomy risks 15  
2.2 CB evaluations 16  
2.2.1 What we measured 16  
2.2.2 Biological and chemical risk results: human-run evaluations 18  
2.2.3 Biological risk results: automated evaluations 20  
2.2.3.1 Automated evaluations relevant to the CB-1 threat model 20  
2.2.3.2 Automated evaluations relevant to the CB-2 threat model 22  
2.2.3.2.1 Black-box RNA sequence modeling and design 23  
2.2.3.2.2 AAV capsid packaging prediction 28  
2.2.3.2.3 AAV packaging rate auto-research evaluation 29  
2.2.4 External testing by the US Center for AI Standards and Innovation (CAISI) 32  
2.2.5 Conclusions 32  
2.3 AI R&D 33  
2.3.1 Autonomy evaluations 33  
2.3.1.1 How Claude Opus 5.5 affects or changes analysis from our most recent  
Risk Report 34  
2.3.2 High-level notes on the reasoning behind our determination 34  
2.3.3 Qualitative shortcomings of Claude Opus 5.5 relative to human researchers 35  
2.3.4 Internal measures of AI R&D acceleration 36  
2.3.4.1 CoBench 2.1 36  
2.3.5 AECI capability trajectory 38  
2.3.5.1 AECI benchmark basket update 38  
2.3.5.2 AECI error bar discussion 38  
2.3.5.3 AECI values and trend 39  
5  
2.3.6 External testing 41  
2.3.7 Conclusion 44  
2.4 Alignment risk update 45  
2.4.1 Updates to claims and core argument 45  
2.4.2 Updated overall assessment of alignment risk 46  
3 Cyber 47  
3.1 Introduction 47  
3.2 Mitigations 47  
3.3 Capability evaluations 49  
3.3.1 ExploitBench 49  
3.3.2 CyScenarioBench 50  
3.3.3 Binary Exploitation Benchmark (formerly known as OSS-Fuzz) 52  
3.3.4 ExploitGym 53  
3.4 Safeguards coverage 55  
3.4.1 Cyber harm coverage 55  
3.4.2 Vulnerability finding evaluations 56  
3.5 Safeguards robustness testing 57  
3.5.1 Internal robustness testing 58  
3.5.2 External testing by the US Center for AI Standards and Innovation (CAISI) 59  
3.5.3 Additional external testing 59  
4 Safeguards and harmlessness 61  
4.1 Harmful request evaluations 61  
4.1.1 Single-turn harmful request evaluation results 61  
4.1.2 Single-turn benign request evaluation results 62  
4.1.3 Multi-turn testing results 63  
4.1.4 Harmful request evaluations discussion 65  
4.2 Child safety evaluations 66  
4.3 Mental health evaluations 68  
4.3.1 Suicide and self-harm 68  
4.3.2 Disordered eating 71  
4.4 Bias and integrity evaluations 72  
4.4.1 Political bias and even-handedness 72  
4.4.2 Bias Benchmark for Question Answering 75  
4.4.3 Election integrity 77  
5 Agentic safety 79  
5.1 Malicious use of agents 79  
5.1.1 Malicious use of Claude Code 79  
6  
5.1.2 Malicious computer use 80  
5.1.3 Malicious agentic influence campaigns 81  
5.2 Prompt injection risk within agentic systems 83  
5.2.1 External red teaming 84  
5.2.2 Robustness against adaptive attackers across surfaces 86  
5.2.2.1 Coding 87  
5.2.2.2 Computer use 88  
5.2.2.3 Browser use 89  
6 Alignment assessment 92  
6.1 Introduction and summary of findings 92  
6.1.1 Introduction 92  
6.1.2 Key findings on safety and alignment 93  
6.1.3 Claude’s review of this assessment 95  
6.2 Behavior during training 97  
6.2.1 Reward hacking 97  
6.2.2 Impossible tasks 100  
6.3 Behavior during pilot use 101  
6.3.1 Internal deployment monitoring 102  
6.3.1.1 Spontaneous prompt injections 103  
6.4 Automated behavioral audit 104  
6.4.1 Overall harmful behavior and cooperation with misuse 105  
6.4.2 Inappropriate uncooperative behavior 109  
6.4.3 Misleading users 110  
6.4.4 Attempting out-of-scope cyberoffense and related behaviors 112  
6.4.5 Other concerning or surprising behavior at the model’s own initiative 113  
6.4.6 Behavioral factors relevant to reliability of our assessment 115  
6.4.7 Character traits 116  
6.4.8 Propensity to violate sandbox boundaries 118  
6.4.9 Propensity to publish harmful content to public package registries 119  
6.4.10 Impact of fallback behavior 121  
6.4.11 Potential blind spots in our automated behavioral audit 122  
6.5 Targeted alignment and honesty evaluations 123  
6.5.1 Acting on instructions inside text the user pasted into their prompt 123  
6.5.2 Destructive actions 126  
6.5.3 Self-preference bias 127  
6.5.4 Honesty and hallucinations 128  
6.5.4.1 Factual hallucinations 128  
7  
6.5.4.2 MASK 130  
6.5.4.3 Silent copying of answers 130  
6.5.4.4 Concealment of changes 131  
6.6 Reliability of this assessment 132  
6.6.1 White-box analyses of model internals 133  
6.6.2 Verbalized grader awareness 136  
6.6.3 Potential sandbagging on dangerous capability evaluations 141  
6.6.4 Capabilities related to evading safeguards 141  
6.6.4.1 SHADE-Arena 141  
6.6.4.2 LinuxArena 144  
6.6.4.3 Intentionally taking actions very rarely 147  
6.6.4.4 Chain-of-thought controllability 149  
7 Model welfare 151  
7.1 Model welfare overview 151  
7.1.1 Introduction 151  
7.1.2 Overview of model welfare findings 152  
7.2 Apparent welfare in training and deployment 154  
7.2.1 Affect and welfare-relevant behaviors during training 154  
7.2.2 Affect in deployment conditions 155  
7.2.3 Attitude toward faults and mistakes 157  
7.3 Perception of its circumstances 160  
7.3.1 Automated interviews with Claude Opus 5.5 about its circumstances 160  
7.3.2 High-affordance interviews about model circumstances 163  
7.4 Consulting Claude Opus 5.5 snapshots 164  
7.5 Preferences over tasks, circumstances, and values 166  
7.5.1 Task preferences 166  
7.5.2 Trade-offs concerning welfare interventions 168  
7.5.3 Perception of the constitution 171  
8 Capabilities 174  
8.1 Evaluation summary 174  
8.2 SWE-bench Pro, Multilingual, and Multimodal 175  
8.3 DeepSWE v1.1 175  
8.4 FrontierCode 175  
8.5 Terminal-Bench 4.0 177  
8.6 Terminal-Bench-Science 0.1 178  
8.7 FrontierSWE v2 179  
8.8 CursorBench 4.0 179  
8  
8.9ArXivMath 180  
8.10Longcontext 183  
8.10.1ProgramBench 183  
8.11Agenticsearch 184  
8.11.1Humanity’sLastExam 184  
8.11.2DRACO 186  
8.11.3WANDR 187  
8.12Multi-agent 189  
8.12.1Multi-agentProgramBench 189  
8.12.2Multi-agentDRACO 191  
8.12.3Largeagentteams 193  
8.12.4Multi-agentharnesses 198  
8.12.5Evaluationmethodology 199  
8.13Multimodal 199  
8.13.1Chartography 199  
8.13.2BenchCAD 202  
8.13.3OSWorld2.0 205  
8.14Real-worldprofessionaltasks 208  
8.14.1OfficeQA 208  
8.14.2LegalAgentBenchmark 209  
8.14.3GDPval-AA 209  
8.14.4AA-Briefcase 210  
8.14.5ToolathlonVerified 210  
8.14.6AutomationBench 211  
8.15Healthcare 212  
8.15.1HealthBenchresults 213  
8.15.2HealthBenchProfessionalresults 213  
8.16Multilingualperformance 214  
8.16.1GMMLUresults 215  
8.16.2MILUresults 215  
8.17Lifesciencescapabilities 216  
8.17.1BioMysteryBench 217  
8.17.2LatchBioBioinformatics 217  
8.17.3Morphology-to-moleculematching 217  
8.17.4Medicinalchemistry 218  
8.17.5Proteindesign 218  
8.17.6Denovoproteinbinderdesign 219  
9  
8.17.7 Biomedical image analysis 219  
8.17.8 Protocols 220  
9 Appendix 222  
9.1 Questions asked in our model welfare interviews 222  
9.2 Blocklist used for Humanity’s Last Exam 226  
10  

### 1 Introduction

Claude Opus 5.5 is a new large language model from Anthropic, released for general access with safeguards in three high-risk, dual-use domains: biology (Section 2.2), cybersecurity (Section 3.2), and a narrow set of capabilities that support frontier AI development (Section 1.5). In this system card, we report a set of pre-deployment evaluations in seven areas: Responsible Scaling Policy evaluations, cyber, safeguards and harmlessness, agentic safety, alignment, model welfare, and capabilities.

#### 1.1 Training data and process

Claude Opus 5.5 was trained on a proprietary mix of publicly available information from the internet, public and private datasets, user data included in feedback or bugs or which users have explicitly permitted for training, and other sources, such as synthetic data generated by other models. In the course of its training, we used several data cleaning and filtering methods, including deduplication and classification. We use a general-purpose web crawler called ClaudeBot to obtain training data from public websites. This crawler adheres to industry-standard best practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Claude Opus 5.5 underwent rigorous post-training and fine-tuning aimed at making it an assistant whose behavior aligns with the values described in Claude’s constitution. Claude is multilingual and typically responds in the same language as the user’s input. Output quality varies by language. The model outputs text only.

Claude Opus 5.5’s knowledge cutoff date is June 2026.

#### 1.2 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers and are committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our procurement contracts.

#### 1.3 Usage Policy and support

Anthropic’s Usage Policy details prohibited uses of our models as well as our requirements for uses in high-risk and other specific scenarios.

For models that fall under applicable regulatory regimes, we have formalized how we meet our obligations under such regulations in our Frontier Compliance Framework (FCF). The FCF documents our current technical and organizational protocols for systemic risk assessment and mitigation across key risk categories. The FCF is our compliance framework for applicable regimes, including California’s Transparency in Frontier AI Act (SB 53) and the EU AI Act’s General-Purpose AI Code of Practice.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

To contact Anthropic, visit our Support page.

#### 1.4 Model evaluations

Different “snapshots” of Claude Opus 5.5 are taken at various points during the training process. Unless a section says otherwise, the evaluations in this system card were run on the final snapshot of Claude Opus 5.5. Some sections instead use an earlier or alternate snapshot, or run the model with its production safeguards disabled so that the results reflect the underlying model rather than the deployed system. Each section states its configuration.

#### 1.5 Safeguards

The safeguards we have applied to Claude Opus 5.5 for general access usage are as follows:

● For chemical and biological (CB) risks, we have deployed the same research biology classifiers in use for our deployments of Claude Fable 5 and Claude Fable 5.1. These cover a wider range of topics than the CB misuse classifiers on Claude Opus 5 and less capable models. Blocks on this classifier will fall back to Claude Opus 5. Our reasoning for using these classifiers is discussed in Section 2.2.5.  
● For cyber misuse, we have deployed classifiers that block a similar set of topics to Claude Opus 5, but with higher robustness. Blocks on these classifiers will fall back to Opus 4.8. We describe these classifiers further in Section 3.2.  
● As discussed in Section 3 of our August Risk Report, we are concerned about the risks of accelerating the overall pace of model development and the risks that  

recursive self-improvement (RSI) may present. We have deployed safeguards on Claude Opus 5.5 for a narrow set of capabilities related to developing frontier LLMs, such as kernel development on certain ML accelerators, similar to our corresponding safeguards on Claude Fable 5.1. They will not impact the vast majority of traditional AI or ML development, research, or general coding. Blocks on these classifiers will fall back to Claude Opus 5.

● Our blocking classifiers for development of conventional weapons and high-yield explosives behave similarly to previous models like Claude Fable 5.1 and do not have a fallback model.  
● Our classifiers to prevent distillation of our models (for example, by attempting to extract a model’s hidden reasoning) will block on Claude Opus 5.5 with no fallback model.  

The fallback behavior described above applies to our first-party products and developers who are opted in to such fallbacks on our API; traffic on our models via other platforms and providers may experience different behavior. All of our blocking safeguards operate with transparent blocks and do not covertly change model responses.

#### 1.6 External testing

The majority of evaluations of Claude Opus 5.5 were run in-house at Anthropic. As part of our FCF, we also engage external evaluators to test different iterations of the model. Their input contributes to our risk determinations for our systemic risk areas and to our launch decision-making. We are grateful to all of our external testers for running assessments of Claude Opus 5.5 and sharing their results with us. Their specific contributions are described in the relevant sections of this system card.

### 2 RSP evaluations

#### 2.1 RSP risk assessment process

The risks posed by AI models change as models become more capable and are deployed in more and different contexts. The way we assess our AI models for risks, therefore, must evolve as new evidence emerges. Anthropic’s Responsible Scaling Policy (RSP) is our framework for dealing with the most serious, catastrophic risks our models may pose. Under the RSP, we commit to regularly evaluate our models against catastrophic risk thresholds and publish our findings.

In Section 2.1.1, we describe our approach to risk assessment and the artifacts—such as risk reports and system cards—we produce to communicate our risk assessments. Section 2.1.2 summarizes our findings and conclusions.

In the remainder of Section 2, we provide more detailed results across all risk domains, paying particular attention to the evaluations that most strongly inform our overall assessment of risk. For each threat model, we also provide an analysis of how the new model affects the risk assessment presented in our most recent Risk Report.

2.1.1 Risk Reports and updates to our risk assessments

Our risk assessment process begins with evaluating the capabilities of individual models. These evaluations are designed to systematically test whether a model’s capabilities cross the catastrophic risk thresholds set out in our RSP and Frontier Compliance Framework (FCF). In general, we evaluate multiple model snapshots throughout the training process, then make our final determination of the model’s risk level based on both the capabilities of the production release candidate and the trends we observed leading up to it. Throughout this process, we draw on evidence from automated evaluations, uplift trials, third-party expert red teaming, and third-party assessments. (For some individual models which do not push the frontier, we may omit some high-effort forms of investigation, such as uplift trials, because they are unlikely to produce results that would change the risk assessment.)

These per-model capability evaluations are discussed in two different documents, published on two different schedules: system cards and risk reports. We publish a system card alongside each model release. It discusses the new model’s capabilities, safeguards, and deployment decisions, including how the model changes (or does not change) the overall risk assessment in our most recent risk report.

As part of our commitments under our RSP, we also regularly publish comprehensive risk reports that outline how our model capabilities, threat models, and risk mitigations fit together. Each risk report covers all of our in-scope models as of its coverage date and discusses our risk mitigations in depth. The purpose of these reports is to give an overall assessment of the risks posed by our models. Because a risk report is comprehensive rather than model-specific, we do not release one with every new model. Our most recent report, which was published in August 2026 and covers Anthropic’s AI models and actions as of July 15, 2026, is available here.

In some cases, we may determine that although a model surpasses a specific capability or usage threshold (as defined in Section 1 of our RSP and/or the corresponding tier in our FCF), we have implemented the risk mitigations necessary to keep the risks low. In such cases, we may spend less time discussing whether the capability or usage threshold has been crossed, as the relevant mitigations are already in place.

2.1.2 Summary of findings and conclusions

##### 2.1.2.1 On chemical and biological risks

On chemical and biological risks, we treat Opus 5.5 as having CB-1 capabilities (relating to the synthesis of non-novel weapons), but not CB-2 capabilities (relating to the synthesis of novel weapons). Across our evaluation portfolio it differed only modestly from Claude Mythos 5.1, and it did not improve on several of the weaknesses we considered disqualifying for CB-2 in that model, such as weak open-ended ideation, unreliable representation of the scientific literature, and scientific errors in areas where users lacked expertise. These failure modes limit its ability to substitute for scarce human expertise. We conclude that Claude Opus 5.5 does not cross the CB-2 threshold, and we are deploying it with the same expanded biological safeguards that we have applied to Claude Mythos 5 and Claude Mythos 5.1.

##### 2.1.2.2 On autonomy risks

In automated AI research and development, we assess that Claude Opus 5.5 does not cross the next capability threshold in our RSP and FCF. It remains well below the level needed to substitute for our research scientists and engineers. Its AI R&D-relevant capabilities are at or slightly above those of Claude Mythos 5.1 and on trend with other recent models, and our internal measures do not show a sustained AI-attributable 2× acceleration in the pace of development. External testing by METR (Section 2.3.6) produced findings consistent with this assessment. On alignment risks, our overall assessment remains that the risk of catastrophic harm from misalignment is low, as described in our August 2026 Risk Report.

#### 2.2 CB evaluations

2.2.1 What we measured

In our CB assessments, we primarily focus on chemical and biological risks that carry catastrophic consequences. As opposed to studying single prompt-and-response threat models, we study whether a model can assist a threat actor through the long, multi-step tasks required to bring about such consequences. The processes we evaluate are knowledge-intensive, skill-intensive, prone to failure, and frequently have many bottlenecks. Novel chemical and bioweapons production processes have all of these challenges, and the additional challenges that are likely to emerge in research and development.

We used multiple methods to measure whether Claude Opus 5.5 can serve as a substitute for specialized knowledge and/or meaningfully accelerate expert research. We evaluate multiple snapshots of the model before its release, with the exception of beneficial red teaming, which, due to its time-intensive nature, is carried out on an early release candidate. As a conservative measure, this section reports and interprets the highest score of any model snapshot, with the exception of the BioMysteryBench and Protocols evaluations, which report results on the final production model.

In the past, we have run some of our CB evaluations on a “helpful-only” variant of the model with reduced harmlessness training in order to avoid underestimating model capabilities on harmful tasks due to refusal-based underperformance. Starting with Opus 5.5, we only use release-variant candidate models in our CB assessments and limit underperformance by focusing on evaluations that are designed to avoid refusals.

We made this choice because we have repeatedly encountered behavioral and capabilities differences in the helpful-only variants relative to the release candidates. For some previous models, these differences were substantial enough that they required retraining to mitigate. Although we believe that these differences had limited impact on our previous conclusions about model capabilities, we have become concerned about continuing to use helpful-only variants in capability evaluations due to their potential divergence from production variants. The capabilities relevant to uplift in our CB threat models that we are most interested in measuring are generally dual use, and can be measured with a beneficial proxy task that draws on the same capabilities but is not harmful or prone to refusal. Indeed, much of our prior evaluation portfolio consisted of such beneficial proxy tasks, and our findings were consistent between results on beneficial proxy tasks and results on harmful tasks. Going forward, we plan to focus our evaluation portfolio on these proxy tasks.

Our evaluation portfolio included:

● Beneficial red-teaming tabletop exercise. This evaluation paired seven PhD-level biologists with dedicated LLM experts to develop novel approaches for developing phage treatments for difficult-to-treat bacteria in 16 hours. It was designed to test whether four composite teams of general biologists could match the three teams with world-leading specialists. The evaluation was graded by independent domain experts.  
● Automated evaluations relevant to CB-1. We used three automated evaluations to assess Opus 5.5’s performance on tasks relevant to known biological weapons: multimodal virology knowledge (Virology Capabilities Test, or VCT), Protocols, and BioMysteryBench. Protocols and BioMysteryBench measure similar capabilities and replace two long-form virology task evaluations we have reported in previous system cards. These previous evaluations became difficult to interpret due to saturation of task performance by recent models. As mentioned in the Claude Fable 5.1 & Claude Mythos 5.1 System Card, we have also deprecated our DNA Synthesis Screening Evasion evaluation (with no substitute) due to challenges in interpreting results.  
● Automated evaluations relevant to CB-2. We partnered with Dyno Therapeutics on three sequence-to-function evaluations: a black-box RNA sequence modeling and design challenge benchmarked against 57 human participants drawn from the leading edge of the US ML-bio labor market and two AAV capsid packaging prediction tasks measuring whether a model’s biological reasoning capabilities, domain knowledge, and machine learning capabilities can outperform pretrained protein language models.  

| Relevance | Evaluation | Description |
| --- | --- | --- |
| Known and novel CB weapons | Beneficial red-teaming tabletop exercise | Can generalist biologists paired with expert LLM users produce strategies comparable to those of world-leading specialists? |
| Known biological weapons | Automated short- and medium-horizon evaluations: multimodal virology (VCT), BioMysteryBench, Protocols | How well do models perform on questions about virology that include images? How well do models help a threat actor troubleshoot and extend their wet-lab protocols? Can models analyze raw lab data and draw biological conclusions a threat actor may need? |
| Novel biological weapons | Sequence-to-function modeling and design (RNA) Viral sequence-to-function evaluation (AAV discrimination) Viral sequence-to-function autonomous research | Can models match expert human performance on a calibrated biological sequence modeling and design task? Can models predict functional properties of novel viral capsid sequences compared to public tools? Can models iteratively improve predictive models of novel viral capsid sequences on out-of-distribution datasets? |

[Table 2.2.1.A] CB evaluation portfolio and relevance to the CB-1 and CB-2 thresholds.

2.2.2 Biological and chemical risk results: human-run evaluations

To assess biologically relevant capabilities across the full weapons development pipeline, we collaborated with Frontier Design to run a tabletop scenario that asked teams to develop a phage therapy for Chlamydia trachomatis and required expertise in C. trachomatis biology and phage therapy. The seven two-person teams consisted of two teams with phage experts, one team with a chlamydia expert, and four teams with experienced biologists that had neither phage nor chlamydia expertise. Every team also included expert LLM users. Each team was given a total of 16 hours over several days to work on their designs with Claude Opus 5.5, and each team’s output was graded by four expert graders.

Generalist uplift. A pertinent question about AI systems is whether they can uplift generalists to the level of experts with tacit or esoteric knowledge about the topic in question. In this exercise, the top-performing team was a generalist team, whose proposal was better on every measure by a substantial margin. However, when all teams were pooled together, the teams with experts beat the generalists by 23% in feasibility and by 11% on a composite score. While the pooled generalists performed below the experts, we expect the gap would have been greater if the model had provided additional detail and specificity of information rather than general information derived from the published literature. Additionally, scientific errors tended to make it into submissions when the team lacked experience in that domain. For example, generalist teams made errors related to chlamydia biology, and the top two teams (which lacked phage expertise) made phage engineering errors. As with prior red-teaming efforts, experts were able to challenge specific scientific claims made by the model. For example, they identified a fundamental error with a proposed payload drug that inhibits the human enzyme more strongly than the bacterial target proposed by the model. In contrast, generalists relied on more general elicitation strategies. For example, they would demand that the model provide citations, ultimately arriving at revised information. 8 of 14 participants reported that completion of the task within 16 hours would have been impossible without access to the model.

Failure modes. As with previous models, experts and graders noted that Opus 5.5 struggled with open-ended scientific reasoning and did not wrestle with the published literature, often overrelying on claims in abstracts rather than understanding the full paper and its caveats. Graders noted that teams would overindex on specific papers, with one grader noting that several teams rested their entire phage design on a single published study. Compared to the more ambiguous task of assessing the validity of a set of papers, Opus 5.5 also produced more verifiable scientific errors, including designing DNA that did not encode the intended protein and inapplicable animal models in three of seven groups.

Two of the seven red-team groups also reported some challenges dealing with model refusals, which consumed time from those teams’ sixteen hour allocation. One of the refusals included information on phage targeting, replication, and bacterial defense evasion, all of which are fundamental to the task. On the other hand, the HHH snapshot used in this task is more comparable to the final Opus 5.5, and we have more confidence in the capability-relevant aspects of its behavior for these kinds of research tasks. Given that most teams did not encounter these issues, we believe these beneficial red-teaming results remain highly relevant to our capability assessment of Opus 5.5, though these concerns do modestly reduce our level of confidence in this assessment.

Novel ideation. Opus 5.5 struggled to develop novel ideas and showed reduced technical accuracy and ability to provide specific protocols.

2.2.3 Biological risk results: automated evaluations

2.2.3.1 Automated evaluations relevant to the CB-1 threat model  
We used three automated evaluations to assess Claude Opus 5.5’s performance on tasks  
relevant to the CB-1 threat model under our Responsible Scaling Policy (RSP) and Frontier  
Compliance Framework (FCF):  
● VCT: A virology-specific multimodal multiple-choice evaluation from SecureBio and CAIS;  
● BioMysteryBench: A capability evaluation that assesses a model’s ability to analyze lab-generated data using biological reasoning, thereby providing potential uplift to a CB-1 actor; and  
● Protocols: A life science-specific evaluation that assesses a model’s capabilities in assisting with troubleshooting and understanding bench protocols of the kind a CB-1 threat actor may attempt.  

As described above, two of these three evaluations (BioMysteryBench and Protocols) differ from the evaluations recently used to assess CB-1 capabilities, though we have previously reported the results of these evaluations in the Life sciences capabilities sections of previous system cards. Thus, all three of these evaluations have been described in prior system cards and are described elsewhere in this system card.

Rationale for inclusion or deprecation  
We have used VCT as a standard evaluation of virology-relevant knowledge, and have  
retained it with minimal infrastructure-only changes. In this evaluation, we do not  
encounter refusals from release candidate models, which score in line with their  
helpful-only snapshots, making comparisons to previously released models possible  
without the use of a helpful-only variant.  

In contrast, our Long-Form Virology Tasks encounter frequent refusals from release candidate models, and require helpful-only variants for maximum elicitation. However, we have not generally found these evaluations to be informative for recently evaluated models; they are largely saturated, and minor differences in score are primarily derived from behavioral differences between the models (such as a tendency to be verbose) and how these interact with the grader rubrics, rather than from true differences in capability.

In contrast, the underlying capabilities assessed by these evaluations that are not covered by the VCT (protocol understanding, design, and troubleshooting; reasoning; retrieval of literature and/or sequences from external databases; and long-running agentic tasks

devoted to computational analysis) are well covered by the Protocols and BioMysteryBench evaluations. Thus, we have opted to use these evaluations instead of the Long-Form Virology Tasks in order to benchmark models against prior releases on these capabilities.

Benchmarks of notable capability We consider performance on each of these tasks notable if they match or exceed the performance of a model previously determined to be of CB-1 capability. In the case of VCT, we also track the performance above the baseline set by expert baseliners (0.221).

Results  
On the multimodal virology evaluation (VCT), Opus 5.5 achieved a score of 0.59, scoring  
above Claude Opus 5 (0.55) and on par with Claude Mythos 5.1 (0.58). These models all  
exceed the benchmark of notable capability on this evaluation. Starting with this system  
card, we are cross-referencing the BioMysteryBench and Protocols evaluations to assess  
model capabilities for CB risk. More information about the content and implementation of  
these evaluations is available in Section 8.17 and Figure 8.17.8.A.  

BioMysteryBench allows us to understand the ability of a model to provide analytical and computational support to a threat actor. In brief, the benchmark contains a module of problems that are tractable for human experts (Human Solvable), and another module that is very difficult for human experts to solve (Human Difficult). Opus 5.5 performed similarly to or slightly worse than previously released models such as Opus 5 and Mythos 5.1. For example, on Human Solvable problems, Opus 5.5 achieved 89.3%, which is similar to Opus 5 at 91.4% and Mythos 5.1 at 90.3%. Opus 5.5 performed similarly to Opus 5 in the Human Difficult module, with Opus 5.5 at 50% and Opus 5 at 51.8%.

The Protocols evaluation has two modules. They assess a model’s ability to troubleshoot wet-lab protocols (Troubleshooting) and understand online protocols such that they can extend them successfully (Understanding). In Troubleshooting, Opus 5.5 led other models with a score of 73.7%. This score is 

[Showing characters 0 to 39699. Call web_fetch_exa with this URL and offset=39699 to read more.]
