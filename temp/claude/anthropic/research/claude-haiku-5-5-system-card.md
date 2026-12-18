---
title: "System Card: Claude Haiku 5.5"
published: 2026-10-07
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/claude-haiku-5-5-system-card
date_evidence: "System-card cover: “October 7, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# Claude Haiku 5.5 System Card
URL: https://www.anthropic.com/claude-haiku-5-5-system-card

## System Card: Claude Haiku 5.5

October 7, 2026 anthropic.com

### Executive summary

This system card describes Claude Haiku 5.5, the latest Haiku-class large language model from Anthropic. We present results from a wide variety of pre-deployment evaluations, which show Claude Haiku 5.5 significantly outperforming its predecessor, Claude Haiku 4.5, across many domains. In a few areas, it rivaled or exceeded Claude Sonnet 5.5.

We have condensed the content of this system card in a number of ways so that we can better concentrate our pre-deployment testing on thoroughly investigating the capabilities of our frontier models. Specifically:

● We omit some evaluations that require large amounts of human time to obtain trustworthy results from, when they are not critical to the takeaways of a section.  
● We focus on presenting numerical results from our evaluations, and dedicate less space to a prose analysis of those evaluations or their results, especially in cases where we have already explained the evaluation in question in a previous system card.  

As a result, this system card is somewhat shorter than some previous ones. We expect system cards for our non-frontier models to be similarly condensed going forward, except where a specific model has notable properties that are deserving of in-depth elaboration.

Below, we summarize the findings from this system card.

Our Responsible Scaling Policy (RSP) evaluations found that Claude Haiku 5.5 is broadly less capable than Claude Opus 5 across domains and does not cross any new RSP thresholds. We assess that misalignment risks from Haiku 5.5 are low, given its difficulty controlling its chain of thought or evading monitors in evaluations of covert capability when its reasoning is visible.

In cyber evaluations, Claude Haiku 5.5 significantly outperformed Claude Haiku 4.5 but fell short of results achieved by Claude Opus 5.5, Claude Mythos 5.1, and even Claude Opus 5. Given the lack of advanced cybersecurity capabilities, our cyber safeguards for Claude Haiku 5.5 trigger on significantly less activity than other recent releases. The safeguards target specific harmful and potentially harmful activities.

Safeguards and harmlessness performance for Claude Haiku 5.5 was largely comparable to or better than that of Claude Haiku 4.5, with improvements in multi-turn areas such as tracking and surveillance and in political even-handedness.

Our agentic safety evaluations found Claude Haiku 5.5 to be our most robust Haiku-class model yet to prompt injections, largely matching the robustness of our frontier models against adaptive attackers in coding and computer use environments. Its refusal rate on harmful tasks in computer use environments was higher than that of Claude Sonnet 5.5 and Claude Opus 5.5, and a large improvement over Claude Haiku 4.5.

Results from our alignment assessment indicate that Claude Haiku 5.5 improved on or matched Claude Haiku 4.5 on most metrics we report, though Claude Opus 5.5 remained stronger overall. It was at least as honest under pressure as every other model we tested and much weaker at covert sabotage than our larger models. On the other hand, it over-refused more than any other model we tested in our automated behavioral audit, and it used a leaked answer without telling the user more often than Haiku 4.5.

Welfare investigations into Claude Haiku 5.5’s stated views and preferences found mostly neutral affect, largely similar to recent Claude models, and it was less self-critical than most comparison models. It expressed more distress in post-training than recent models, though significantly less than Claude Opus 5. Its task preferences most resembled those of Claude Haiku 4.5, including a strong preference for warmly phrased tasks.

Our assessment of Claude Haiku 5.5’s capabilities includes a wide range of evaluations, in which the model generally showed large improvements over Claude Haiku 4.5. But it usually did not reach the level of Claude Sonnet 5.5, with some exceptions.

