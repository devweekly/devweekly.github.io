---
title: "Advancing Claude in healthcare and the life sciences"
published: 2026-01-11
source: anthropic.com
content_type: news
source_url: https://www.anthropic.com/news/healthcare-life-sciences
date_evidence: "Published Jan 11, 2026."
content_status: partial
captured_at: 2026-12-18
---

Author: Mike Reagin

Advancing Claude in healthcare and the life sciences \ Anthropic

# Advancing Claude in healthcare and the life sciences

Published

Jan 11, 2026

In October, we announced Claude for Life Sciences, our latest step in making Claude a productive research partner for scientists and clinicians, and in helping Claude to support those in industry bringing new scientific advancements to the public.

Now, we’re expanding that feature set in two ways. First, we’re introducing Claude for Healthcare, a complementary set of tools and resources that allow healthcare providers, payers, and health tech companies and startups to use Claude for medical purposes through HIPAA-ready products. We're also introducing tools to help individuals understand and navigate their personal health data. Second, we’re adding new capabilities for life sciences: connecting Claude to more scientific platforms, and helping it provide greater support in areas ranging from clinical trial management to regulatory operations.

These features build on top of major recent improvements we’ve made to Claude’s general intelligence. These improvements are best captured by evaluations of Claude’s agentic performance on detailed simulations of medical and scientific tasks, since this correlates most closely to real-world usefulness. Here, Claude Opus 4.5, our latest model, represents a major forward step:

*Claude 4.5 models evaluated with extended thinking (64k tokens) and native tool use MedCalc: Medical calculation accuracy (with Python code execution) MedAgentBench: Medical agent task completion (Stanford)

Opus 4.5 model shows improvement in accuracy against our internal evaluation of key life sciences tasks (scientific figure interpretation, computational biology, and protein understanding)

Source: LatchBio SpatialBench (Dec 2025) - 146 verifiable problems across 5 spatial problems and 7 task categories

In addition, Opus 4.5 with extended thinking improves on earlier Claude models in producing correct answers on our suite of honesty evaluations, reflecting the progress we’ve made on factual hallucinations.<sup>1</sup>

With these model improvements and our new tools, Claude is now dramatically more useful for real-world healthcare and life sciences tasks. Ultimately, it’s those real-world outcomes that have motivated our work: these tools can be used to speed up prior authorization requests so that patients can get life saving care more quickly, can help with patient care coordination to reduce the pressures on clinicians' time, and help with regulatory submissions so that more life saving drugs can come to market faster. We discuss the practical ways that Claude can be used across these industries in more detail below.

## Introducing Claude for Healthcare

#### What’s new

Connectors are tools that allow users to give Claude access to other platforms directly. For payers and providers, we’ve added several connectors that make healthcare information easier to find, access, and understand. These allow Claude to pull information from industry-standard systems and databases, meaning that clinicians and administrators can save significant time finding the data and generating the reports they need.

Claude can now connect to:

- The Centers for Medicare & Medicaid Services (CMS) Coverage Database, including both Local and National Coverage Determinations. This enables Claude to verify locally-accurate coverage requirements, support prior authorization checks, and help build stronger claims appeals. This connector is designed to help revenue cycle, compliance, and patient-facing teams work more efficiently with Medicare policy.
- The International Classification of Diseases, 10th Revision (ICD-10). Claude can look up both diagnosis and procedure codes to support medical coding, billing accuracy, and claims management. This data is provided by the CMS and the Centers for Disease Control and Prevention (CDC).
- The National Provider Identifier Registry, which allows Claude to help with provider verification, credentialing, networking directory management, and claims validation.

Since HIPAA-compliant organizations can now use Claude for Enterprise, they can also access existing healthcare-related connectors, including PubMed, which provides access to more than 35 million pieces of biomedical literature and allows Claude to quickly surface the latest research, and produce up-to-date literature reviews.

Finally, we’ve added two new Agent Skills: FHIR development and a sample prior authorization review skill. FHIR is the modern standard for exchanging data between healthcare systems, and this skill helps to improve interoperability by enabling developers to connect them faster and with fewer errors.

The prior authorization skill provides a template that can be customized to organizations’ policies and work patterns, helping with cross-referencing between coverage requirements, clinical guidelines, patient records, and appeal documents.

#### Using Claude for healthcare tasks

With these new tools, Claude can provide meaningful support for healthcare startups building new products, and for large enterprises looking to integrate AI more deeply into their operations. For example, Claude can:

Speed up reviews of prior authorization requests. These requests can take hours to review, slowing patients’ access to care they need and frustrating payers and providers alike. Reviews require working across various fragmented sources of information, including coverage requirements, clinical guidelines, patient records, and appeal documents. Now, Claude can pull coverage requirements from CMS or custom policies, check clinical criteria against patient records in a HIPAA-ready manner, and then propose a determination with supporting materials for the payer’s review.

Play video

Support claims appeals. Denied claims cost time and money for all parties. By pulling together the necessary information from patient records, coverage policies, clinical guidelines and prior documentation, Claude helps providers build stronger appeals, and helps payers to process them more quickly.

Coordinate care and triage patient messages. Claude can support care teams in navigating a large volume of patient portal messages, referrals, and handoffs. It can sort through these to identify what needs immediate attention, and to ensure that nothing gets inadvertently forgotten.

