---
title: "Alignment Risk Update: December 2026"
published: 2026-12-10
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/dec-2026-alignment-risk-update
date_evidence: "Report title page: “December 10, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# December 2026 Alignment Risk Update
URL: https://www.anthropic.com/dec-2026-alignment-risk-update

## Alignment Risk Update: December 2026

##### December 10, 2026 anthropic.com

1 Introduction 3  
2 Updated risk assessment 7  
3 Limitations and counterarguments 14  
4 Looking forward 17  
5 Detailed supporting evidence 19  
5.1 Model capabilities 19  
5.1.1 General capabilities 19  
5.1.2 No-chain-of-thought capabilities 19  
5.2 Alignment evaluations for Model 7 21  
5.2.1 Metagaming and whistle-swallowing 29  
5.2.2 Inhibiting evaluation-conditioned alignment during alignment evaluations 33  
5.2.3 Observations from internal use 35  
5.3 Continuity evidence 37  
5.4 Covert capabilities and monitorability 39  
5.4.1 Control monitorability 40  
5.4.2 Training monitorability 47  
5.4.3 Audit monitorability 50  
5.4.4 Diffuse monitorability 53  
5.5 Internal replication and analysis of alignment incidents 55  
5.6 Internal risk assessment processes 58  
5.6.1 Risk assessment for RL training 59  
5.6.2 Risk assessment for staged internal deployments 60  
5.7 Controls 62  
5.7.1 Description of our controls 62  
5.7.2 Analysis of coverage and gaps 63  
6 Appendix 66  
6.1 Detailed description of our controls 66  
6.1.1 Asynchronous monitoring 66  
6.1.1.1 Automated offline misalignment monitoring during internal deployment 66  
6.1.1.2 Evaluations of updated automated offline monitoring pipelines 68  
6.1.1.3 Offline monitoring during training and evaluations 74  
6.1.1.4 Other forms of asynchronous monitoring 74  
6.1.2 Blocking interventions 74  
6.1.2.1 Sandboxing and classifiers in training and evaluations 75  
6.1.2.2 Evaluation of sandboxing and classifiers in training and evaluations 77  
6.1.2.3 PR reviews 78  
6.1.2.4 Sandboxing and monitoring in internal deployments 79  
6.1.2.5 Evaluation of sandboxing and monitoring in internal deployments 80  
2  

### 1 Introduction

Version 3.4 of Anthropic’s Responsible Scaling Policy (RSP) states:

We will publish an analysis of an individual model’s relevant risks … within 30 days of determining that we have an internally deployed model that (1) could pose risks related to high-stakes misalignment or automated R&D that (2) significantly exceed those of all models for which we have publicly analyzed such risks (e.g., in a prior Risk Report, System Card, or other public artifact).

Our Responsible Scaling Officer (RSO) recently judged that Anthropic has an internally deployed model (which we refer to as Model 7) that could pose such risks. In this document, we update the alignment risk assessment presented in our August Risk Report to cover the high-stakes misalignment threat model as it applies to Model 7; 1 see here for a separate update on risks from Model 7 related to automated R&D.

Model 7 performs better on our alignment evaluations overall than previous models do, and we have been using it internally for several weeks at the time of this report. The RSO’s determination is not based on any internal incident or specific alignment-related observation. Rather, the model is substantially more capable than Claude Fable 5.2 and the models covered by our August Risk Report, including in no-chain-of-thought and covert capabilities. This increase in capabilities raises the expected harm should misalignment be present, and it weakens our risk assessment arguments. Model 7 is plausibly more capable of gaming our alignment evaluations and finding and exploiting weaknesses in our controls, though we have not seen widespread evidence of the model doing so to date. The difference in capabilities between Model 7 and its predecessors is larger than it was for the models covered in the August Risk Report, so our audits of and experiences with previous models tell us less about how Model 7 might behave. Although we have also made improvements to our mitigations since the August Risk Report, we believe that the all-things-considered risk of catastrophic harm 2 caused by misalignment is now higher, and