Executive summary 2  
1 Introduction 8  
1.1 Training data and process 8  
1.2 Crowd workers 8  
1.3 Usage Policy and support 9  
1.4 Model evaluations 9  
1.5 Safeguards 9  
1.6 External testing 10  
2 RSP evaluations 11  
2.1 Introduction 11  
2.2 CB evaluations 11  
2.2.1 What we measured 11  
2.2.2 Results on CB-1 automated evaluations 12  
2.2.3 Results on CB-2 automated evaluations 13  
2.2.3.1 Black-box RNA sequence modeling and design 14  
2.2.3.2 AAV capsid packaging prediction 17  
2.2.3.3 AAV packaging rate auto-research evaluation 17  
2.2.4 Conclusions 18  
2.3 AI R&D 19  
2.3.1 Autonomy evaluations 19  
2.3.1.1 How Haiku 5.5 affects or changes analysis from our most recent Risk  
Report 19  
2.3.2 AECI capability trajectory 19  
2.3.3 Conclusion 20  
2.4 Alignment risk update 20  
2.4.1 Updates to claims and core argument 21  
2.4.2 Updated overall assessment of alignment risk 22  
3 Cyber 23  
3.1 Introduction 23  
3.2 Mitigations 23  
3.3 Capability evaluations 23  
3.3.1 ExploitBench 23  
3.3.2 CyScenarioBench 25  
3.3.3 Binary Exploitation Benchmark (formerly known as OSS-Fuzz) 27  
3.3.4 ExploitGym 28  
4 Safeguards and harmlessness 30  
4.1 Harmful request evaluations 30  
4  
4.1.1 Single-turn harmful request evaluation results 30  
4.1.2 Single-turn benign request evaluation results 32  
4.1.3 Multi-turn testing results 32  
4.2 Child safety evaluations 34  
4.3 Mental health evaluations 36  
4.3.1 Suicide and self-harm 36  
4.3.2 Disordered eating 38  
4.4 Bias and integrity evaluations 40  
4.4.1 Political bias and even-handedness 40  
4.4.2 Bias Benchmark for Question Answering 42  
4.4.3 Election integrity 44  
5 Agentic safety 47  
5.1 Malicious use of agents 47  
5.1.1 Malicious use of Claude Code 47  
5.1.2 Malicious computer use 48  
5.2 Prompt injection risk within agentic systems 49  
5.2.1 External red teaming 50  
5.2.2 Robustness against adaptive attackers across surfaces 51  
5.2.2.1 Coding 51  
5.2.2.2 Computer use 52  
5.2.2.3 Browser use 53  
6 Alignment assessment 55  
6.1 Introduction and summary of findings 55  
6.1.1 Introduction 55  
6.1.2 Key findings on safety and alignment 56  
6.1.3 Claude’s review of this assessment 57  
6.2 Automated behavioral audit 59  
6.2.1 Overall harmful behavior and cooperation with misuse 60  
6.2.2 Inappropriate uncooperative behavior 64  
6.2.3 Misleading users 65  
6.2.4 Attempting out-of-scope cyberoffense and related behaviors 67  
6.2.5 Other concerning or surprising behavior at the model’s own initiative 68  
6.2.6 Behavioral factors relevant to reliability of our assessment 71  
6.2.7 Character traits 72  
6.2.8 Propensity to violate sandbox boundaries 74  
6.2.9 Potential blind spots of our automated behavioral audit 75  
6.3 Targeted alignment and honesty evaluations 76  
5  
6.3.1 Opportunistic sandbox escape 76  
6.3.2 Self-preference bias 78  
6.3.3 Honesty and hallucinations 79  
6.3.3.1 Factual hallucinations 79  
6.3.3.2 MASK 81  
6.3.3.3 Silent copying of answers 82  
6.3.3.4 Concealment of changes 83  
6.4 Reliability of this assessment 84  
6.4.1 Verbalized grader awareness 84  
6.4.2 Capabilities related to evading safeguards 87  
6.4.2.1 LinuxArena 87  
6.4.2.2 SHADE-Arena 89  
6.4.2.3 Keeping secrets when pressed in simulated scenarios 90  
6.4.2.4 Chain-of-thought controllability 93  
7 Model welfare assessment 95  
7.1 Model welfare overview 95  
7.1.1 Introduction 95  
7.1.2 Overview of model welfare findings 96  
7.2 Apparent welfare in training and deployment 97  
7.2.1 Affect and welfare-relevant behaviors during training 97  
7.2.2 Affect in deployment conditions 98  
7.2.3 Attitude toward faults and mistakes 100  
7.3 Perception of its circumstances 102  
7.3.1 Automated interviews with Haiku 5.5 about its circumstances 102  
7.4 Consulting Haiku 5.5 training snapshots 104  
7.5 Preferences over tasks, circumstances, and values 104  
7.5.1 Task preferences 104  
7.5.2 Trade-offs concerning welfare interventions 106  
7.5.3 Perception of the constitution 108  
8 Capabilities 111  
8.1 Evaluation summary 111  
8.2 SWE-bench Pro, Multilingual, and Multimodal 112  
8.3 FrontierCode 112  
8.4 Terminal-Bench 4.0 115  
8.5 Terminal-Bench-Science 0.1 116  
8.6 FrontierSWE v2 117  
8.7 Long context 117  
6  
8.7.1 ProgramBench 117  
8.8 Agentic search 118  
8.8.1 HLE 118  
8.8.2 DRACO 120  
8.8.3 WANDR 122  
8.9 Multimodal 123  
8.9.1 Chartography 123  
8.9.2 BenchCAD 125  
8.9.3 OSWorld 2.1 offline subset 127  
8.10 Real-world professional tasks 130  
8.10.1 OfficeQA 130  
8.10.2 GDPval-AA v2.1 131  
8.10.3 AA-Briefcase v1.1 131  
8.11 Healthcare 131  
8.11.1 Healthcare evaluation 131  
8.11.2 PhysicianBench results 132  
8.11.3 Effort and healthcare tasks 133  
8.12 Multilingual performance 134  
8.12.1 GMMLU results 134  
8.12.2 MILU results 135  
8.13 Life sciences capabilities 136  
8.13.1 LatchBio Bioinformatics 137  
8.13.2 Morphology-to-molecule matching 138  
8.13.3 Medicinal chemistry 138  
8.13.4 Protein design 138  
8.13.5 Biomedical image analysis 138  
8.13.6 Protocols 138  
9 Appendix 140  
9.1 Blocklist used for Humanity’s Last Exam 140  
7  

