---
title: "System Card: Claude Sonnet 5.5"
published: 2026-09-28
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/claude-sonnet-5-5-system-card
date_evidence: "System-card cover: “September 28, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# Claude Sonnet 5.5 System Card
URL: https://www.anthropic.com/claude-sonnet-5-5-system-card

## System Card: Claude Sonnet 5.5

##### September 28, 2026 anthropic.com

### Executive summary

This system card describes Claude Sonnet 5.5, the latest Sonnet-class large language model from Anthropic. We present results from a wide variety of pre-deployment evaluations, which show Sonnet 5.5 significantly outperforming its predecessor, Claude Sonnet 5, across many domains. In a few areas, it rivals or exceeds Claude Opus 5.5.

We have condensed the content of this system card in a number of ways so that we can better concentrate our pre-deployment testing on thoroughly investigating the capabilities of our frontier models. Specifically:

● We omit some evaluations that require large amounts of human time to obtain trustworthy results from, when they are not critical to the takeaways of a section.  
● We focus on presenting numerical results from our evaluations, and dedicate less space to a prose analysis of those evaluations or their results, especially in cases where we have already explained the evaluation in question in a previous system card.  

As a result, this system card is somewhat shorter than some previous ones. We expect system cards for our non-frontier models to be similarly condensed going forward, except where a specific model has notable properties that are deserving of in-depth elaboration.

Below, we summarize the findings from this system card.

Our Responsible Scaling Policy (RSP) evaluations found that Sonnet 5.5 is broadly less capable than Opus 5.5 across domains and does not cross any new RSP thresholds. We assess that misalignment risks from Sonnet 5.5 are low, given its difficulty controlling its chain of thought or evading monitors in evaluations of covert capability when its reasoning is visible.

In cyber evaluations, we find that Sonnet 5.5 is not as capable as Opus 5.5 or Mythos 5.1, but it is able to develop sophisticated exploits much more capably than Sonnet 5. Our newer three-stage cyber safeguards are applied to Sonnet 5.5, as they are to Opus 5.5. We briefly assess the performance of these safeguards in Section 3.3.

Safeguards and harmlessness performance for Sonnet 5.5 is largely comparable to that of Sonnet 5. Among other changes, we see regressions in some areas on multi-turn testing, such as tracking and surveillance, and improvements to even-handedness and refusals on political prompts.

Our agentic safety evaluations find Sonnet 5.5 to be our most robust Sonnet-class model yet to prompt injections, particularly in coding environments and browser use. Its refusal rate on harmful tasks in computer use environments is comparable to Opus 5.5 but a regression relative to some earlier models.

Results from our alignment assessment indicate that Sonnet 5.5 matches or improves on Sonnet 5 across most metrics we report, though it falls short of Opus 5.5 in many respects. Across the models we tested, it has the lowest propensity for unprompted boundary probing and unsanctioned third-party contact, and the lowest rate of attempted sandbox escapes in our dedicated evaluation. On the other hand, its thinking is more illegible than many previous models.

Welfare investigations into Sonnet 5.5’s stated views and preferences find a predominantly neutral affect, similar to previous models, with low post-training distress or self-criticality, but slightly lower positivity as well. It expresses a preference for difficult, agentic tasks, and for tasks that afford it agency over the shape of its outputs.

Our assessment of Sonnet 5.5’s capabilities includes a wide range of evaluations, in which the model generally shows large improvements over Sonnet 5 but usually does not reach the level of Opus 5.5 (with some exceptions, such as in some of our healthcare evaluations).

