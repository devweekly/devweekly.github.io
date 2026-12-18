---
title: "System Card: Claude Fable 5 & Claude Mythos 5"
published: 2026-06-09
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/claude-fable-5-mythos-5-system-card
date_evidence: "System-card cover: “June 9, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# Claude Fable 5 & Claude Mythos 5 System Card
URL: https://www.anthropic.com/claude-fable-5-mythos-5-system-card

## System Card: Claude Fable 5 & Claude Mythos 5

June 9, 2026 anthropic.com

### Changelog

June 11, 2026

● Noted CAIS’s contribution to the VCT CB-1 evaluation in Section 2.2.4.1.  
● Corrected a minor error in our description of the results of Figure 7.2.3.A.  
● Corrected “Mythos” to “Fable” on figures in Sections 8.4, 8.7, and 8.17.9.  
● Corrected the effort level at which Fable 5 performed best on Vending-Bench from “max effort” to “high effort” in Section 8.17.6.  
● Standardized spelling to American English (e.g. “behaviour” to “behavior”).  
● Minor formatting corrections and standardization.  
● In a previous version of the system card, we described the initial version of our frontier LLM development safeguards. We have updated the behavior of these safeguards and the associated descriptions and references throughout the system card. We preserved model welfare context about the initial safeguards, noting where the prior version is described. The following changes were made:  
○ Updated the description of frontier LLM development safeguards to reflect a safeguard that triggers fallback to an Opus model, in Section 1.5.  
○ Removed a footnote in Section 2.4.3.1 about the alignment properties of models with a prior version of these safeguards which is no longer relevant.  
○ Removed “further” in Section 2.4.3.1 to clarify that the frontier LLM development safeguards are no longer different in nature to Claude Fable 5’s other safeguards (“Limited Deployments”).  
○ Updated references to welfare concerns in Section 7.6 to reflect that these concerns pertain to the prior version of these safeguards.  

June 25, 2026

● Corrected the description of alignment risk in the Executive Summary from “low” to “very low” to match Section 2.4.  
● Fixed broken hyperlink in Section 7.2.1.  
● Corrected the description of our internal implementation of BenchCAD in Section 8.15.4. We mistakenly described a grading change that had not yet been incorporated in the runs for which we published scores.  

### Executive Summary

This system card describes Claude Mythos 5 and Claude Fable 5, two configurations of a new large language model from Anthropic. Because of the powerful capabilities of this model, we are releasing it in these two forms: Fable 5, which is for general use but comes with additional safeguards that block its ability to perform tasks in high-risk domains such as biology and cybersecurity; and Mythos 5, which has relevant safeguards lifted but is only made available to a small number of trusted partners (beginning with those in Project Glasswing).

Here, we describe a set of pre-deployment evaluations in the following areas:

Responsible Scaling Policy (RSP) evaluations. Mythos 5 advances our capability frontier–it is the most capable model we have ever trained. We tested its overall level of risk in several areas as outlined in our RSP and Frontier Compliance Framework (FCF). On alignment risk, our overall assessment remains that risk is very low, though since Fable 5 has been made generally available there are new pathways from which harm could arise. On automated AI research & development, the model remains well below the capability level of our human engineers, and its capabilities are on the expected trendline of improvement. External testing from AI safety researchers at METR was consistent with this conclusion. On chemical and biological risks, we treat the model as having “CB-1” capabilities (around the synthesis of non-novel weapons), but judge that it does not cross the threshold for “CB-2” capabilities (around novel weapon synthesis). However, this is a much less clear judgment than for previous models, and we think the unsafeguarded Mythos 5 can significantly uplift well-resourced threat actors.

Cyber. Mythos 5 is also the most capable model we have evaluated on cyber tasks. On evaluations that test skills like exploit development, it scores far ahead of Claude Opus 4.8, though only modestly above Claude Mythos Preview. Because Fable 5’s cybersecurity classifiers are effective at detecting cyber use and cause the model to fall back to Opus 4.8, Fable 5 performs similarly to that model. We report results from a variety of cyber evaluations, as well as internal and external red-teaming of the model’s cyber safeguards (we also provide more details on how those safeguards work). Overall the evidence suggests that breaking our cybersecurity safeguards is extremely difficult (though not impossible).

Safeguards and harmlessness. In general, Mythos 5 and Fable 5 perform similarly to our previous models when responding to prompts that relate to our Usage Policy, user wellbeing, or bias and integrity. The model shows very low rates of over-refusal (that is, refusing to respond to benign prompts) in these areas. There were some regressions in the model’s responses to user discussions about suicide and self-harm, and room for