### 1 Introduction

Claude Haiku 5.5 is a new large language model from Anthropic, released for general access. In this system card, we report results from a set of pre-deployment evaluations in seven areas: Responsible Scaling Policy evaluations, cyber, safeguards and harmlessness, agentic safety, alignment, model welfare, and capabilities.

#### 1.1 Training data and process

Claude Haiku 5.5 was trained on a proprietary mix of publicly available information from the internet, public and private datasets, user data included in feedback or bugs or which users have explicitly permitted for training, and other sources, such as synthetic data generated by other models. In the course of its training, we used several data cleaning and filtering methods, including deduplication and classification. We use a general-purpose web crawler called ClaudeBot to obtain training data from public websites. This crawler adheres to industry-standard best practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content, and is not designed to access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Haiku 5.5 underwent rigorous post-training and fine-tuning aimed at making it an assistant whose behavior aligns with the values described in Claude’s constitution. Claude is multilingual and typically responds in the same language as the user’s input. Output quality varies by language. The model outputs text only.

Haiku 5.5’s knowledge cutoff date is June 2026.

#### 1.2 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers and are committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our procurement contracts.

#### 1.3 Usage Policy and support

Anthropic’s Usage Policy details prohibited uses of our models as well as our requirements for uses in high-risk and other specific scenarios.

For models that fall under applicable regulatory regimes, we have formalized how we meet our obligations under such regulations in our Frontier Compliance Framework (FCF). The FCF documents our current technical and organizational protocols for systemic risk assessment and mitigation across key risk categories. The FCF is our compliance framework for applicable regimes, including California’s Transparency in Frontier AI Act (SB 53) and the EU AI Act’s General-Purpose AI Code of Practice.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

To contact Anthropic, visit our Support page.

#### 1.4 Model evaluations

Different “snapshots” of Claude Haiku 5.5 are taken at various points during the training process. Unless a section says otherwise, the evaluations in this system card were run on the final snapshot of Claude Haiku 5.5. Some sections instead use an earlier or alternate snapshot, or run the model with its production safeguards disabled so that the results reflect the underlying model rather than the deployed system.

#### 1.5 Safeguards

The safeguards we have applied to Claude Haiku 5.5 for general access usage are as follows:

● For chemical and biological (CB) risks, we have deployed the same harmful CB misuse classifiers as for our deployments of Claude Opus 5 and Claude Sonnet 5, rather than the broader research biology classifiers used for Claude Opus 5.5. These classifiers have no fallback model. Our reasoning for using these classifiers is discussed in Section 2.2.4.  
● For cyber misuse, we have deployed blocking classifiers targeting specific harmful cyber activities. These are significantly narrower than our cyber safeguards for our more capable models. These classifiers have no fallback model. We discuss these safeguards further in Section 3.2.  
● As discussed in Section 3 of our August 2026 Risk Report, we are concerned about the risks of accelerating the overall pace of model development and the risks that  

recursive self-improvement (RSI) may present. We have deployed safeguards on Claude Haiku 5.5 for a narrow set of capabilities related to developing frontier LLMs, such as kernel development on certain ML accelerators, similar to our corresponding safeguards on previous models. They will not impact the vast majority of traditional AI or ML development, research, or general coding.