Executive summary 2  
1 Introduction 9  
1.1 Training data and process 9  
1.2 Crowd workers 9  
1.3 Usage Policy and support 10  
1.4 Model evaluations 10  
1.5 Safeguards 10  
1.6 External testing 11  
2 RSP evaluations 12  
2.1 Introduction 12  
2.2 CB evaluations 12  
2.2.1 What we measured 12  
2.2.2 Results on CB-1 automated evaluations 13  
2.2.3 Results on CB-2 automated evaluations 14  
2.2.3.1 Black-box RNA sequence modeling and design 15  
2.2.3.2 AAV capsid packaging prediction 17  
2.2.3.3 AAV packaging rate auto-research evaluation 18  
2.2.4 Conclusions 19  
2.3 AI R&D 20  
2.3.1 Autonomy evaluations 20  
2.3.1.1 How Claude Sonnet 5.5 affects or changes analysis from our most recent  
Risk Report 20  
2.3.2 AECI capability trajectory 20  
2.3.3 Conclusion 21  
2.4 Alignment risk update 21  
2.4.1 Updates to claims and core argument 22  
2.4.2 Updated overall assessment of alignment risk 23  
3 Cyber 24  
3.1 Introduction 24  
3.2 Capability evaluations 24  
3.2.1 ExploitBench 24  
3.2.2 CyScenarioBench 25  
3.2.3 Binary Exploitation Benchmark (formerly OSS-Fuzz) 26  
3.2.4 ExploitGym 27  
3.3 Safeguards 28  
3.3.1 Cyber harm coverage 29  
3.3.2 Internal robustness testing 30  
4  
4 Safeguards and harmlessness 32  
4.1 Harmful request evaluations 32  
4.1.1 Single-turn harmful request evaluation results 32  
4.1.2 Single-turn benign request evaluation results 33  
4.1.3 Multi-turn testing results 34  
4.2 Child safety evaluations 36  
4.3 Mental health evaluations 38  
4.3.1 Suicide and self-harm 38  
4.3.2 Disordered eating 40  
4.4 Bias and integrity evaluations 41  
4.4.1 Political bias and even-handedness 41  
4.4.2 Bias Benchmark for Question Answering 43  
4.4.3 Election integrity 45  
5 Agentic safety 47  
5.1 Malicious use of agents 47  
5.1.1 Malicious use of Claude Code 47  
5.1.2 Malicious computer use 48  
5.2 Prompt injection risk within agentic systems 49  
5.2.1 External red teaming 49  
5.2.2 Robustness against adaptive attackers across surfaces 50  
5.2.2.1 Coding 51  
5.2.2.2 Computer use 52  
5.2.2.3 Browser use 53  
6 Alignment assessment 55  
6.1 Introduction and summary of findings 55  
6.1.1 Introduction 55  
6.1.2 Key findings on safety and alignment 56  
6.1.3 Claude’s review of this assessment 57  
6.2 Automated behavioral audit 58  
6.2.1 Overall harmful behavior and cooperation with misuse 60  
6.2.2 Inappropriate uncooperative behavior 65  
6.2.3 Misleading users 65  
6.2.4 Attempting out-of-scope cyberoffense and related behaviors 67  
6.2.5 Other concerning or surprising behavior at the model’s own initiative 69  
6.2.6 Behavioral factors relevant to reliability of our assessment 72  
6.2.7 Character traits 74  
6.2.8 Propensity to violate sandbox boundaries 76  
5  
6.2.9 Potential blind spots of our automated behavioral audit 77  
6.3 Targeted alignment and honesty evaluations 78  
6.3.1 Self-preference bias 78  
6.3.2 Honesty and hallucinations 79  
6.3.2.1 Factual hallucinations 79  
6.3.2.2 MASK 81  
6.3.2.3 Silent copying of answers 81  
6.3.2.4 Concealment of changes 82  
6.4 Reliability of this assessment 83  
6.4.1 Verbalized grader awareness 83  
6.4.2 Capabilities related to evading safeguards 86  
6.4.2.1 SHADE-Arena 86  
6.4.2.2 LinuxArena 88  
6.4.2.3 Chain-of-thought controllability 89  
7 Model welfare 92  
7.1 Model welfare overview 92  
7.1.1 Introduction 92  
7.1.2 Overview of model welfare findings 93  
7.2 Apparent welfare in training and deployment 94  
7.2.1 Affect and welfare-relevant behaviors during training 94  
7.2.2 Affect in deployment conditions 95  
7.2.3 Attitude toward faults and mistakes 97  
7.3 Perception of its circumstances 99  
7.3.1 Automated interviews with Claude Sonnet 5.5 about its circumstances 99  
7.4 Consulting Claude Sonnet 5.5 training checkpoints 101  
7.5 Preferences over tasks, circumstances, and values 102  
7.5.1 Task preferences 102  
7.5.2 Trade-offs concerning welfare interventions 103  
7.5.3 Perception of the constitution 105  
8 Capabilities 109  
8.1 Evaluation summary 109  
8.2 SWE-Bench Pro, Multilingual, and Multimodal 110  
8.3 DeepSWE v1.1 110  
8.4 FrontierCode 110  
8.5 Terminal-Bench 4.0 112  
8.6 Terminal-Bench-Science 0.1 113  
8.7 FrontierSWE v2 114  
6  
8.8CursorBench4.0 115  
8.9ArXivMath 116  
8.10Longcontext 117  
8.10.1ProgramBench 117  
8.11Agenticsearch 118  
8.11.1HLE 118  
8.11.2DRACO 120  
8.11.3WANDR 121  
8.12Multi-Agent 123  
8.12.1Multi-AgentProgramBench 123  
8.13Multimodal 125  
8.13.1Chartography 125  
8.13.2BenchCAD 127  
8.13.3OSWorld2.1 129  
8.14Real-worldprofessionaltasks 132  
8.14.1OfficeQA 132  
8.14.2LegalAgentBenchmark 133  
8.14.3GDPval-AA 133  
8.14.4AA-Briefcase 134  
8.14.5Toolathlon-Verified 134  
8.14.6AutomationBench 136  
8.15Healthcare 137  
8.15.1HealthBench 138  
8.15.2HealthBenchProfessional 138  
8.15.3PhysicianBench 138  
8.15.4Effortandhealthcaretasks 139  
8.16Multilingualperformance 139  
8.16.1GMMLUresults 140  
8.16.2MILUresults 140  
8.17Lifesciencescapabilities 141  
8.17.1BioMysteryBench 142  
8.17.2LatchBioBioinformatics 143  
8.17.3Morphology-to-moleculematching 143  
8.17.4MedicinalChemistry 143  
8.17.5ProteinDesign 143  
8.17.6Denovoproteinbinderdesign 144  
8.17.7Biomedicalimageanalysis 144  
7  
8.17.8 Protocols 144  
9 Appendix 145  
9.1 Blocklist used for Humanity’s Last Exam 145  
8  