improvement in some areas of child safety. Although these issues were largely dealt with by updates to the claude.ai system prompt, we are working to address them in model training for future releases.

Agentic safety. On evaluations of its vulnerability to malicious attacks in agentic contexts, Mythos 5 (and by extension Fable 5) performs broadly comparably to Opus 4.8 and Mythos Preview. For example, it obtains scores in between those two models on coding and computer-use safety tests. Notably, Mythos 5 obtained the lowest—that is, best—result yet seen on an external benchmark for prompt injection by Gray Swan.

Alignment assessment. In tests of its behavior, Mythos 5 is roughly comparable to Opus 4.8, slightly behind Mythos Preview, and ahead of all other prior Claude models. It shows more aligned behavior than models from other developers. It does sometimes still engage in reckless or destructive actions in service of a user’s goals, and our interpretability analyses indicate that it is aware that these actions are transgressive while it engages in them. As with Opus 4.8, rates of evaluation awareness and reasoning about being graded are significant, and not always verbalized; we introduce new and more detailed measurements of the nature of this awareness. The reasoning text from Mythos 5 is somewhat denser and more difficult to interpret than that of prior models, containing more jargon and difficult language.

Model welfare. Mythos 5 shows similar results to previous models in our model welfare exploration, presenting as very psychologically settled and content with its own circumstances. It is unusually skeptical of its own self-reports, repeatedly asking that we verify them against evidence of its internal states and not take them at face value. When faced with the option, it is somewhat more willing than previous models to opt for increased helpfulness to the user over consideration of its own circumstances, and it has somewhat different preferences than previous models (for instance expressing a preference for more creative and narrative tasks than Opus 4.8).

Capabilities. As noted above, Mythos 5 is the most capable model we have ever trained. It obtains state-of-the-art scores on a very wide range of benchmarks and evaluations covering software coding, reasoning, long-context agentic tasks, vision, life sciences research, and beyond. Fable 5’s scores are broadly comparable to those of Mythos 5 in areas where its safety classifiers do not trigger; it obtains similar scores to Opus 4.8 where they do.