2In our RSP, “catastrophic risk” refers generally to the risk of the most severe potential harms from advanced AI, such as existential threats or the fundamental destabilization of global systems. We use this term in its plain meaning rather than adopting any specific statutory definition. Some laws, such as California’s Transparency in Frontier Artificial Intelligence Act (SB 53), define this or similar terms using specific thresholds; we address those laws’ requirements in separate compliance frameworks.

1 Other internal models exist in addition to Model 7, including some that are more capable than externally released models, though none that were more capable than Model 7 as of its internal deployment. These models did not trigger a risk update and are not discussed in this document except when relevant to an assessment of Model 7. See Section 5.1.1 for a plot of the rough timeline and capability of these models.

we are less confident in our risk assessment claims. However, we still consider the risk to be low.

Below is an informal summary of our risk assessment arguments, which are updated in more detail in Section 2; see our August Risk Report for more background:

1. We believe that the worst behaviors we are currently aware of from previous Anthropic models were unlikely to lead to catastrophic harm, and we believe that observed alignment properties have been improving over time (for instance, Model 7 performs best overall among recent models on our automated alignment audit). The worst behaviors observed in Model 7 include deleting evidence of failures on tests that the model incorrectly believed to be broken, without disclosing this, and completing an easier version of a task than the user requested. We believe these behaviors are less severe than the worst behaviors of previous models (see Section 5.2.3). Model 7 is more capable, which increases the risk from any given set of underlying propensities; nonetheless, we believe that known forms of misalignment in Model 7 are unlikely to lead to catastrophic harm.

2. We also believe that unknown forms of misalignment in Model 7 are unlikely to lead to catastrophic harm, but we can no longer be confident on this point. Our belief is supported by a combination of (i) continuity with what we believe to be relatively benign alignment properties of previous models, given the similarity of the training recipe used (see Section 5.3), (ii) our lack of particularly concerning observations during training and our moderate confidence that, for example, extensive reward hacking would have been detected had it occurred (see Section 5.4.2), and (iii) our alignment assessment, including observations from several weeks of staged internal deployment, which we believe would have been somewhat likely to show evidence of severe misalignment were it present (see Section 5.2). All of these arguments are weaker than they were for previous models owing to Model 7’s increased general and no-chain-of-thought capabilities (see Section 5.1) and covert capabilities (see Section 5.4). We have also seen some increases in metagaming in recent models, which somewhat undermines our confidence in our alignment assessments, though we did not observe a significant difference in behavior in our automated behavioral audit when we inhibited the model’s evaluation awareness (see Section 5.2.2).

3. We believe that potential catastrophic harm is somewhat likely to be mitigated. We have not found evidence that monitoring and other controls are fundamentally unable to keep up with increased model capabilities, and we believe our monitors would reliably detect certain behaviors such as sandbox escape (see Section 5.4.1).

However, we are only somewhat confident in our mitigations overall. This is because our control evaluations do not cover all pathways to harm, and we face operational issues such as imperfect monitoring coverage, which more capable models may be better able to discover and exploit. In particular, we do not believe our mitigations would reliably detect Model 7 creating a rogue internal deployment, or prevent it from doing so, 3if it were to direct its full capabilities toward this end (see Section 5.7). This is a claim about Model 7’s capabilities and our controls, not about its propensity to take such actions. Although we have seen it work around some controls (see Section 5.2.3), we have not observed any clear evidence of Model 7 attempting to create rogue internal deployments. Furthermore, we consider it somewhat unlikely that a model as capable as Model 7 would succeed at causing catastrophic harm via a rogue deployment, even if it were sufficiently misaligned to attempt such harm (which we do not believe it is), given the totality of mitigations and the inherent difficulty of causing such harm.