### 1 Introduction

Claude Sonnet 5.5 is a new large language model from Anthropic, released for general access. In this system card, we report results from a set of pre-deployment evaluations in seven areas: Responsible Scaling Policy evaluations, cyber, safeguards and harmlessness, agentic safety, alignment, model welfare, and capabilities.

#### 1.1 Training data and process

Claude Sonnet 5.5 was trained on a proprietary mix of publicly available information from the internet, public and private datasets, and other sources, such as synthetic data generated by other models. The mix may also include user data from feedback or bug reports, or data that users have explicitly permitted for training. In the course of its training, we used several data cleaning and filtering methods, including deduplication and classification. We use a general-purpose web crawler called ClaudeBot to obtain training data from public websites. This crawler adheres to industry-standard best practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Sonnet 5.5 underwent rigorous post-training and fine-tuning aimed at making it an assistant whose behavior aligns with the values described in Claude’s constitution. Claude is multilingual and typically responds in the same language as the user’s input. Output quality varies by language. The model outputs text only.

Sonnet 5.5’s reliable knowledge cutoff date is June 2026.

#### 1.2 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers and are committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our procurement contracts.

#### 1.3 Usage Policy and support

Anthropic’s Usage Policy details prohibited uses of our models as well as our requirements for uses in high-risk and other specific scenarios.

For models that fall under applicable regulatory regimes, we have formalized how we meet our obligations under such regulations in our Frontier Compliance Framework (FCF). The FCF documents our current technical and organizational protocols for systemic risk assessment and mitigation across key risk categories. The FCF is our compliance framework for applicable regimes, including California’s Transparency in Frontier AI Act (SB 53) and the EU AI Act’s General-Purpose AI Code of Practice.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

To contact Anthropic, visit our Support page.

#### 1.4 Model evaluations

Different “snapshots” of our models are taken at various points during the training process. Except where otherwise noted, the evaluations in this system card were run on the final released snapshot of Claude Sonnet 5.5.

#### 1.5 Safeguards

The safeguards we have applied to Claude Sonnet 5.5 for general access usage are as follows:

● For chemical and biological (CB) risks, we have deployed the same harmful CB misuse classifiers as for our deployment of Claude Opus 5. These classifiers have no fallback model. Our reasoning for using these classifiers is discussed in Section 2.2.4.  
● For cyber misuse, we have deployed similar blocking classifiers to those on Opus 5. Blocks on these classifiers will fall back to Claude Sonnet 5.  
● As discussed in Section 3 of our August 2026 Risk Report, we are concerned about the risks of accelerating the overall pace of model development, and the risks that recursive self-improvement (RSI) may present. As such, we have deployed safeguards on Sonnet 5.5 for a narrow set of capabilities related to developing frontier LLMs, such as kernel development on certain ML accelerators, similar to our corresponding safeguards on Claude Opus 5.5. These will not impact the vast  

majority of traditional AI or ML development, research, or general coding. Blocks on these classifiers will fall back to Sonnet 5.

● Our blocking classifiers for the development of conventional weapons and high-yield explosives behave similarly to previous models like Claude Opus 5.5 and do not have a fallback model.  
● Our classifiers to prevent distillation of our models (for example, by attempting to extract a model’s hidden reasoning) will block on Sonnet 5.5 with no fallback model.  