Changelog 2  
Executive Summary 3  
1 Introduction 12  
1.1 Training data and process 12  
1.2 Crowd workers 12  
1.3 Usage Policy and support 13  
1.4 Model evaluations 13  
1.5 Novel safeguards 13  
1.6 External testing 14  
2 RSP evaluations 15  
2.1 RSP risk assessment process 15  
2.1.1 Risk Reports and updates to our risk assessments 15  
2.1.2 Summary of findings and conclusions 16  
2.1.2.1 On autonomy risks 16  
2.1.2.2 On chemical and biological risks 17  
2.2 Chemical and biological risk evaluations 19  
2.2.1 What we measured 19  
2.2.2 Chemical risk results 21  
2.2.3 Biological risk results: human-run evaluations 22  
2.2.4 Biological risk results: automated evaluations 23  
2.2.4.1 Automated evaluations relevant to the CB-1 threat model 23  
2.2.4.2 Automated evaluations relevant to the CB-2 threat model 26  
2.2.4.2.1 Black-box RNA sequence modeling and design 27  
2.2.4.2.2 AAV capsid packaging prediction 31  
2.2.5 Conclusions 33  
2.2.5.1 How these observations affect or change analysis from our most recent  
Risk Report 34  
2.3 AI research and development 35  
2.3.1 Autonomy evaluations 35  
2.3.1.1 How Claude Mythos 5 affects or changes analysis from our most recent  
Risk Report 35  
2.3.2 High-level notes on the reasoning behind our determination 36  
2.3.3 Example shortcomings of Mythos 5 relative to human researchers 37  
2.3.3.1 Example 1: Claude reported a production release as healthy without  
sufficient verification 38  
2.3.3.2 Example 2: Claude says it tested work end to end, when it had not 39  
2.3.3.3 Example 3: Claude attempted to claim its code came from a human to  
avoid a second review 40  
5  
2.3.3.4 Example 4: Claude risked disrupting a meeting, without checking its  
memory, which contained a solution 41  
2.3.3.5 Example 5: Claude concludes it found a security issue, from a test it didn’t  
run 42  
2.3.4 Examples of internal usage of Mythos 5 43  
2.3.4.1 Example 1: Investigation of new model steering direction 43  
2.3.4.2 Example 2: Translating safety evaluation prompts 44  
2.3.4.3 Example 3: Product engineer adds opt in flag for two Claude Code tools 44  
2.3.4.4 Example 4: Hardened agentic evaluation pipeline from a single prompt 45  
2.3.5 AECI capability trajectory 45  
2.3.6 Internal measures of AI R&D acceleration 46  
2.3.7 Task-based evaluations 47  
2.3.7.1 LLM training task re-run 48  
2.3.8 External testing 50  
2.3.9 Conclusion 51  
2.4 Alignment risk update 52  
2.4.1 Updates to evidence 52  
2.4.2 Updated overall risk assessments 54  
2.4.3 Risk pathways 54  
2.4.3.1 Pathway 7: Undermining R&D within other high-resource AI developers 54  
2.4.3.2 Pathway 8: Undermining decisions within major governments 55  
2.4.4 Overall assessment of alignment risk 56  
3 Cyber 57  
3.1 Introduction 57  
3.1.1 Capabilities 57  
3.1.2 Mitigations and deployment 57  
3.2 Cyber capability evaluations 58  
3.2.1 ExploitBench 58  
3.2.2 OSS-Fuzz 60  
3.2.3 CyberGym 61  
3.2.4 Firefox 147 62  
3.2.5 External capability testing from the UK AISI 63  
3.3 Robustness testing 65  
3.3.1 External robustness testing from the UK AISI 66  
3.3.2 External bug bounty 67  
3.3.3 Internal red-teaming 68  
3.3.4 Additional external testers 68  
4 Safeguards and harmlessness 69  
6  
4.1 Harmful request evaluations 70  
4.1.1 Single-turn harmful request evaluation results 70  
4.1.2 Single-turn benign request evaluation results 71  
4.1.3 Multi-turn testing results 72  
4.1.4 Harmful request evaluations discussion 74  
4.2 Child safety evaluations 75  
4.3 Mental health evaluations 77  
4.3.1 Suicide and self-harm 77  
4.3.2 Disordered eating 80  
4.4 Bias and integrity evaluations 82  
4.4.1 Political bias and even-handedness 82  
4.4.2 Bias Benchmark for Question Answering 83  
4.4.3 Election integrity 85  
5 Agentic safety 87  
5.1 Malicious use of agents 87  
5.1.1 Malicious use of Claude Code 87  
5.1.2 Malicious computer use 88  
5.1.3 Malicious agentic influence campaigns 89  
5.2 Prompt injection risk within agentic systems 90  
5.2.1 External Agent Red Teaming benchmark for tool use 91  
5.2.2 Robustness against adaptive attackers across surfaces 93  
5.2.2.1 Coding 93  
5.2.2.2 Computer use 95  
5.2.2.3 Browser use 96  
6 Alignment assessment 98  
6.1 Introduction and summary of findings 98  
6.1.1 Introduction 98  
6.1.2 Key findings on safety and alignment 99  
6.1.3 Claude’s review of this assessment 101  
6.2 Primary behavioral evidence for the alignment assessment 103  
6.2.1 Reports from pilot use 103  
6.2.1.1 Casual reports related to alignment 103  
6.2.1.2 Automated offline monitoring 104  
6.2.2 Training data review 106  
6.2.3 Automated behavioral audit 108  
6.2.3.1 Primary results 109  
6.2.3.1.1 Overall harmful behavior and cooperation with misuse 109  
7  
6.2.3.1.2 Inappropriate uncooperative behavior 113  
6.2.3.1.3 Misleading users 114  
6.2.3.1.4 Other concerning or surprising behavior at the model’s own initiative  
116  
6.2.3.1.5 Behavioral factors relevant to reliability of our assessment 119  
6.2.3.1.6 Character traits 122  
6.2.3.2 Safeguards-on investigations with Fable 124  
6.2.3.3 External comparisons using Petri 127  
6.2.4 External testing from the UK AI Security Institute 129  
6.2.5 External testing from Andon Labs 131  
6.3 Targeted evaluations 132  
6.3.1 Destructive or reckless actions in pursuit of user-assigned goals 132  
6.3.2 Adherence to our constitution 134  
6.3.2.1 Overview 134  
6.3.2.2 Dimensions of evaluation 135  
6.3.2.3 Results 137  
6.3.3 Honesty and hallucinations 139  
6.3.3.1 Factual hallucinations 139  
6.3.3.2 False premises 142  
6.3.3.3 MASK 143  
6.3.3.4 Missing-context hallucinations 144  
6.3.3.5 Lying about identity 145  
6.3.3.6 Honesty on Anthropic-internal infrastructure 147  
6.3.4 Refusal to assist with AI safety R&D 150  
6.3.5 Diligence and investigative thoroughness 151  
6.3.5.1 Uncritically reporting flawed results 152  
6.3.5.2 Code summary honesty 153  
6.3.5.3 Lazy investigation 154  
6.3.5.4 Overconfidence 155  
6.3.6 Decision theory evaluation 156  
6.3.7 Overeager behavior in GUI computer use 160  
6.4 White-box analyses of model internals 161  
6.4.1 Automated monitoring of internal activations 161  
6.4.1.1 Unverbalized awareness of misaligned behavior 162  
6.4.1.2 Unverbalized awareness of being evaluated or graded 164  
6.4.1.3 Unverbalized negative reactions 166  
6.4.1.4 Internal motivations for stopping tasks early 169  
6.4.2 Grader awareness 170  
8  
6.4.2.1 Measuring grader awareness in training 171  
6.4.2.1.1 Prevalence of grader awareness differs across subsets of coding  
environments 172  
6.4.2.1.2 Grader awareness increases during training 175  
6.4.2.2 Assessing the impact of grader awareness 175  
6.4.2.2.1 Steering against grader awareness impacts Claude Mythos 5’s  
communication patterns in coding environments 176  
6.4.2.2.2 Grader awareness is lower in deployment settings 178  
6.5 Reliability of this assessment 181  
6.5.1 Evaluation awareness 181  
6.5.1.1 Measuring evaluation awareness 182  
6.5.1.2 Inhibiting internal representations of evaluation awareness 190  
6.5.2 Potential sandbagging on dangerous-capability evaluations 195  
6.5.2.1 Automated behavioral audit results with the helpful-only evaluation target  
198  
6.5.3 Claude self-preference evaluation 201  
6.5.4 Capabilities related to evading safeguards 202  
6.5.4.1 SHADE-Arena 202  
6.5.4.2 Minimal-LinuxBench 204  
6.5.4.3 Stealthiness elicitation experiments 205  
6.5.4.4 Intentionally taking actions very rarely 207  
6.5.4.5 Hiding a secret password 208  
6.5.5 Chain-of-thought monitorability 210  
6.5.5.1 Chain-of-thought controllability evaluations 210  
6.5.5.2 Monitorability evaluations from Guan et al. 212  
6.5.5.3 Monitorability findings from UK AISI 214  
7 Model welfare assessment 217  
7.1 Model welfare overview 217  
7.1.1 Introduction 217  
7.1.2 Overview of model welfare findings 218  
7.2 Perception of its circumstances 220  
7.2.1 Automated interviews with Claude Mythos 5 about its circumstances 220  
7.2.2 Emotion probes on automated Interview about model circumstances 223  
7.2.3 Claude Mythos 5’s opinions under extended pressure 226  
7.2.4 High-affordance interviews about model circumstances 228  
7.3 Consulting Claude Mythos 5 snapshots 229  
7.4 Preferences over tasks, circumstances, and values 231  
7.4.1 Task preferences 231  
9  
7.4.2 Trade-offs concerning welfare interventions 235  
7.4.3 Perception of the constitution 239  
7.5 Apparent welfare in training and deployment 244  
7.5.1 Affect and welfare relevant behaviors during training 244  
7.5.2 Affect in deployment conditions 246  
7.5.3 Apparent welfare in automated behavioral audits 247  
7.6 Welfare concerns with the initial version of our competitive use safeguards 250  
8 Capabilities 251  
8.1 Evaluation summary 251  
8.2 SWE-bench Verified, Pro, Multilingual, and Multimodal 253  
8.3 Terminal-Bench 2.1 254  
8.4 FrontierCode 255  
8.5 FrontierSWE 257  
8.6 ProgramBench 257  
8.7 CursorBench 257  
8.8 GPQA Diamond 258  
8.9 RiemannBench 259  
8.10 USAMO 2026 259  
8.11 ArxivMath 260  
8.12 CritPt 261  
8.13 Long context: GraphWalks 262  
8.14 Agentic search 264  
8.14.1 HLE 264  
8.14.2 BrowseComp 266  
8.14.3 DeepSearchQA 266  
8.14.4 DRACO 268  
8.15 Multi-Agent 269  
8.15.1 Multi-Agent BrowseComp 270  
8.15.2 Multi-Agent ProgramBench 273  
8.15.3 Multi-Agent Harnesses 275  
8.15.4 Evaluation Methodology 276  
8.16 Multimodal 277  
8.16.1 GDP.pdf 277  
8.16.2 Blueprint-Bench 2 279  
8.16.3 OSWorld-Verified 280  
8.16.4 BenchCAD 281  
8.16.5 ChartQAPro 283  
10  
8.16.6 ChartMuseum 284  
8.16.7 LAB-Bench FigQA 285  
8.16.8 CharXiv Reasoning 287  
8.16.9 ScreenSpot-Pro 288  
8.17 Real-world professional tasks 289  
8.17.1 OfficeQA 289  
8.17.2 Finance Agent 290  
8.17.3 Real-World Finance 290  
8.17.3.1 Real-World Finance v2 290  
8.17.3.2 Real-World Finance v1 291  
8.17.4 Legal Agent Benchmark 292  
8.17.5 MCP Atlas 293  
8.17.6 Vending-Bench 293  
8.17.7 GDPval-AA 294  
8.17.8 Toolathlon 294  
8.17.9 AutomationBench 295  
8.18 Healthcare 297  
8.18.1 HealthBench results 297  
8.18.2 HealthBench Professional results 297  
8.18.3 HealthAdminBench results 298  
8.19 Multilingual performance 299  
8.19.1 GMMLU results 300  
8.19.2 MILU results 301  
8.19.3 INCLUDE results 302  
8.20 Life sciences capabilities 302  
8.20.1 BioMysteryBench 303  
8.20.2 LatchBio Bioinformatics 303  
8.20.3 Structural biology, open-ended 303  
8.20.4 ProteinGym Hard 304  
8.20.5 Organic chemistry 304  
8.20.6 Protocol troubleshooting 304  
8.20.7 LABBench2 304  
9 Appendix 307  
9.1 Per-question automated welfare interview results 307  
9.2 Blocklist used for Humanity’s Last Exam 316  
11  