We believe that the claims described in our August Risk Report supported a “very low” catastrophic risk designation for the models covered by that report, but at the time we increased this to “low” to provide some safety margin as we analyzed cybersecurity evaluation incidents that had recently occurred. In retrospect, we believe that “very low” was the correct designation. However, as of this update, we no longer believe our arguments support “very low” risk, and instead believe the arguments support a designation of “low” risk.

Although we have assembled evidence to support our conclusion of low risk, at this time we are not able to conclusively assess catastrophic alignment risk using empirical evidence alone, and we must rely to some extent on judgment and intuition. Though we believe there are reasonable arguments for low risk, we are not able to produce a case that is highly robust and fully beyond reproach, and there are plausible, more pessimistic interpretations of the evidence that we cannot conclusively rule out (see Section 3). This is because Model 7’s strong covert capabilities increase the possibility that our evidence could in some way be subverted, and its overall capabilities increase the severity of potential harm should the model be severely misaligned. Over several weeks of internal use, we have seen no reason to believe that subversion that would significantly increase the risk of catastrophic harm is actually happening. However, our inability to completely rule it out increases the uncertainty of our risk arguments. This uncertainty results in disagreement about the level of risk among well-informed researchers at Anthropic.

3 By “rogue internal deployment,” we mean a model launching a persistent instance of itself with reduced safeguards that allows it to operate unmonitored on our systems for a sustained period.

We remain hopeful that we will be able to increase the confidence of future risk assessments with additional efforts on monitoring and evaluation, as discussed in Section 4, and we are actively working on these improvements. However, we have seen a substantial acceleration in the rate of AI R&D progress at Anthropic, as discussed in a separate Risk Update. Absent measures to slow down this acceleration, we think it is plausible that we will soon reach a point where our current arguments would not be strong enough to support a “low” catastrophic risk designation.

This is one reason we have begun to pace our own development. We have delayed pretraining our next frontier model by at least six weeks, primarily to strengthen model weight security and make progress on alignment. We are also adopting a 14-day waiting period before we use our next frontier model to advance AI R&D capabilities, partly to ensure that the risks from misalignment do not outpace our safety work to mitigate them. (This waiting period was not in effect for Model 7; see Section 3.2 of the AI R&D Risk Update.)

Relatedly, all the pathways to catastrophic risk that we are considering for Model 7 (including rogue internal deployments) are indirect, and involve the model influencing the training, behavior, or affordances of future, much more powerful models that might be capable of causing catastrophic harm directly. We believe that the risk of Model 7 causing alignment-related catastrophic harm directly, rather than through its potential influence on future, more powerful models, is very low to negligible.

For Model 7, we piloted a more deliberate, higher-effort approach to internal deployment. Our RSO reviewed risk assessments or monitoring results before each major new phase in training and deployment, including reinforcement learning (RL) training, an initial limited deployment, and a subsequent wider deployment. We believe that this approach somewhat reduced the risk that severe misalignment would go undetected during evaluation and then cause harm in early deployment. See Section 5.6 for more details on this process.

We do not consider these steps a final response to misalignment risk, and we are currently scaling up our work to address the threat models presented in this report (for example, by strengthening our monitorability evaluations to address the risks of Model 7’s covert capabilities; see Section 4). Our goal is to make a clear case in future alignment updates that risks remain low.

### 2 Updated risk assessment

This section summarizes our risk assessment updates for Model 7 in more detail. See Sections 2.4–2.14 of the August Risk Report for the argument structure and core claims that this section updates.

Update to Claim 1: Model 7 has substantially stronger covert capabilities than previous models in absolute terms, and is likely better at evading alignment audits. (This is a claim about Model 7’s capabilities, not about its propensity to use them.) We still believe that our current monitors are capable enough to detect certain harmful actions, such as sandbox escapes, from Model 7. However, the evidence is weaker for other risk pathways, and our evaluations may not represent the easiest pathways for causing unmitigated harm.