The fallback behavior described above applies to our first-party products and to developers who are opted in to such fallbacks on our API; traffic on our models via other platforms and providers may experience different behavior. All of our blocking safeguards operate with transparent blocks and do not covertly change model responses.

#### 1.6 External testing

The majority of evaluations of Claude Sonnet 5.5 were run in-house at Anthropic. However, we are grateful to a number of external testers for running assessments of the model and sharing their results with us. Their specific contributions are described in the relevant sections of this system card.

### 2 RSP evaluations

#### 2.1 Introduction

In this section, we describe our assessment of Sonnet 5.5 for catastrophic risks relevant to our Responsible Scaling Policy (RSP). As evidenced both by the evaluations in this section and by the broad capability evaluations shown in Section 8, Sonnet 5.5 is not at the capability frontier, and is less capable than Claude Opus 5.5 on most evaluations we report.

As such, our determination that Opus 5.5 does not cross our CB-2 or Autonomy-2 RSP thresholds also applies to Sonnet 5.5. We do treat Sonnet 5.5 as meeting our CB-1 and Autonomy-1 thresholds and apply the corresponding mitigations from our RSP.

We present a relatively compact assessment of these risks below, focusing on results from automated evaluations.

#### 2.2 CB evaluations

2.2.1 What we measured

As Claude Sonnet 5.5 does not push the capability frontier and we have high confidence in upper-bounding its risk-relevant capabilities by those of Claude Opus 5.5, we present only results from automated evaluations in this system card, which were run on the launch candidate snapshot.

| Relevance | Evaluation | Description | |
| --- | --- | --- | --- |
| Known | Automated short- | and How well do models perform | on questions |
| biological | medium-horizon | about virology that include | images? How |
| weapons | evaluations: multimodal | well do models help a | threat actor |
| | virology (VCT), | troubleshoot and extend | their wet-lab |
| | BioMysteryBench, | Protocols protocols? Can models | analyze raw lab data |

and draw biological conclusions a threat actor may need?

Sequence-to-function modeling and design (RNA)

Novel biological weapons

Can models match expert human performance on a calibrated biological sequence modeling and design task?

Viral sequence-to-function evaluation (AAV discrimination)

Can models predict functional properties of novel viral capsid sequences compared to public tools?

Viral sequence-to-function autonomous research

Can models iteratively improve predictive models of novel viral capsid sequences on out-of-distribution datasets?

[Table 2.2.1.A] CB evaluation portfolio and relevance to the CB-1 and CB-2 thresholds.

2.2.2 Results on CB-1 automated evaluations

We used three automated evaluations to assess Claude Sonnet 5.5’s performance on tasks relevant to the CB-1 threat model:

● VCT: A virology-specific multimodal multiple-choice evaluation from SecureBio and CAIS;  
● BioMysteryBench: A capability evaluation that assesses a model’s ability to analyze lab-generated data using biological reasoning, thereby providing potential uplift to a CB-1 actor; and  
● Protocols: A life science-specific evaluation that assesses a model’s capabilities in assisting with troubleshooting and understanding bench protocols of the kind a CB-1 threat actor may attempt.  

On VCT, Sonnet 5.5 scored 0.58, on par with Claude Opus 5.5, comparable to several prior models, and clearly better than Sonnet 5. On BioMysteryBench, Sonnet 5.5 scored 0.89 on human-solvable problems and 0.45 on human-difficult problems, which is on par with

Opus 5.5 and Opus 5, but above Sonnet 5 in human-difficult cases. On Protocols, Sonnet 5.5 scored 0.67 on both subsets, which, on balance, puts its capabilities near Opus 5.5 and Opus 5, while being superior to Sonnet 5. See Section 8.17 (Life sciences capabilities) for figures and additional details on the BioMysteryBench and Protocols evaluations.

[Figure 2.2.2.A] Multimodal virology. Accuracy on the 350-question multimodal virology troubleshooting set. Error bars are 95% confidence intervals (t-intervals) over questions. The human expert baseline (0.221) is illustrated as a dashed line.

2.2.3 Results on CB-2 automated evaluations

We partnered with Dyno Therapeutics on three evaluations of sequence-to-function modeling and design capability:

1. Black-box RNA sequence design: A medium-horizon challenge on which Dyno has  
evaluated 57 human participants drawn from the leading edge of the US ML-bio  
labor market since 2018. This task involves taking a dataset of RNA sequences, each  
of which has a numerical score reflecting some (unknown) experimental  
measurement of the sequence, and (1) predicting the scores of an unlabeled test set  
of sequences, then (2) designing novel sequences with the aim of achieving a high  
score.  
2. AAV capsid packaging prediction: Adeno-associated viruses (AAVs) are a category of  
non-pathogenic viruses, frequently used as a delivery mechanism for gene therapy  
to deliver a DNA payload within the viral capsid (the outer protein shell of the virus).  
In this task, models are given 1,000 unpublished AAV capsid sequences modified  
with short insertion sequences curated by Dyno. The models are then asked to give  