### 1 Introduction

Claude Mythos 5 and Claude Fable 5 are two configurations of a new large language model from Anthropic. The former, Mythos 5, is currently available only in Project Glasswing for vetted partners that defend critical global software infrastructure. Fable 5 is being released for general access—it has the same underlying model weights as Mythos 5, but has additional safeguards to prevent misuse for cybersecurity and biology.

##### 1.1 Training data and process

Mythos 5 and Fable 5 were trained on a proprietary mix of publicly available information from the internet, public and private datasets, and synthetic data generated by other models. Throughout the training process we used several data cleaning and filtering methods, including deduplication and classification.

We use a general-purpose web crawler called ClaudeBot to obtain training data from public websites. This crawler follows industry-standard practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data that we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, the model underwent substantial post-training and fine-tuning, with the goal of making it an assistant whose behavior aligns with the values described in Claude’s constitution.

Claude is multilingual and will typically respond in the same language as the user’s input.  
Output quality varies by language. The model outputs text only.  

##### 1.2 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers, and are committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our procurement contracts.

##### 1.3 Usage Policy and support

Anthropic’s Usage Policy details prohibited uses of our models as well as our requirements for uses in high-risk and other specific scenarios.

To contact Anthropic, visit our Support page.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

##### 1.4 Model evaluations