Support healthcare startups developing new ideas. On the Claude Developer Platform, startups can build new products that use Claude to reduce the time burden of healthcare administration—such as ambient scribing for clinical documentation, or tools to support chart reviews and clinical decisions.

#### Connecting personal health data

We’re also introducing integrations designed to make it easier for individuals to understand their health information and prepare for important medical conversations with clinicians.

In the US, Claude Pro and Max plan subscribers can choose to give Claude secure access to their lab results and health records. New HealthEx and Function connectors are available in beta today, while Apple Health and Android Health Connect integrations are rolling out in beta this week via the Claude iOS and Android apps.

When connected, Claude can summarize users’ medical history, explain test results in plain language, detect patterns across fitness and health metrics, and prepare questions for appointments. The aim is to make patients' conversations with doctors more productive, and to help users stay well-informed about their health.

These integrations are private by design. Users can choose exactly the information they share with Claude, must explicitly opt-in to enable access, and can disconnect or edit Claude’s permissions at any time. We do not use users’ health data to train models.

Claude is designed to include contextual disclaimers, acknowledge its uncertainty, and direct users to healthcare professionals for personalized guidance.

## Expanding Claude for Life Sciences

#### What’s new

In our initial release, we focused on making Claude more powerful for preclinical research and development (including bioinformatics, and generating hypotheses and protocols). Now, we’re expanding our focus to the clinical trial operations and regulatory stages of the development chain. We’re adding connectors to:

- Medidata, a leading provider of clinical trial solutions to the life sciences industry. Enabled Medidata Study Feasibility customers can use Claude to securely access Medidata's historical trial enrollment information as well as information about site performance.
- ClinicalTrials.gov, the US clinical trials registry. This provides Claude with information on drug and device development pipelines, as well as patient recruitment planning, site selection, and protocol design.
- ToolUniverse, which allows scientists to use a library of over 600 vetted scientific tools to rapidly test hypotheses, compare approaches, and refine their analyses.
- bioRxiv & medRxiv, the life sciences preprint servers. When connected to bioRxiv & medRxiv, Claude can access the latest research before it’s formally published.
- Open Targets, which supports the systematic identification and prioritization of potential therapeutic drug targets.
- ChEMBL, the bioactive compound and drug database, which will help Claude support early discovery work.
- Owkin, whose Pathology Explorer agent analyzes tissue images to detect cells and map tumors, designed to accelerate drug discovery and development.

These join our existing Life Sciences connectors to Benchling, 10x Genomics, PubMed, BioRender, Synapse.org, and Wiley Scholar Gateway. Our Benchling connector is now also available via Claude.ai on the web (in addition to the Claude desktop app), with secure access via SSO.

Finally, we’re adding new Agent Skills for scientific problem selection, converting instrument data to Allotrope, and supporting bioinformatics work with skills bundles for scVI-tools and Nextflow deployment. We’re also adding a sample skill for clinical trial protocol draft generation. These drafts include endpoint recommendations and account for regulatory pathways, the competitive landscape, and relevant FDA guidelines.

See the clinical trial skill in action, below:

Play video

#### Using Claude in life sciences

With this new package of tools, Claude can support:

Drafting clinical trial protocols. Claude can create a draft of a clinical trial protocol that takes FDA and NIH requirements into account and uses your organization’s preferred templates, policies, and datasets.

Clinical trial operations. Using Medidata trial data, Claude can track important indicators—like enrollment and site performance—that allow it to surface issues before they begin to affect a trial’s timeline.

Preparing regulatory submissions. Claude can identify gaps in existing regulatory documents, draft responses to agencies’ queries, and navigate FDA guidelines.

#### Our customers and partners

We’re working with a number of organizations in healthcare and the life sciences. A selection of our partners describe their experiences using Claude below:

> “ We were drawn to Anthropic's focus on AI safety and Claude's Constitutional AI approach to creating more helpful, harmless, and honest AI systems.”

Mike Reagin

Chief Technology Officer, Banner Health

> “ We've consistently been one of the first movers when it comes to document and content automation in pharma development. Our work with Anthropic and Claude has set a new standard — we're not just automating tasks, we're transforming how medicines get from discovery to the patients who need them.”

Louise Lind Skov

Director Content Digitalisation, Novo Nordisk

> “ Safety is non-negotiable in healthcare. Anthropic has been a clear leader in building models with strong safety foundations.”

Justin Norden

MD and co-founder, Qualified Health

> “ By reducing manual burden, our partnership with Anthropic will empower our teams to focus more time on high-value scientific and strategic work, accelerating our path to patient impact.”

Hisham Hamadeh

Senior Vice President, Global Head of Data, Digital & AI, Genmab

> “ Claude is integral to Sanofi's AI transformation and is used by most Sanofians daily. We're seeing efficiency gains across the value-chain. This collaboration with Anthropic augments human expertise to deliver life-changing medicines faster and more efficiently to patients worldwide.”

Emmanuel Frenehard

Chief Digital Officer, Sanofi

> “ We chose Claude, powered by Anthropic, for the strength of its model and its reputation for responsible AI. That balance of performance plus trust was a decisive factor.”

Kyna Fong

CEO & Co-Founder, Elation Health

> “ Opus 4.5 is an incredible model and a great choice for computational biology. The model is excellent at coding, reasoning about biology, and understanding scientific figures.”

Andrew White

CTO, Edison 

[Showing characters 0 to 12990. Call web_fetch_exa with this URL and offset=12990 to read more.]