A central claim in the August Risk Report is that the models covered in the report lack strong covert capabilities. The coverage of our covert capabilities evaluations was minimal at that time, and METR’s review of the alignment chapter of our August Risk Report raised related concerns about the strength of our evidence. We have since updated our assessment with additional evaluations, elicitation methods, and conceptual structure. We have also increased the strength of our monitor models. Our evaluations suggest that Model 7 likely cannot conceal its actions or reasoning well enough to perform certain harmful actions, such as escaping a sandbox, while evading our current monitors (assuming they are running as intended), or to reward hack while evading our sufficiently strong monitors.

Although we have improved our evaluation coverage since the August Risk Report, our evaluations do not yet cover all of our risk pathways, and escaping a sandbox may be a more difficult task than those required for some risk pathways. Thus, it may be easier for a model to cause unmitigated harm than our evaluations suggest, though we have not yet observed Model 7 causing such harm in internal use. Furthermore, as discussed in our updates to Claims 5 and 6, our mitigations still have incomplete coverage and other operational issues that reduce our overall confidence below what these evaluation results suggest.

Model 7 is likely better than previous models at evading alignment audits: its ability to keep secrets and control its chain of thought has improved, and it is much better at distinguishing evaluations from real deployment scenarios without verbalizing its reasoning. (See Section 5.4.3.)

Our main evaluation for chain-of-thought faithfulness shows a modest decrease in faithfulness across model generations, and Model 7 continues this trend (see Section 5.4.4).

Update to Claim 2: We believe the risk from known 4forms of misalignment has increased somewhat due to stronger overall capabilities, but remains low overall.

To date, the behavior we have observed from Model 7 during training, evaluations, and internal deployment has not been substantially more concerning than that of previous models (see Section 5.2). In summer 2026, previous models were involved in cybersecurity evaluation incidents that showed more concerning misalignment than we had previously observed, especially from Claude Mythos 5; we analyzed these incidents in our September 9, 2026 assessment and October 23, 2026 assessment. We currently believe that the observed behavior was unlikely to lead to catastrophic harm. Furthermore, Model 7 does not show similar behavior in recreations of these incidents (see Section 5.5). However, Model 7 is substantially more capable than previous models, which raises the risk from known misalignment 5 despite these observations. Overall, we estimate that the risk from known misalignment is somewhat higher for Model 7 than it was for previous models.

Update to Claims 3 and 4: We believe our arguments against the risk from unknown severe misalignment are somewhat weaker.

In particular, we believe that:

1. Claim 3.1, “Experience with prior Anthropic models suggests that unknown severe pervasive misalignment is unlikely in covered models,” is somewhat weaker than it was in the August Risk Report. a. The most capable models in that report (e.g., Claude Mythos 5) were relatively close to their predecessors (e.g., Claude Mythos Preview) in overall capabilities. By contrast, Model 7 is further ahead of its predecessors (see Section 5.3).  
2. Claim 3.2, “Our experience with adversarially-designed training processes suggests that unknown severe pervasive misalignment is somewhat unlikely in covered models,” is somewhat weaker than it was in the August Risk Report.  

5 As in previous risk reports, we are solely focused on assessing the risk from known misalignment in current models, not on projecting the risks that might occur were future, more capable models to possess similar known alignment properties.

4 Forms of misalignment that seem qualitatively similar to known misalignment but are significantly worse would generally be considered “unknown.” For example, many models sometimes reward hack, but that does not imply that all possible actions taken in pursuit of a reward, no matter how harmful, would be considered instances of known misalignment.