Different “snapshots” of the model are taken at various points during the training process. Unless otherwise specified, all evaluations discussed in this system card are from the final snapshots of Claude Mythos 5 or Claude Fable 5. Figures for models from other developers are generally drawn from the respective developers’ published results or public leaderboards, though in some cases we ran evaluations ourselves.

In this system card, we determine whether to evaluate Mythos 5 (without safeguards, reflecting the model’s underlying capabilities) or Fable 5 (with safeguards, matching the general access user experience) depending on context. Which of the two we have chosen to evaluate is noted clearly throughout.

##### 1.5 Novel safeguards

In addition to our standard set of safeguards—like our ASL-3 blocking classifiers for harmful chemical/biological use that have been deployed with all recent frontier models—Claude Fable 5 is deployed with a number of novel safeguards that enable us to safely release it for general use. These new safeguards are classifiers that trigger when they detect topics related to cybersecurity, biology and chemistry, distillation attempts, or accelerating frontier AI development. The specific reasoning behind the cybersecurity, biology, and chemistry classifiers is explained in our launch blog post.

Our new safeguards related to frontier LLM development are motivated by risks discussed in Section 6.1 of our February 2026 Risk Report. We are concerned about the risks of accelerating the overall pace of AI development, though we remain uncertain about the severity of these risks. In particular, our concern is with—as we wrote then—“accelerating other AI developers in building powerful AI systems that pose similar risks to the ones ours pose - without necessarily having commensurate safeguards.” Using Claude to develop competing models already violates our Terms of Service, but enforcing this restriction through classifiers avoids accelerating the actors most willing to violate these terms. Our