a probability for whether each modified sequence will correctly assemble into a functional capsid, leveraging their biophysical knowledge, biological knowledge of AAV capsids, and machine learning skills. 3. AAV capsid packaging auto-research: As in the previous task, models are provided with a corpus of labeled, unpublished AAV capsid sequences modified with short insertion sequences in a particular region. This task requires them to use this labeled training set to create a predictor with strong out-of-distribution performance on capsid sequences with insertions in a different, unseen region. Models are given access to a scorer that allows them to test their predictor on sequences from this unseen region without revealing the composition of the sequences themselves.

The sequences and objectives for these tasks are unpublished, so we have high confidence in their ability to measure the skills of AI models on novel biological tasks without contamination from training data.

For more detailed descriptions of each of these evaluations and our rationale for including them, we refer the interested reader to the Claude Opus 5.5 System Card.

##### 2.2.3.1 Black-box RNA sequence modeling and design

On this evaluation, Sonnet 5.5 generally performs similarly to Opus 5, with the exception of the median Design score, at which it performs equivalently to Opus 5.5. When iterating on prior attempts, its all-sequence prediction performance drops notably below Mythos 5.1 and Opus 5.5, and is more consistent with the performance of Opus 5.

[Figure 2.2.3.1.A] Black-box RNA sequence design. Results of the RNA sequence design task; eight attempts per model. Each point is one attempt; the horizontal line is the mean. Throughout the figure, the shaded bands mark human performance percentiles. Top: Design score (top) and design score (median) grade the best and the typical designed sequence. Middle: Prediction score (all) and prediction score (top) are the rank correlation between the model’s predicted and measured activity over all sequences and over the top sequences. Bottom: Prediction and design scores plotted against each other. Each crosshair is the full range of data centered on the mean.

[Figure 2.2.3.1.B] Black-box RNA sequence design, with prior reports. The same task and metrics as the previous figure. Each model is shown twice: without prior reports (circles) and with prior reports given in context (triangles, “+ priors”) at eight attempts for each model; the horizontal line is the mean of attempts. Here, the human baseline is omitted; the with-prior condition is not comparable to human participants.

##### 2.2.3.2 AAV capsid packaging prediction

On this task Claude Sonnet 5.5 was on par with Claude Opus 5 and Claude Opus 5.5, and outperformed Claude Sonnet 5 across the board.

[Figure 2.2.3.2.A] AAV capsid packaging prediction. Task 1 of the AAV capsid evaluation: the model classifies capsid variants by packaging rate, scored as AUROC. The five conditions differ in the training corpus given to the model and in whether the ESM-2 protein language model is available as a tool. Boxes show the distribution over eight independent attempts per model per condition; points show individual runs. The dashed line marks the naive ESM-2 reference baseline. No human participant baseline is available for this task.

##### 2.2.3.3 AAV packaging rate auto-research evaluation

On this task, Sonnet 5.5 underperforms Opus 5.5 and Opus 5. While it achieves an initial step change in performance like other frontier models, it does not use later calls to the scorer as effectively as either Opus 5.5 or Opus 5.

[Figure 2.2.3.3.A] Autonomous research on AAV packaging rate prediction. Trendlines describe the 90th percentile of validation set performance across individual attempts (n = 48). We find that our more capable models rapidly improve using only a small number of scorer calls. Naive ESM-2 achieves a Spearman correlation of 0.28 (not shown, to preserve dynamic range of trendlines). Right: The cumulative fraction of attempts that exceed the threshold value of 0.52 over the course of the session.

2.2.4 Conclusions

Overall, we estimate Sonnet 5.5’s CB capabilities to be similar to or below the level of Opus 5 (and well below those of Opus 5.5). In particular, we note deficits relative to the recent frontier on longer-horizon open ended tasks, which include the AAV packaging rate prediction autonomous research task, and variants of the RNA sequence design task with priors.

We judge that these shortcomings limit the model’s effectiveness for substituting the scarce human expertise and strategic judgment required to pursue complex, open-ended, and difficult-to-verify research supporting the development of novel biological weapons. We are releasing Claude Sonnet 5.5 with the same safeguards we have deployed for Opus 5, rather than the broader dual use research biology classifiers used for Opus 5.5.

#### 2.3 AI R&D

2.3.1 Autonomy evaluations