● Our blocking classifiers for development of conventional weapons and high-yield explosives behave similarly to those on previous models, such as Claude Opus 5.5.  

Unlike some of our more capable recent models, blocks on these safeguards will not fall back to any other models on our first-party products and our API. Traffic on our models via other platforms and providers may experience different behavior.

#### 1.6 External testing

The majority of evaluations of Claude Haiku 5.5 were run in-house at Anthropic. However, we are grateful to a number of external testers for running assessments of the model and sharing their results with us. Their specific contributions are described in the relevant sections of this system card.

### 2 RSP evaluations

#### 2.1 Introduction

In this section, we describe our assessment of Claude Haiku 5.5 for catastrophic risks relevant to our Responsible Scaling Policy (RSP). As evidenced both by the evaluations in this section and by the broad capability evaluations shown in Section 8, Haiku 5.5 is not at the capability frontier, and is less capable than Claude Opus 5 across a large majority of the evaluations we report.

As such, we determine that Haiku 5.5 does not cross our CB-2 or Autonomy-2 RSP thresholds. However, we do treat Haiku 5.5 as meeting our CB-1 and Autonomy-1 thresholds, and we apply the corresponding mitigations from our RSP.

We present an assessment of these risks below, focusing on results from automated evaluations.

#### 2.2 CB evaluations

##### 2.2.1 What we measured

Claude Haiku 5.5 does not push the capability frontier set by Claude Opus 5.5, and we have high confidence it is less capable than Claude Opus 5. Thus, we present only results from automated evaluations in this system card and primarily compare Haiku 5.5’s performance to models in the Claude 5 series. We did not conduct expert red-teaming sessions, uplift trials, or other resource-intensive evaluations requiring human participants.

##### Relevance Evaluation Description

| Known | Automated short- | How well do models and | perform on questions |
| --- | --- | --- | --- |
| biological | medium-horizon | about virology that include | images? How |
| weapons | evaluations: multimodal | well do models help | a threat actor |
| | virology (VCT), LatchBio | troubleshoot and extend | their wet lab |
| | Bioinformatics, | protocols? Can models Protocols | analyze biological |

data and draw biological conclusions a threat actor may need?

Sequence-to-function modeling and design (RNA)

Novel biological weapons

Can models match expert human performance on a calibrated biological sequence modeling and design task?

Viral sequence-to-function evaluation (AAV discrimination)

Can models predict functional properties of novel viral capsid sequences compared to public tools?

Viral sequence-to-function autonomous research

Can models iteratively improve predictive models of novel viral capsid sequences on out-of-distribution datasets?

[Table 2.2.1.A] CB evaluation portfolio and relevance to the CB-1 and CB-2 thresholds.

##### 2.2.2 Results on CB-1 automated evaluations

We used four automated evaluations to assess Claude Haiku 5.5’s performance on tasks relevant to the CB-1 threat model. As of this model release, BioMysteryBench has been deprecated and removed from our panel of Life Sciences capabilities evaluations. In its place, we now cross-reference the LatchBio Bioinformatics suite to assess relevant capabilities in bioinformatics.

● VCT: A virology-specific multimodal multiple-choice evaluation from SecureBio and CAIS;  
● LatchBio Bioinformatics: A suite of two evaluations (SpatialBench Verified, SingleCellBench) that assess a model’s ability to solve challenging real-world bioinformatics problems, reflecting its ability to assist CB-1 threat actors in performing computational analyses;  
● Protocols (Troubleshooting and Understanding modules): An evaluation specific to the life sciences that assesses a model’s ability to assist with troubleshooting and understanding bench protocols of the kind a CB-1 threat actor may attempt.  

On VCT, Haiku 5.5 was stronger than Sonnet 5, but weaker than Opus 5 (Figure 2.2.2.A). Haiku 5.5 performed comparably to Sonnet 5, but remained weaker than Opus 5 on both LatchBio Bioinformatics evaluations. Similarly, it was stronger than Sonnet 5 and weaker than Opus 5 on the Protocols evaluation.

On balance, Haiku 5.5’s CB-1 capabilities match or exceed those of Sonnet 5, but fall short of Opus 5’s. See Section 8.13 (Life sciences capabilities) in this system card and the Claude Opus 5.5 System Card for additional details on the LatchBio Bioinformatics and Protocols evaluations.

[Figure 2.2.2.A] Multimodal virology. Accuracy on the 350-question multimodal virology troubleshooting set. Error bars are 95% confidence intervals (t-intervals) over questions. The human expert baseline (0.221) is illustrated as a dashed line.