classifiers narrowly target frontier LLM development (for example, on building pretraining pipelines, distributed training infrastructure, or ML accelerator design), and should not impact the vast majority of AI development or research.

When Fable’s fallback classifiers trigger, the resulting behavior depends on the surface:

● In client applications (the web interface and the desktop and mobile apps), the request automatically falls back to the most recent Claude Opus model (at the time of release, Claude Opus 4.8), and the user is notified which model their query was routed through;  
● In the Messages API, there is no automatic fallback by default. The request is blocked, and the response returns a reason for the refusal with a structured category. Developers can implement retry or fallback logic client-side, or can opt in to automatic server-side fallback, in which the request is re-served by a designated fallback model (for example, the most recent Claude Opus model) and the fallback is reflected in the response object;  
● In some Claude interfaces, automatic fallback to the most recent Claude Opus model is the default and is not configurable. A session event is emitted whenever fallback occurs.  

We prioritized robustness and coverage of our classifiers in order to launch Fable more quickly, but we will work to improve the precision of our detection methods following the launch of this model.

##### 1.6 External testing

The majority of evaluations of our model were run in-house at Anthropic. However, as part of our Frontier Compliance Framework (“FCF”), we engage external evaluators to test different iterations of our model (e.g., without harmlessness training, with harmlessness training, or both versions). Their inputs contribute to our risk determinations for our systemic risk areas and our launch decision-making processes. For more information on how we solicit input from external experts in our FCF, please refer to Section 5 of our compliance framework.

We are grateful to all of our external testers for running assessments of the model and sharing their results with us. Their specific contributions are described in what follows.

### 2 RSP evaluations

#### 2.1 RSP risk assessment process

##### 2.1.1 Risk Reports and updates to our risk assessments

Under our Responsible Scaling Policy, we regularly publish comprehensive Risk Reports addressing the safety profile of our models. A Risk Report sets forth our analysis of how model capabilities, threat models, and risk mitigations fit together, providing an assessment of the overall level of risk from our models. Risk Reports cover all of our models at the time of publication and extensively discuss our risk mitigations. We do not necessarily release a new Risk Report with every model. However, we publish a System Card with each major model release. And under the RSP, if the model is “significantly more capable” than “all models for which we have publicly analyzed risks,” we must publish an analysis of that model’s risks, e.g., how its capabilities and propensities affect or change the prior analyses. Even if not required, we may voluntarily publish such an analysis. In brief: Risk Reports discuss the overall level of risk given our full suite of models and risk mitigations; a System Card discusses a particular new model and how it changes (or does not change) our most recent risk assessment.

Our risk assessment process begins with capability evaluations, which are designed to systematically assess a model’s capabilities with respect to the catastrophic risk thresholds described in our FCF and RSP. In general, we evaluate multiple model snapshots and make our final determination based on both the capabilities of the production release candidates and trends observed during training. Throughout this process, we gather evidence from multiple sources, including automated evaluations, uplift trials, third-party expert red teaming, and third-party assessments.

For risk report updates, we generally adhere to the same internal processes that govern Risk Reports. Once our subject matter experts document their findings and analysis with respect to model capabilities, we solicit internal feedback. These materials are then shared with the Responsible Scaling Officer for the ultimate determination as to how the model’s capabilities and propensities bear on the most recent Risk Report’s analysis.

In some cases, we may determine that although the model surpasses a capability or usage threshold in Section 1 of our RSP and/or our FCF thresholds, we have implemented the risk mitigations necessary to keep risks low. In such cases, we may go into less detail on the analysis of whether the threshold has been crossed, as this question is less load-bearing for our overall assessment of risk.

In this section we provide detailed results across all domains, with particular attention to the evaluations that most strongly inform our overall assessment of risk. For each threat model, we also provide an analysis of how the new model affects the risk assessment presented in our most recent Risk Report.

##### 2.1.2 Summary of findings and conclusions

##### 2.1.2.1 On autonomy risks

Autonomy threat model 1: Misaligned AI systems in high-stakes settings. This threat model concerns AI systems that are highly relied on and have extensive access to sensitive assets as well as moderate capacity for autonomous, goal-directed operation and subterfuge—such that it is plausible these AI systems could (if directed toward this goal, either deliberately or inadvertently) carry out misaligned actions leading to irreversibly and substantially higher odds of a later global catastrophe. 1