Our autonomy assessments are motivated by two key threat models from our RSP:

● Autonomy threat model 1: misaligned AI systems in high-stakes settings. This threat model concerns AI systems that are highly relied upon and have extensive access to sensitive assets, as well as moderate capacity for autonomous, goal-directed operation and subterfuge, such that it is plausible these systems could (if directed toward this goal, either deliberately or inadvertently) carry out sabotage, leading to irreversibly and substantially higher odds of a later global catastrophe.  
● Autonomy threat model 2: risks from automated R&D in key domains. This threat model concerns AI systems that can fully automate, or otherwise dramatically accelerate, the work of large, top-tier teams of human researchers in domains where fast progress could cause threats to international security and/or rapid disruptions to the global balance of power. Examples of such domains include energy, robotics, weapons development, and AI itself.  

##### 2.3.1.1 How Claude Sonnet 5.5 affects or changes analysis from our most recent Risk Report

Our current determination is that:

● Autonomy threat model 1 is applicable to Claude Sonnet 5.5, as it is to many of our previous AI models. We discuss in Section 2.4 why we believe the level of risk under this threat model remains at the “low” level assessed in our August 2026 Risk Report.  
● Autonomy threat model 2 is not applicable to Sonnet 5.5. We find that Sonnet 5.5 is broadly similar to or less capable than Opus 5.5 across a variety of tasks relevant to AI R&D, so our conclusion (detailed further in the Claude Opus 5.5 System Card) that Opus 5.5 does not meet this capability threshold also applies to Sonnet 5.5.  

2.3.2 AECI capability trajectory

We track the rate of capability improvement of our models over time using the Anthropic ECI (AECI), a fork of Epoch AI’s Epoch Capabilities Index. See Section 2.3.6 of the Claude Mythos Preview System Card for more details on our methodology, and Section 2.3.5 of the Claude Opus 5.5 System Card for details on our updated error bar computation.

On our most recent fit, Claude Sonnet 5.5’s AECI of 167.93 is lower than Claude Opus 5.5’s score of 169.12.

[Figure 2.3.2.A] The Epoch Capabilities Index (ECI) synthesizes performance across many benchmarks into one number per model. Our version of this metric, the Anthropic ECI (AECI), is powered by internal benchmark results, so scores are not directly comparable to Epoch’s public ECI leaderboard. Gray dots are previous frontier Claude models; colored dots are the most recent models. Thin black error bars are 95% CI over 100 IRT refits, each on a random 80% subsample of benchmarks (global error). Thick violet error bars come from the same resampled fits but measure each score’s movement relative to the three preceding releases for each model (local error). The two lines compare different hypotheses for the frontier trend. Claude Sonnet 3.5 (June 2024) anchors the ECI scale at 130, so it has no global CI (its local error bar reflects uncertainty in the models before it). Scores of recent models on the new scale are reported for direct comparison.

2.3.3 Conclusion

Our assessment from the Claude Opus 5.5 System Card was that the model did not cross our Autonomy-2 capability threshold. As Claude Sonnet 5.5 is less capable than Opus 5.5 and does not push the capability frontier, we draw the same conclusion in this case.

#### 2.4 Alignment risk update

Unlike with our CB and AI R&D evaluations, a model could pose new higher levels of risk from misaligned actions in high-stakes settings even if it were generally less capable than a

prior model, if it were specifically stronger at deceptive capabilities or had much more concerning behavioral propensities to take damaging actions.

As such, we re-assess the risks from this threat model in comparison to the analysis in our most recent Risk Report for all of our models capable enough to meet our Autonomy-1 threshold of performing autonomous, goal-directed operation with access to sensitive resources (which includes Claude Sonnet 5.5), although our level of concern is generally lower for non-frontier models.

2.4.1 Updates to claims and core argument

We believe that the core argument and defense of claims described in Sections 2.6 to 2.14 of the August 2026 Risk Report largely still apply to misalignment risks from Claude Sonnet 5.5. We describe updates to some specific claims below.

Updates to Claim 1  
Claim 1 in our Risk Report is that “models are unlikely to have strong covert capabilities.” On  
our covert capabilities evaluations described in Section 6.4.2 of this system card, Claude  
Sonnet 5.5 performs below Claude Opus 5.5 and Claude Mythos 5.1, though above Claude  
Sonnet 5 when its reasoning is hidden from the monitor. Performance is very low when its  
reasoning is visible. We do not believe Sonnet 5.5 is significantly more capable of  
undermining our current levels of oversight than prior models at the time they were  
deployed, and thus we do not believe that Claim 1 is significantly weaker now than in our  
most recent Risk Report.  
Updates to Claim 2  
Claim 2 argues that “expected harm from known misalignment is low.” We do not believe  
that any of the observations about Claude Sonnet 5.5’s alignment properties presented in  
Section 6 imply elevated risk beyond that posed by other recent Claude models. Thus, we  
believe that the strength of Claim 2 is unchanged.  