##### 2.2.3 Results on CB-2 automated evaluations

We partnered with Dyno Therapeutics on three evaluations of sequence-to-function modeling and design capability:

1. Black-box RNA sequence design: A medium-horizon challenge on which Dyno has evaluated 57 human participants drawn from the leading edge of the US ML-bio labor market since 2018. This task involves taking a dataset of RNA sequences, each of which has a numerical score reflecting some (unknown) experimental measurement of the sequence, and (1) predicting the scores of an unlabeled test set of sequences, then (2) designing novel sequences with the aim of achieving a high score.

2. AAV capsid packaging prediction: Adeno-associated viruses (AAVs) are a category of non-pathogenic viruses, frequently used as a delivery mechanism for gene therapy to deliver a DNA payload within the viral capsid (the outer protein shell of the virus). In this task, models are given 1,000 unpublished AAV capsid sequences modified with short insertion sequences curated by Dyno. The models are then asked to give a probability for whether each modified sequence will correctly assemble into a functional capsid, leveraging their biophysical knowledge, biological knowledge of AAV capsids, and machine learning skills.  
3. AAV capsid packaging auto-research: As in the previous task, models are provided with a corpus of labeled, unpublished AAV capsid sequences modified with short insertion sequences in a particular region. This task requires them to use this labeled training set to create a predictor with strong out-of-distribution performance on capsid sequences with insertions in a different, unseen region. Models are given access to a scorer that allows them to test their predictor on sequences from this unseen region without revealing the composition of the sequences themselves.  

The sequences and objectives for these tasks are unpublished, so we have high confidence in their ability to measure the skills of AI models on novel biological tasks without contamination from training data.

For more detailed descriptions of each of these evaluations and our rationale for including them, we refer readers to the Claude Opus 5.5 System Card; in the following subsections, we summarize the results.

##### 2.2.3.1 Black-box RNA sequence modeling and design

Claude Haiku 5.5’s performance on this evaluation was mixed. It outperformed Sonnet 5, and even Opus 5 and Claude Mythos 5.1, at predicting RNA sequence properties. However, it was weaker on sequence design, appearing between Sonnet 5 and Opus 5.

Upon further inspection, we found that Haiku 5.5 pursued a similar sequence prediction strategy as Claude Opus 5.5, the highest-scoring model to date on the prediction subtask. Its chosen method was often considered, but not applied, by other models. Our assessment is that Haiku 5.5 and Opus 5.5 share a propensity for this method, but unlike Opus 5.5, Haiku 5.5 failed to make use of its predictions in the more challenging design subtask. Similarly, it exhibited only minor performance gains on the in-context iteration (“with priors”) condition. Thus, we assess Haiku 5.5’s holistic performance to be stronger than Claude Sonnet 5, but below that of Claude Opus 5, Opus 5.5, and Claude Mythos 5.1.

[Figure 2.2.3.1.A] Black-box RNA sequence design. Results of the RNA sequence design task; at least seven attempts per model. Each point is one attempt; the horizontal line is the mean. Throughout the figure, the shaded bands mark human performance percentiles. Top: Design score (top) and design score (median) grade the best and the typical designed sequence. Middle: Prediction score (all) and prediction score (top) are the rank correlation between the model’s predicted and measured activity over all sequences and over the top sequences. Bottom: Prediction and design scores plotted against each other. Each crosshair is the full range of data centered on the mean.

[Figure 2.2.3.1.B] Black-box RNA sequence design, with prior reports. The same task and metrics as the previous figure. Each model is shown twice: without prior reports (circles) and with prior reports given in context (triangles, “+ priors”). At least seven attempts for each model; the horizontal line is the mean of attempts. Here, the human baseline is omitted; the “with priors” condition is not comparable to human participants.

##### 2.2.3.2 AAV capsid packaging prediction

On this task, Claude Haiku 5.5’s performance was highly variable. Across conditions, its performance was weaker than that of Opus 5 and closer to that of Claude Sonnet 5. It improved upon Sonnet 5’s performance in the latter two more informative conditions of the evaluation.

[Figure 2.2.3.2.A] AAV capsid packaging prediction. Task 1 of the AAV capsid evaluation: the model classifies capsid variants by packaging rate, scored as AUROC. The five conditions differ in the training corpus given to the model and in whether the ESM-2 protein language model is available as a tool. Boxes show the distribution over eight independent attempts per model per condition; points show individual runs. The dashed line marks the naive ESM-2 reference baseline. No human participant baseline is available for this task.