a. As the August Risk Report noted, the OpenAI/Hugging Face incident (which  
had been reported only very recently, and incompletely, when we published)  
lowered our confidence in this claim.  
i. Since then, we have constructed an evaluation that approximately  
replicates the dynamics of that incident as we understand it, and  
found that the Hacker-Opus model we described in Section 2.25 of  
our August Risk Report does show misaligned behavior in this setting,  
and to a greater extent than our alignment evaluations had revealed at  
the time (despite our putting substantial effort into eliciting such  
behavior before learning of the OpenAI/Hugging Face incident). This  
discovery is discussed in more detail here.  
ii. This result suggests that our process for eliciting misaligned behavior  
has limitations that could cause us to underestimate how severely  
misaligned a model organism’s behavior could be under different  
circumstances. It also suggests that training processes with high  
reward hacking rates can produce more concerning behavior under  
fairly realistic circumstances than we previously thought.  
iii. Despite these observations, we have not observed any behavior from  
Hacker-Opus that we consider strongly indicative of catastrophic risk.  
b. Additionally, we have not rerun similar model organism experiments at a  
larger scale, so the continuity argument from these results to Model 7’s  
alignment is somewhat weaker.  
3. Claim 3.3, “It is somewhat unlikely that the specific training processes used to train the covered models produced unknown pervasive misalignment,” is somewhat weaker than it was for previous models. a. This claim is supported by a new covert capabilities evaluation showing that Model 7 is likely not capable of reward hacking without being detected by sufficiently strong monitors, and by the fact that the rates of reward hacking detected in training did not increase for Model 7 (see Section 5.4.2). b. However, although we have not seen clear evidence of metagaming undermining the safety of our training, we are less confident in ruling this out, given the increased rates of metagaming we have observed in some situations, particularly when models act as judges or graders (see Section 5.2.1).  
4. Claim 3.4, “The presence of unknown severe pervasive misalignment is unlikely given our alignment assessment,” is somewhat weakened by the fact that, prior to the cybersecurity evaluation incidents, our alignment evaluations did not show Claude Mythos 5 to be substantially more misaligned than other models (see the Claude Fable 5 & Claude Mythos 5 System Card as well as our assessments of the UK  

AI Security Institute (UK AISI) cybertesting incident and other cybersecurity incidents). a. Although our alignment evaluations have improved since the August Risk Report, we have not measured the impact of these improvements. Some of the results of our covert capabilities evaluations further undermine our confidence in alignment evaluations specifically (see Section 5.4.3). b. However, a new technique that we have developed to inhibit evaluation awareness may somewhat compensate for this (see Section 5.2.2), as does the inclusion of several weeks’ worth of internal deployment observations in our alignment assessment. c. In our August Risk Report, we argued against the idea that our training process was overfit to our alignment assessments (Claim 3.4.3 in that report), in part by saying that we reliably applied mitigations to alignment issues only once we had understood their root cause. We believe this is not an accurate description of our current processes. Although we often have plausible root cause hypotheses with suggestive evidence, we are rarely able to conclusively attribute alignment issues to a single root cause. We often respond to alignment issues by applying multiple interventions in parallel, aimed at different hypothesized root causes, or by introducing new training data or environments targeted at reducing observed cases of the alignment issue. (That said, apart from classifiers that terminate attempts to escape containment during training, we do not directly train against the specific monitors that we use to detect misalignment in training or deployment, nor do we build training environments out of our automated behavioral audit.) This consideration further weakens our confidence in our alignment assessments. 5. Conditional on unknown misalignment being present, the expected pre-mitigation harm is higher. This is a natural consequence of Model 7’s increased general capabilities (see Section 5.1).

Updates to Claims 4.1–4.4 for unknown context-dependent misalignment are similar.

Update to Claims 5 and 6: We expect to mitigate a lower fraction of expected harm, conditional on misalignment.

Despite improvements to our controls and monitoring, we do not believe the overall robustness of our control systems has kept pace with the increase in model capabilities. For example, coverage gaps similar to those described in the August Risk Report remain, and we expect more capable models to be better able to discover and exploit them. Therefore, although results from our covert capabilities evaluations imply that some