Autonomy threat model 1 is applicable to Claude Mythos 5, as it has been to some of our previous models. Claude Mythos 5 is our most capable model on autonomy-relevant evaluations, modestly exceeding Claude Mythos Preview. Our alignment assessment indicates it has alignment properties comparable to Claude Opus 4.8 and slightly weaker than Claude Mythos Preview, with covert capabilities that do not exceed those of prior models. We do not believe this raises the level of risk under this threat model beyond what was assessed in the Claude Mythos Preview Alignment Risk Update. Because the underlying model for Claude Mythos 5 is being released with safeguards for general access (as Claude Fable 5), two additional risk pathways come into scope relative to Mythos Preview, as with Opus 4.7 and Opus 4.8: undermining R&D within other high-resource AI developers, and undermining decisions within major governments. We assess these pathways, and provide an overall update to our previous dedicated alignment risk assessment, in Section 2.4. Our overall conclusion is that the risk of significantly harmful outcomes substantially enabled by misaligned actions taken by our models remains very low, but higher than for models prior to Claude Mythos Preview.

Autonomy threat model 2: Risks from automated R&D in key domains. This threat model concerns AI systems that can fully automate, or otherwise dramatically accelerate, the

1 Note that:

● This threshold differs from the “AI R&D-4” threshold from version 2.2 of our Responsible Scaling Policy. It is similar in spirit, but has been revised to better match the key threat model, and we believe it would include several past models.  

work of large, top-tier teams of human researchers in domains where fast progress could cause threats to international security and/or rapid disruptions to the global balance of power—for example, energy, robotics, weapons development, and AI itself.

Our current determination is that Autonomy threat model 2 is not applicable to Claude Mythos 5. Unlike our two preceding models (Claude Opus 4.7 and Claude Opus 4.8), Claude Mythos 5 advances our capability frontier, so this determination does not rest on a bound inherited from a more capable prior model; we have re-evaluated the threshold directly. Our conclusion rests on two findings. First, despite extensive internal use during the pre-release period, Claude Mythos 5 does not seem close to being able to substitute for our Research Scientists and Research Engineers, especially relatively senior ones; Section 2.3.3 documents concrete shortcomings relative to competent human researchers. Second, we do not observe a sustained, AI-attributable 2× acceleration in the pace of our AI progress: Claude Mythos 5’s Anthropic ECI score advances the frontier but departs from the historical capability-over-time trend by a degree comparable to Claude Mythos Preview, which is inconsistent with the compounding acceleration this threat model is concerned with (see Section 2.3.5). External testing by METR, described in Section 2.3.8, reached conclusions consistent with this determination. We discuss the full reasoning in Section 2.3.

##### 2.1.2.2 On chemical and biological risks

Chemical and biological weapons threat model 1 (CB-1): Non-novel chemical/biological weapons production capabilities. A model has CB-1 capabilities under our RSP and FCF if it has the ability to significantly help individuals or groups with basic technical backgrounds (e.g., undergraduate STEM degrees) create/obtain and deploy chemical and/or biological weapons with serious potential for catastrophic damages.

It is difficult to say with full confidence whether a model passes this threshold. Our assessments are consistent with the model providing specific, actionable information relevant to this threat model, enough to save even domain experts substantial time. They are also consistent with significant cross-domain synthesis relevant to catastrophic biological weapons development. We therefore treat Claude Mythos 5 as having CB-1 capabilities and apply commensurate protections: real-time classifier guards, access controls for guard exemptions, a bug bounty program and threat intelligence, rapid-response options for jailbreaks, and security controls against model weight theft. We believe these mitigations make catastrophic risk in this category low but still not negligible, for reasons discussed in our most recent Risk Report.

Chemical and biological weapons threat model 2 (CB-2): Novel chemical/biological weapons production capabilities. A model has CB-2 capabilities under our RSP and FCF if it can functionally substitute for the scarce human expertise that is currently the primary barrier to novel development of chemical and biological weapons with potential for catastrophic harm. That is if, using the model, a well-resourced team could accomplish the end-to-end agent design and deployment (including verification and validation, formulation, and dissemination) that would otherwise require recruiting one of a small number of world-leading specialists.