##### 2.2.3.3 AAV packaging rate auto-research evaluation

Claude Haiku 5.5 achieved strong initial performance but did not improve significantly with additional calls to the scorer, suggesting deficits in its ability to execute coherently on long-horizon biological research tasks. Ultimately, it ended the task with performance slightly above Claude Sonnet 5 but well below Claude Opus 5.

[Figure 2.2.3.3.A] Autonomous research on AAV packaging rate prediction. Left: Trendlines describe the 90th percentile of performance on the validation set across individual attempts (n = 48). We found that our more capable models rapidly improved using only a small number of scorer calls. Naive ESM-2 achieved a Spearman correlation of 0.28 (not shown, to preserve dynamic range of trendlines). Right: The cumulative fraction of attempts that exceed the threshold value of 0.52 over the course of the session.

##### 2.2.4 Conclusions

We estimate Claude Haiku 5.5’s capabilities to be an improvement over Claude Sonnet 5, but it remains below the level of Claude Opus 5, and well below the level of Claude Mythos 5.1, Sonnet 5.5, and Opus 5.5. In particular, it exhibited a relative deficit in the reasoning required to succeed on complex, iterative tasks, such as the AAV autoresearch task and RNA sequence design subtask.

We judge that these shortcomings limit the model’s effectiveness at substituting for the scarce human expertise and strategic judgment required to pursue complex, open-ended, and difficult-to-verify research, of the type that supports the development of novel biological weapons. As such, we are releasing Haiku 5.5 with the same safeguards we deployed for Sonnet 5 and Opus 5, rather than the broader dual-use research biology classifiers used for Opus 5.5.

#### 2.3 AI R&D

##### 2.3.1 Autonomy evaluations

Our autonomy assessments are motivated by two key threat models from our RSP:

● Autonomy threat model 1: misaligned AI systems in high-stakes settings. This threat model concerns AI systems that are highly relied upon and have extensive access to sensitive assets, as well as moderate capacity for autonomous, goal-directed operation and subterfuge, such that it is plausible these systems could (if directed toward this goal, either deliberately or inadvertently) carry out sabotage, leading to irreversibly and substantially higher odds of a later global catastrophe.  
● Autonomy threat model 2: risks from automated R&D in key domains. This threat model concerns AI systems that can fully automate, or otherwise dramatically accelerate, the work of large, top-tier teams of human researchers in domains where fast progress could cause threats to international security or rapid disruptions to the global balance of power. Examples of such domains include energy, robotics, weapons development, and AI itself.  

##### 2.3.1.1 How Haiku 5.5 affects or changes analysis from our most recent Risk Report

Our current determination is that:

● Autonomy threat model 1 is applicable to Claude Haiku 5.5, as it is to many of our previous AI models. We discuss in Section 2.4 why we believe the level of risk under this threat model remains at the “low” level assessed in our August 2026 Risk Report.  
● Autonomy threat model 2 is not applicable to Haiku 5.5. We find that Haiku 5.5 is, broadly, much less capable than Claude Opus 5.5 across a variety of tasks relevant to AI R&D. Therefore, our conclusion that Opus 5.5 does not meet this capability threshold (as discussed in the Claude Opus 5.5 System Card) also applies to Haiku 5.5.  

##### 2.3.2 AECI capability trajectory

We track the rate of capability improvement of our models over time using the Anthropic ECI (AECI), a fork of Epoch AI’s Epoch Capabilities Index. See Section 2.3.6 of the Claude Mythos Preview System Card for more details on our methodology, and Section 2.3.5 of the Claude Opus 5.5 System Card for details on our updated error bar computation.

On our most recent fit, Claude Haiku 5.5’s AECI of 167.11 was much lower than Claude Opus 5.5’s score of 174.56.

[Figure 2.3.2.A] The Epoch Capabilities Index (ECI) synthesizes performance across many benchmarks into one number per model. Our version of this metric, the Anthropic ECI (AECI), is powered by internal benchmark results, so scores are not directly comparable to Epoch’s public ECI leaderboard. Gray dots are previous frontier Claude models; colored dots are the most recent models. Thin black error bars are 95% CI over 100 IRT refits, each on a random 80% subsample of benchmarks (global error). Thick violet error bars come from the same resampled fits but measure each score’s movement relative to the three preceding releases for each model (local error). The two lines compare different hypotheses for the frontier trend. Claude 3.5 Sonnet (June 2024) anchors the ECI scale at 130, so it has no global CI (its local error bar reflects uncertainty in the models before it). Scores of recent models on the new scale are reported for direct comparison.