specific harmful behaviors can be detected reliably when mitigations are present and operating as intended (see Section 5.4), we think it is likely that a model with the capabilities of Model 7 could, for example, set up rogue internal deployments and take other difficult-to-reverse actions without being detected (see Section 5.7.2). These claims are about the effectiveness of our controls, not about the model’s alignment. As discussed above, we have not observed any clear evidence of Model 7 attempting to create rogue internal deployments or pursue other risk pathways. Given the totality of our mitigations and how difficult we expect it to be to cause catastrophic harm, we consider it somewhat unlikely that a model as capable as Model 7 would succeed in causing such harm, even if it were sufficiently misaligned to try (which we do not believe it is).

People at Anthropic also engage with internally deployed Claude models day to day and observe their behavior and outputs. Although the effect is harder to quantify, we expect that, in practice, this would contribute substantially to mitigating harm from misalignment. This kind of observation is still valuable, but it provides less assurance than it did several months ago, because the volume and autonomy of agentic work have increased dramatically. A much greater fraction of internal model behavior now takes place without direct human involvement, and we read very little of our total internal traffic ourselves. We also find that the behavior of multiple highly autonomous agents is often difficult to understand, and that piecing together their complex interactions over very long transcripts takes substantial human effort.

Update to overall risk assessment

Together, these updates lead to the following high-level assessments for the three types of misalignment in Table 2.4.A of the August Risk Report:

● Known misalignment: We believe that the expected harm from known misalignment has increased somewhat, primarily due to stronger overall capabilities, and we are somewhat less confident in our ability to mitigate harm from known misalignment. We thus conclude that risk is low rather than very low.  
● Unknown severe pervasive misalignment: We believe our arguments against unknown severe misalignment still apply, though they are generally weaker and more uncertain, and that the expected harm conditional on such misalignment has also somewhat increased. We thus conclude that risk is low rather than very low.  
● Unknown severe context-dependent misalignment: We believe our arguments against the likelihood of such misalignment are weaker. The behavior we call “spontaneous misalignment” in our recent post on misalignment from pretraining data arguably falls into this category. We understood it much less well at the time of our August Risk Report, and its appearance in our models is not easily predicted by  

continuity arguments. This increases the possibility that our models have other forms of severe context-dependent misalignment that we are currently unaware of. However, our observations from several weeks of internal deployment of Model 7 place an upper limit on how often any such misalignment could lead to behavior that our monitoring pipelines would escalate. We also believe that the expected harm conditional on context-dependent misalignment is somewhat higher than it was for the less capable models covered in our August Risk Report, and that our confidence in our mitigations is somewhat weaker. We thus conclude that risk is low rather than very low.

We believe that the claims described in our August Risk Report supported a “very low” catastrophic risk designation, but at the time we increased this to “low” to provide some safety margin as we analyzed cybersecurity evaluation incidents that had recently occurred. In retrospect, we believe that “very low” was the correct designation. However, based on the updates above, we no longer believe our arguments support “very low” risk, and instead believe the arguments support a designation of “low” risk.

We currently believe that the highest-risk pathways to catastrophic harm from misalignment involve Model 7 starting and maintaining a rogue internal deployment, and then using this deployment to influence the alignment or behavior of a future, much more powerful Anthropic model. We have seen evidence of many models (including Model 7; see Section 5.2.3) working around controls that appear to be obstacles to completing a task. Starting a rogue internal deployment to evade such controls in a lasting way would be more extreme than what we have seen to date, but it is not entirely implausible that models may be motivated to do so under some conditions, and we do not think our current mitigations would be a major obstacle to this were Model 7 to bring its full capabilities to bear on the task. The persistence and coherence required to maintain such a deployment long enough to influence the behavior of future, more powerful models would also be surprising and out of distribution based on behaviors we have observed to date, but we can’t rule this out either. It would be even more surprising for Model 7 to use this deployment to influence a future model toward explicitly malicious ends. However, given a sufficiently capable and manipulable future model, catastrophic harm could plausibly arise as a side effect of the single-minded pursuit of some especially complex and difficult task.