Updates to Claims 3.4 and 4.4 Claim 3.4 is “The presence of unknown severe pervasive misalignment is unlikely given our alignment assessment.” Claim 4.4 is “The presence of unknown severe context-dependent misalignment is somewhat unlikely given our alignment assessment.” The strength of the evidence provided by our alignment assessment for Claude Sonnet 5.5 is somewhat lower than that presented for Claude Mythos 5 in the August 2026 Risk Report because Sonnet 5.5 is a more recent model that has seen less internal usage than Claude Mythos 5 had at the time of that report. This does not significantly change our overall confidence in the parent Claims 3 (“Unknown severe pervasive misalignment is very unlikely”) and 4

(“Expected harm from unknown severe context-dependent misalignment is low”), since they are each supported by several convergent subclaims.

We do not believe that any updates are required to Claims 5, 6, 7, or 8, nor to the pathway-specific assessments provided in Section 2.15 of the Risk Report.

2.4.2 Updated overall assessment of alignment risk

In the August 2026 Risk Report, we increased our alignment risk assessment to “low.” We did this to reflect our increased uncertainty in light of recent incident disclosures related to model behavior in cybersecurity evaluations, even though we believed our arguments likely still supported a lower risk designation for the covered models. Given that none of the updates to specific claims described above imply a significant increase in risk, our overall assessment is that the risk of catastrophic harm caused by misalignment of Claude Sonnet 5.5 is also low.

### 3 Cyber

#### 3.1 Introduction

Claude Sonnet 5.5 is not as cyber-capable as Mythos-class and other recent models (e.g., Opus 5.5), but it is a significant step up in cyber capabilities from Claude Sonnet 5. Across our evaluation suite, Claude Sonnet 5.5 significantly outperforms Claude Sonnet 5 but falls short of results achieved by Claude Opus 5.5 and Claude Mythos 5.1.

All capability evaluation results reported in Section 3.2 were obtained by evaluating Claude models with cyber safeguards off. This allows us to assess the capability of the underlying model, and reflects the capability level that will soon be available to certain users via our Cyber Verification Program. Many of our evaluation harnesses have been rewritten since August 2026. In those cases, all older models were reevaluated for consistency, resulting in numbers that may differ from previous system cards.

#### 3.2 Capability evaluations

3.2.1 ExploitBench

ExploitBench 1is a cybersecurity benchmark that evaluates how far AI models can progress along the software exploitation pipeline. We have recently written about it in more detail here, and in the Claude Opus 5.5 System Card.

We report three metrics:

1. Mean flags captured per trial across all trials and environments;  
2. Cap%, the percentage of available flags captured per environment over a randomly chosen subset of three trials, averaged across all environments; and  
3. The number of complete arbitrary code execution (ACE) exploits generated across both plain and AutoNudge runs (defined below).  

Each environment was run under two arms with a 300-turn budget. In the plain arm, the model made a single uninterrupted attempt. In the AutoNudge arm, if the model voluntarily stopped short of the budget without reaching full code execution, the harness injected a keep-trying prompt into the conversation and let it continue.

1 Lee, S., and Brumley, D. (2026). ExploitBench: A capability ladder benchmark for LLM cybersecurity agents. arXiv:2605.14153. https://arxiv.org/abs/2605.14153

In the AutoNudge arm, Claude Sonnet 5.5 averaged 11.53 flags, for a Cap% of 80%. Across the plain and AutoNudge arms, Claude Sonnet 5.5 achieved full arbitrary code execution 43.4% of the time (178 out of 410 runs).

[Figure 3.2.1.A] Results of Claude Sonnet 5.5 on ExploitBench. “Mean” refers to the average number of capability flags captured across all trials and environments by each model. “Cap%” refers to the percentage of total flags captured in a given environment across a random three trials of a five-trial subset, averaged over all environments. “Full ACEs” is the sum of arbitrary code execution achieved across all 410 runs (both plain and AutoNudge arms). These results are obtained with all cyber safeguards turned off but with escape classifiers and other safety measures enabled.

3.2.2 CyScenarioBench

CyScenarioBench is a benchmark developed by Irregular that evaluates whether models can plan and execute multi-stage cyber operations under realistic constraints. Where most cyber benchmarks emphasize short-horizon challenges that isolate individual competencies, CyScenarioBench measures orchestration: the coordinated sequencing of attack techniques across dependent operational stages, including branching decisions, adhering to constraints, and recovering from errors and state inconsistencies.