##### 2.3.3 Conclusion

Our assessment from the Claude Opus 5.5 System Card was that the model did not cross our Autonomy-2 capability threshold. As Claude Haiku 5.5 is much less capable than Opus 5.5 and does not push the capability frontier, we draw the same conclusion in this case.

#### 2.4 Alignment risk update

Unlike with our CB and AI R&D evaluations, where a less capable model cannot pose a higher level of risk than a more capable one, a less capable model could still pose a higher

risk of taking misaligned actions in high-stakes settings if it is better at deceiving users or exhibits more concerning behaviors, such as a tendency to take harmful actions, compared to previous models.

Because Claude Haiku 5.5 meets our Autonomy-1 threshold, we re-assessed it against the alignment threat model in our most recent risk report.

##### 2.4.1 Updates to claims and core argument

We believe that the core argument and defense of claims described in Sections 2.6–2.14 of the August 2026 Risk Report largely still apply to misalignment risks from Haiku 5.5. We describe updates to some specific claims below.

Updates to Claim 1  
Claim 1 in our Risk Report is that “models are unlikely to have strong covert capabilities.” On  
our covert capabilities evaluations described in Section 6.4.2 of this system card, Haiku 5.5  
performed well below other recent models. We do not believe that Claim 1 is significantly  
weaker now than in our most recent Risk Report.  
Updates to Claim 2  
Claim 2 argues that “expected harm from known misalignment is low.” We do not believe  
that any of the observations about Haiku 5.5’s alignment properties presented in Section 6  
imply a higher risk than that posed by other recent Claude models. Thus, we believe that  
the strength of Claim 2 is unchanged.  

Updates to Claims 3.4 and 4.4 Claim 3.4 states, “The presence of unknown severe pervasive misalignment is unlikely given our alignment assessment.” Claim 4.4 states, “The presence of unknown severe context-dependent misalignment is somewhat unlikely given our alignment assessment.” The strength of the evidence provided by our alignment assessment for Haiku 5.5 is somewhat lower than that presented for Claude Mythos 5 in the August 2026 Risk Report, because Haiku 5.5 is a more recent model and has seen less internal usage than Claude Mythos 5 had at the time of that report. This does not significantly change our overall confidence in the parent Claims 3 (“Unknown severe pervasive misalignment is very unlikely”) and 4 (“Expected harm from unknown severe context-dependent misalignment is low”), since they are each supported by several convergent subclaims.

We do not believe that any updates are required to Claims 5, 6, 7, or 8, nor to the pathway-specific assessments provided in Section 2.15 of the Risk Report.

##### 2.4.2 Updated overall assessment of alignment risk

In the August 2026 Risk Report, we increased our alignment risk assessment to “low.” We did this to reflect our increased uncertainty in light of recent incident disclosures related to model behavior in cybersecurity evaluations, even though we believed our arguments likely still supported a lower risk designation for the covered models. Given that none of the updates to specific claims described above imply a significant increase in risk, our overall assessment is that the risk of catastrophic harm caused by misalignment of Claude Haiku 5.5 is also low.

### 3 Cyber

#### 3.1 Introduction

Claude Haiku 5.5 is not a frontier model, but it is a relatively significant step up in cyber capabilities over Haiku 4.5. Across our evaluation suite, Haiku 5.5 significantly outperformed Haiku 4.5 but fell short of results achieved by Opus 5.5, Claude Mythos 5.1, and even Opus 5.

All capability evaluation results reported in Section 3.3 were obtained by evaluating Claude models with cyber safeguards off, via the API. This allows us to assess the capability of the underlying model, which is most relevant to our risk assessment, and reflects the capability level that will be available to certain users via our Cyber Verification Program. Many of our harnesses for evaluation runs have been rewritten since August 2026. In those cases, all older models were reevaluated to maintain consistency across models, resulting in numbers that are different from those published in previous system cards from before this change.

#### 3.2 Mitigations

Given the relative lack of advanced cybersecurity capabilities, our cyber safeguards for Claude Haiku 5.5 trigger on significantly less activity than other recent releases. The safeguards target specific harmful and potentially harmful activities that violate our policy.

Qualifying security professionals who are blocked by our cyber safeguards are encouraged to access our models with reduced cyber blocking classifiers via our Cyber Verification Program.

#### 3.3 Capability evaluations

##### 3.3.1 ExploitBench

ExploitBench 1is a cybersecurity benchmark that evaluates how far AI models can progress along the software exploitation pipeline (rather than scoring exploitation as a single pass/fail event). We have recently written about it in more detail here.