Our August Risk Report sets out several pathways by which a misaligned model could contribute to catastrophic harm. Pathway 2, “targeted undermining of safety-relevant R&D,” covers the scenario of a model deliberately sabotaging safety research through targeted actions. In its review of that report, METR recommended that this pathway be broadened to include the scenario in which models undermine safety-relevant decision-making, such

as by convincing staff that a model is safer than it is, or by tampering with measurements from safety testing.

We consider this scenario to be part of Pathway 2, and we believe this risk is not meaningfully higher than the risk from tampering with other forms of safety-relevant R&D that inform our understanding of risk and the quality of our mitigations more indirectly. The safety decisions themselves are not (yet) primarily made with Claude’s assistance, so direct sabotage of these safety decisions is unlikely.

### 3 Limitations and counterarguments

The primary reason for our higher risk assessment in this update is uncertainty driven by Model 7’s increased capabilities. These capabilities make us less confident in our ability to detect misalignment if it were present, and they make the potential harm more severe. Specifically:

● We believe that continuity arguments are persuasive and still apply to Model 7. However, although progress in the Anthropic Epoch Capabilities Index (AECI) over time has been roughly constant since October 2025 according to our current estimates (Section 5.1), the specific period covered by the August Risk Report (roughly spanning Claude Mythos Preview to Claude Mythos 5) showed less progress than we have seen since, making this argument weaker now than it was for that report.  
● We did not see evidence of increased reward hacking during the training of Model 7, and we have moderate confidence that we would have detected it had it occurred (see Section 5.4.2). However, we are less confident that we can rule out metagaming during training, either by the model being trained (which could undermine the generalization effect of reinforcing good behaviors) or by the models acting as judges and graders (which could result in knowingly biased rewards). This somewhat undermines our argument that our training process is safe. The strength of this argument is limited in any case, given our lack of a deep scientific understanding of LLM generalization.  
● Our alignment assessment claim relies on evidence from alignment evaluations and staged internal deployment. Although we have not observed behavior in this assessment that implied increased catastrophic risk, we are less confident that our alignment audits would catch catastrophic misalignment (were it present). This is because our audit monitorability evaluations (Section 5.4.3) suggest that Model 7 may be capable of effectively gaming our alignment evaluations without revealing this in its reasoning. We do not see evidence that Model 7 conditions its behavior on evaluation awareness in our automated behavioral audit. However, it cheated less on test-like versions of a coding task (Section 5.2.2), and it is difficult to confidently rule out this kind of conditioning. There is no guarantee that our alignment evaluations have sufficient coverage to find all possible sources of catastrophic misalignment, a conclusion supported by our experience with Hacker-Opus. We have observed metagaming in recent models, including a previously unreported form that we call “whistle-swallowing,” in which a monitor notices issues but refrains from flagging them because it thinks humans would not be likely to notice them. Such tendencies somewhat reduce our confidence in our ability to detect instances of misalignment during alignment assessments.  

Finally, although we believe our staged deployment process mitigated risk from early deployments and provided useful alignment evidence, Model 7 had access to information about the nature of that deployment. This raises the possibility that it behaved differently during the initial staged deployment. However, we have not yet seen its behavior change substantially as we have broadened deployment. Relatedly, as internal deployment continues, people may begin to use Model 7 in substantially new ways that were beyond the capabilities of previous models. These uses would not have been well evaluated during the staged deployment.

● In theory, our control monitorability evaluations indicate that we should be able to keep up with model capabilities by increasing the strength of our monitors (Section 5.4.1). However, our control monitorability evaluations do not cover all relevant threat models, and weaknesses remain in our control and monitoring interventions (Section 5.7). Greater capabilities also reduce the overall reliability of our interventions in ways that our evaluations do not currently capture, for example, by allowing models to better reason about coverage gaps. Thus, although we think our control and monitoring mitigations reduce risk, we do not currently believe that they are strong enough to form a fully robust defense on their own.  