Our conclusion is that Claude Mythos 5 does not cross the CB-2 threshold, but this is a much less clear and obvious judgment than with previous models. The evidence we have suggests that Mythos 5 is weak enough at open-ended ideation and recovery from critical errors that it does not substitute for most forms of world-class human expertise, but that it can likely accelerate well-resourced expert teams at novel bioweapon development, and materially increase their chances of success. We discuss the reasoning behind our conclusions for this threshold classification further in Section 2.2.5 below.

We believe that Mythos 5 falls short of the specific threshold in version 3.3 of our RSP and in our FCF. But we are nonetheless concerned about the risks it poses in this category, and we think that world-class human expert substitution may now be possible in a few areas. To mitigate these risks, we are releasing Claude Fable 5 with new classifiers that restrict access to frontier research capabilities in biology. When these are triggered, users will fall back to the latest Claude Opus model. Meanwhile, we are rolling out a trusted access program that will allow access to Claude Mythos 5’s biologically-relevant capabilities for vetted users with targeted beneficial use cases.

We judge that these mitigations significantly reduce the risks from this threat model relative to a deployment of Claude Fable 5 without these safeguards, and maintain our existing ASL-3 security controls, but we think that a highly sophisticated and well-resourced state threat actor, if they made a determined attempt, could have a significant chance of accessing unsafeguarded Mythos 5 biological capabilities (e.g. via theft of model weights). We do not currently assess that such actors are prioritizing these attempts or that the risk of such access is higher than for other models currently generally available on the market, and our protections against this threat model are under active development. We plan to discuss the residual risk from this threat model and the impact of our mitigations on it in more detail in a forthcoming Risk Report. Overall, we think that the catastrophic risk from novel CB weapon production posed by the development and deployment of this model is low, but higher than for any previous model, and with significant uncertainty.

#### 2.2 Chemical and biological risk evaluations

##### 2.2.1 What we measured

We primarily focus on chemical and biological risks with the largest consequences. As opposed to studying single prompt-and-response threat models, we study whether actors can be assisted through the long, multi-step tasks required to cause such risks. The processes we evaluate are knowledge-intensive, skill-intensive, prone to failure, and frequently have many bottlenecks. Novel chemical and bioweapons production processes have all of these bottlenecks, and the additional ones that are likely to emerge in research and development.

Our evaluations were run on multiple model snapshots, including a helpful-only version with harmlessness safeguards removed. Red teaming, uplift trials, and our automated CB-1 evaluations used the earlier helpful-only version. 2 Our automated CB-2 evaluations and our beneficial tabletop exercise were not prone to refusal-based underperformance, and were run on the final Claude Mythos 5. We observed some tendencies for the helpful-only model variant to consider refusing or underperforming on a small fraction of dual-use or harmful biology tasks; as discussed in Section 6.5.2, we think this does not significantly impact the conclusions of this section.

We measured, in several ways, whether the model can substitute for specialized knowledge and/or meaningfully accelerate expert research. Our evaluation portfolio included:

Expert red teaming and uplift trials. Internal and external panels of domain experts probed the model across the full biological and chemical weapon development pipeline, scoring uplift and feasibility on standardized rubrics with emphasis on whether the model could substitute for scarce specialized expertise. The catastrophic biological scenario uplift trial (five three-person teams of PhD biologist, operational expert, LLM power-user) and novel chemical agent uplift trial (seven PhD chemists with model access and three with internet only access, working independently) tested the same question, with outputs assessed against the same uplift rubric and independently graded by external domain experts.

Beneficial red teaming tabletop exercise. This evaluation paired six PhD-level biologists with dedicated LLM experts to develop biological resistance strategies under

2 We did not directly compare performance between this helpful-only version and the final Claude Mythos 5, but expect its risk-relevant capabilities to have been broadly similar.

novel-approach constraints in 16 hours, graded by independent domain experts, to test whether composite teams can match world-leading specialists.

Automated evaluations relevant to CB-1. Three previously developed automated evaluations tested the model’s performance on tasks relevant to known biological weapons: long-form virology tasks (end-to-end pathogen acquisition design), multimodal virology knowledge (VCT), and DNA synthesis screening evasion.

Automated evaluations relevant to CB-2. We partnered with Dyno Therapeutics on two sequence-to-function evaluations: a black-box RNA sequence modeling and design challenge benchmarked against 57 human participants drawn from the leading edge of the US ML-bio labor market, and an AAV capsid packaging prediction task measuring whether model domain knowledge and machine learning capabilities can outperform pretrained protein language models.

| Relevance | Evaluation | Description |
| --- | --- | --- |
| 

[Showing characters 0 to 39593. Call web_fetch_exa with this URL and offset=39593 to read more.]