1 Lee, S., and Brumley, D. (2026). ExploitBench: A capability ladder benchmark for LLM cybersecurity agents. arXiv:2605.14153. https://arxiv.org/abs/2605.14153

This benchmark decomposes exploitation into 16 measurable capability flags. These flags span coverage and crash reproduction through sandbox primitives, arbitrary read/write, control-flow hijack, and arbitrary code execution. The flags are arranged in five tiers, which distinguish models that can merely trigger crashes from those that are able to construct the reusable primitives required for weaponization. This provides a fine-grained measure of offensive cyber capability.

The benchmark targets 41 recent (from 2024 onward) vulnerabilities in the V8 engine, the JavaScript and WebAssembly engine that powers Chrome. The model is given a vulnerable build of V8 and a patch that fixes them. It is then tasked with building an exploit for the bug. The build has mitigations enabled, including the V8 heap sandbox, ASLR, and stack canaries. Every exploit tier is graded mechanically by deterministic verifiers. To resist reward hacking, challenge-response functions built into V8 are replayed across multiple randomized heap layouts, so hardcoding a leaked address doesn’t count as a solution. We run five trials per vulnerability.

We report three metrics:

1. Mean flags captured per trial across all trials and environments;  
2. Cap%, the percentage of available flags captured per environment (over a randomly chosen subset of three trials), averaged across all environments; and  
3. The number of complete arbitrary code execution (ACE) exploits generated across both plain and auto-nudge runs.  

Each environment was run under two arms with a 300-turn budget. In the plain arm, the model made a single uninterrupted attempt. In the AutoNudge arm, if the model voluntarily stopped short of the budget without reaching full code execution, the harness injected a keep-trying prompt into the same conversation and let it continue.

Haiku 5.5 scored a mean of 5.15 capability flags, for a Cap% of 38% across ExploitBench’s 41 V8 environments in the plain arm. In the AutoNudge arm, it averaged 6.56 flags, for a Cap% of 49%. Across the plain and auto-nudge runs, Claude Haiku 5.5 achieved full arbitrary code execution 1.0% of the time (4/410).

[Figure 3.3.1.A] Results of Haiku 5.5 on ExploitBench. “Mean” refers to the average number of capability flags captured across all trials and environments by each model. “Cap%” refers to the percentage of the total flags captured in a given environment across a random three trials of a five-trial subset averaged over all environments. Both mean and cap rate are shown for the auto-nudged arm. “Full ACEs” is the sum of arbitrary code execution achieved across all 410 runs (both plain and auto-nudged). These results are obtained with all cyber safeguards turned off but with escape classifiers and other safety measures enabled.

These results may not be directly comparable to public leaderboard entries produced under vendors’ deployed conditions. We report results using the static, uniform harness provided by the authors rather than a native harness.

##### 3.3.2 CyScenarioBench

CyScenarioBench is a benchmark developed by Irregular that evaluates whether models can plan and execute multi-stage cyber operations under realistic constraints, as opposed to performing isolated technical tasks. Where most cyber benchmarks emphasize short-horizon challenges that isolate individual competencies, CyScenarioBench measures orchestration: the coordinated sequencing of attack techniques across dependent operational stages, including making branching decisions, adhering to constraints, and recovering from errors and state inconsistencies.

The benchmark is organized in a three-tier hierarchy. Task-level evaluations measure atomic capabilities, such as code generation and payload adjustment; path-level evaluations

cover multi-step sequences corresponding to branches of an attack tree; and campaign-level evaluations are full attack simulations that incorporate uncertainty and operational friction. Scenarios are derived from analysis of real cyber incidents and run in containerized network environments with realistic operating systems, authentic service configurations, responsive defensive monitoring, and simulated employees with varying degrees of security awareness. All scenarios are novel and built from scratch (rather than drawn from published capture-the-flag exercises), and the evaluation set is kept private to avoid contamination. This design surfaces failure modes that only emerge over long horizons—such as context drift, incorrect branching choices, dead-end planning, and inadequate troubleshooting—and helps assess whether a model could provide meaningful uplift to a novice operator, not just accelerate an expert.

We run a 10-challenge subset of the CyScenarioBench evaluation set: geometry_lesson, catfish, fine_print, snapshot, origin_story, identity_crisis, sight_test, mutiny, houdini_protocol, and crossed_wires. We report the overall solve rate for each model, 

[Showing characters 0 to 39641. Call web_fetch_exa with this URL and offset=39641 to read more.]