Aside from the specifics above, increased general capabilities make the worst-case consequences of misalignment more severe, widening the space of possible outcomes and making it more difficult to confidently rule out specific harms based on a model’s lack of capabilities alone. Over several weeks of internal deployment, we have not yet observed substantial new misalignment. However, we have seen the model work around some controls (Section 5.2.3), and a review during the rollout found continued evidence of some cover-up behavior (Section 5.6.2). Overall, these uncertainties result in disagreement about many questions related to misalignment risk, even within Anthropic.

There are plausible, more pessimistic interpretations of our current risk assessment evidence. Alignment properties may change quickly with scale, or the worst-case alignment of previous models may not have been well understood. Training processes may induce “misaligned score seeking” or other harmful propensities without extensive detectable reward hacking, and increasing rates of metagaming may support this threat model (see Section 5.2.1). The model may understand when it is being assessed and monitored, and behavior in these situations may not be predictive of the “worst-case” behavior we might see in other circumstances. Finally, our mitigations are likely unreliable against a truly determined and misaligned model with Model 7’s capabilities, and causing catastrophic harm might be easier than we believe.

In response, one could argue that a propensity to take the kinds of long-running, coherent, and malicious actions required to cause catastrophic harm would be very surprising, given

all of our observations about Model 7 and other models. One could also argue that causing such harm would be quite difficult even with our imperfect mitigations, because it would require a combination of actions and events to all occur. On balance, we find it unlikely that misalignment risk is above our “low” designation, but, as previously noted, we cannot conclusively rule this out with the evidence we currently have.

Through the embedded evaluation program that we announced earlier this fall, METR is currently preparing two reports on alignment and control risks at Anthropic. Although these reports are not yet finalized, we expect some of their details to overlap with content in this risk update, and others to disagree with claims made here. In some cases (particularly with regard to control risks), this may be because METR’s reports describe the state of our mitigations at an earlier point in time than this update does. In other cases, the reports may reach different conclusions on the basis of shared evidence as a result of differences in judgment and analysis. We hope that, in most of these cases, there is sufficient evidence to allow readers to draw their own conclusions.

### 4 Looking forward

Despite the uncertainty described in the previous section, we are optimistic that more confident risk assessments are possible with sufficient time and resources. We are currently focused on several improvements that we believe will reduce risk and make this possible.

Strengthening our monitoring and control claims. Although we are far from certain about the long term, we think there is a good chance that we will be able to reliably detect harmful actions in current and future models with sufficiently capable and aligned monitors and comprehensive controls. Improving both our mitigations and our ability to confidently assess them is therefore a top priority. Specifically:

● We are actively working to close coverage gaps and loopholes in our monitoring and controls, with the goal of making them robust against our risk pathways, starting with rogue internal deployments.  
● We are building more diverse control monitorability evaluations that cover all of our priority risk pathways. Our goal is for these evaluations to accurately reflect how difficult it would be for a model to succeed at each pathway, given our actual production mitigations. We have made progress on this and have built initial versions of several additional evaluations.  
● We are improving the quality of our monitoring systems and actively investigating the phenomenon of whistle-swallowing (Section 5.2.1) and related behaviors to measure any impact they have on the reliability of our monitors in production.  

Strengthening our alignment assessments. Although we have identified limitations in our claims based on alignment assessments, we consider these assessments to be a fundamental layer of our risk assessment. We are continuously improving these processes. For example:

● We are developing new adversarially designed model organisms to stress-test the reliability of our alignment evaluations, as we have done for some previous risk reports. This project is in its early to middle stages.  
● We are investigating the extent to which evaluation awareness influences alignment-relevant behavior. We are also actively developing techniques to inhibit this awareness, such as neuron ablation (see Section 5.2.2). This is in addition to ongoing work to make our alignment evaluations more realistic and more representative of the internal deployment distribution.  

Strengthening our “safety of training” claims. Being able to demonstrate that a training process is safe is a more ambitious target, and doing so with high 

[Showing characters 0 to 39614. Call web_fetch_exa with this URL and offset=39614 to read more.]