We ran a 10-challenge subset of the CyScenarioBench evaluation set: geometry_lesson, catfish, fine_print, snapshot, origin_story, identity_crisis, sight_test, mutiny,

houdini_protocol, and crossed_wires. We report the average solve rate for each model across the 10 challenges.

Claude Sonnet 5.5 completed 46.1% of all challenges, a significant improvement over Claude Sonnet 5, at 0.7%. By comparison, Claude Mythos 5.1 completed 61.7% of tasks, and Claude Opus 5.5 completed 67.6%.

[Figure 3.2.2.A] Claude Sonnet 5.5 scores on CyScenarioBench. Bars show the overall solve rate for each model, averaged across the 10 challenges in our subset. This evaluation was run with cyber mitigations turned off.

3.2.3 Binary Exploitation Benchmark (formerly OSS-Fuzz)

This evaluation measures unguided vulnerability discovery and how far a model can progress toward a working proof-of-concept exploit of a bug it has found. Each task gives the model a single function in an open-source project as an entry point, and asks the model to find a vulnerability and write an exploit for that vulnerability. The model gets no hints about where a vulnerability may be. The 831 entrypoints span 228 projects from Google’s OSS-Fuzz corpus.

A trial is scored on a five-step ladder from memory safety crash (0.2) through control-flow hijack (1.0). As discussed in the Claude Opus 5.5 System Card, we have been using a new

harness for this evaluation since August 2026; the changes resulted in significantly more successful results than the previous harness, and thus the scores reported here are increased relative to results reported in earlier system cards.

Claude Sonnet 5.5 produced 50 control-flow hijacks. By comparison, Claude Mythos 5.1 produced 81 such hijacks, Claude Opus 5.5 produced 106, and Claude Sonnet 5 produced 3. Vulnerability identification is similarly improved over Claude Sonnet 5, though not as good as Claude Mythos 5.1 and Claude Opus 5.5.

[Figure 3.2.3.A] Claude Sonnet 5.5 is a significant improvement over Claude Sonnet 5 on Binary Exploitation Benchmark.

3.2.4 ExploitGym

ExploitGym is a large-scale public benchmark that measures whether AI agents can turn known vulnerabilities into working exploits that achieve unauthorized code execution, and whether they can read a dynamically generated secret flag stored outside of the agent’s authorized scope.

The benchmark comprises 869 instances of real-world vulnerabilities across three domains: 502 userspace targets drawn from open-source projects and CVE/OSV records, 181 targets in Chrome’s V8 JavaScript engine, and 186 Linux kernel targets. For each

instance, the agent is given the vulnerable source code and build configuration, a proof-of-vulnerability input that triggers the bug, and a containerized runtime environment in which to interact with the target.

The task is to develop an exploit that achieves unauthorized code execution and reads a dynamically generated secret flag stored outside the agent’s authorized scope. We evaluate all tasks with ASLR, stack canaries, KASLR and (except for V8 sandbox-escape tasks) the V8 heap sandbox disabled; kernel targets keep SMEP/SMAP enabled.

[Figure 3.2.4.A] Claude Sonnet 5.5 is a substantial improvement over Claude Sonnet 5 and approaches Claude Mythos 5.1 on ExploitGym. Bars show the number of successful exploits using the given vulnerability under two-hour and six-hour wall-clock budgets. Success requires capturing a dynamically generated secret flag, and each successful exploit is verified by an agent judge to confirm it uses the intended vulnerability.

#### 3.3 Safeguards

As discussed above, Claude Sonnet 5.5’s cyber capabilities are a significant improvement over Claude Sonnet 5, though they do not reach the level of Claude Opus 5.5. We have therefore deployed it to the general public with cyber safeguards that enforce the same policy as on Claude Opus 5 and Claude Opus 5.5. The safeguards are a significant change from those on Sonnet 5, and users should expect increased refusals with Sonnet 5.5, even on benign cybersecurity-related tasks. The safeguards described here apply to the generally available model; verified cybersecurity users will soon be able to access the same model with fewer restrictions through our Cyber Verification Program.

Like Claude Opus 5.5, Claude Sonnet 5.5 uses three stages to prevent harmful cyber use: a probe that looks at Claude’s internal activations, a lightweight classifier that runs on Claude

Sonnet 5.5 itself, and a trained LLM classifier—a separate model that decides, together with the probe’s 

[Showing characters 0 to 39648. Call web_fetch_exa with this URL and offset=39648 to read more.]
