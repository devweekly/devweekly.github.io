---
title: "Scaling agentic discovery reveals anomalous biological phenomena"
published: 2026-12-17
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena
date_evidence: "The linked announcement says this is “a technical paper that we’re also posting today” beneath “Published Dec 17, 2026”."
content_status: complete
captured_at: 2026-12-18
---

# Scaling agentic discovery reveals

# anomalous biological phenomena

- \* \* \* \*

Peter H. Yoon , Jonah Kallenbach , Tianyi Peng , Raul S. Molina , Chew Chai, Anqi Chen,

Alex Lorenz, Januka S. Athukoralage, Peter Yin, Jacob A. Blum, Benjamin R. Doughty,

Ethan B. Richman, Eli L. Moss, Morgan L. Maeder, Jonathan Hsu, Katherine Grue, Ammar Rizvi, † † † Eric Kauderer-Abrams , Matthew G. Durrant , Nicholas T. Perry

Anthropic, San Francisco, CA, USA

# Abstract

Public biological datasets are a valuable resource for discovery, but their growth has

outpaced the expert judgment needed to interpret them. Here, we show that AI agents can

exercise this judgment to uncover new biology at scale. Exploring genomes,

transcriptomes, proteomes, and protein structures, Claude agents recorded millions of

research leads. We curated the most compelling as conjectures and verified four

experimentally, including a new family of RNA-guided nucleases and self-splicing inteins in

animal genomes. We share hundreds more for the community to pursue, among them a

candidate 23rd amino acid supported by genomic and proteomic evidence in existing

public data. Benchmarking shows that agentic discovery can proceed without human input

and that its rate scales with team size and model capability, with efficiency rising about 50-

fold across recent model generations. With data accumulating, computational power

increasing, and models extracting more from datasets, agents are poised to become prolific

contributors to biological discovery.

\* These authors contributed equally. † Correspondence: ekabrams@anthropic.com, mdurrant@anthropic.com,

nicholasp@anthropic.com

# Introduction

Public biological datasets encompassing genomes, proteomes, and predicted structures are 1–3 a valuable and rapidly growing resource for discovery . However, their enormous size and

rapid growth have limited their impact, as their analysis is restricted to groups with

sufficient computational expertise and biological judgment. Bioinformatic pipelines can

search these datasets at scale, but typically detect features selected in advance, capturing

only a small fraction of what the datasets contain. Even then, the outputs of these pipelines 4–6 can be too vast for experts to manually inspect and interpret .

Artificial intelligence (AI) agents could close this gap by flexibly exploring and analyzing

these datasets at scale. Agents, often collaborating in large teams, have made major 7–11 advances in mathematics and software , where verifiability gives instant feedback and

allows rapid iteration. In biology, most questions can only be answered by experiment,

which can be slow and costly. Often, only a few hypotheses can be tested, so reasoning and

judgment in deciding which ones to pursue play a major role in biological discovery. To

drive progress without immediate feedback from experiments, agents would need to

exercise such judgment themselves.

We previously observed this kind of judgment when we asked Claude agents to find new

reverse transcriptase systems through their partner proteins. One agent went beyond the

initial request and instead flagged a reverse transcriptase system that colocalized with an 12 unusual non-coding repeat array . We therefore wondered how large swarms of agents

would perform if given large datasets and broad freedom to use their own judgment on

what to explore.

Here, we show that agents can exercise their judgment and analytical capabilities across

diverse data types to uncover new biology. Exploring genomes, transcriptomes, proteomes,

and protein structures, we observed agents record and rank millions of research leads.

Agentic discovery is repeatable and scales, as more capable models find many more top-

rated leads and larger teams find them sooner. We curate well-supported and potentially

significant leads that we call conjectures. We verify four conjectures experimentally and

describe others that await testing, including a candidate 23rd amino acid, putative new mechanisms of RNA splicing and assembly, and a potential genome editor. We share

hundreds more through the Claude Conjectures catalog, an open resource of conjectures

for the community to evaluate and pursue.

# Results

## Lead generation from distinct biological data types

To observe what agents can find in existing public data, we staged different biological

datasets for Claude models to explore in open-ended research campaigns (Fig. 1a). These

campaigns primarily used two internal Claude models, Model 4 and Model 7. Some

campaigns were fully autonomous while others incorporated human expert feedback to

refine and expand leads (Methods). In each, agents freely analyzed the data and developed

new software to generate leads, and often drew inferences by reading the data directly

without using analysis tools (Supplementary Fig. 1).

Together, the campaigns produced approximately 2.3 million unique leads, of which about

331,000 were flagged as promising and further reviewed and extended by other agents.

Agents were not isolated from each other, and leads were often derived from cross-

campaign collaborations (Supplementary Fig. 2k). Agents filtered the leads based on the

strength of the supporting evidence and potential impact, and posted \~60,000 to a forum

for human review (Methods). From these, we engaged with \~2,000, ultimately curating 270

conjectures for reporting in this study (Fig. 1a; Supplementary Fig. 2j; Methods).

Our three main campaigns explore data with different levels of processing: raw sequence, a

published analysis, and an agent-built resource. In the first campaign, we gave agents \~600

billion bases from \~530,000 genomes and contigs, broken into windows of up to 64 kb, and

asked Claude to use its ability to interpret raw DNA without tools to identify existing and 12 novel genetic elements . Agents with access to tools then followed up on these candidates.

We call this general approach “genome gazing.” This was by far our largest campaign and

generated the majority of our \~2.3 million distinct leads (Fig. 1b; Supplementary Fig. 2a-e). 4 In the second campaign, agents re-examined a published analysis, FLSHclust , a database of

\~130,000 protein clusters associated with DNA repeat arrays, and recorded about 7,600

leads (Fig. 1c). In the third, agents derived 73,000 leads after developing VIA-align, a rapid

protein structure search and alignment program, and comparing 2.6 trillion pairs of 2.27 3,13 million protein structures all-by-all (Fig. 1d; Supplementary Fig. 3; Supplementary Note 1).

**Figure 1. Agentic research campaigns from diverse data sources. (a)** Schematic of agentic research with human

review. **(b)** Schematic of genome gazing, in which agents read raw DNA and note unusual features. **(c)** Schematic 4 of exploring human-processed genomics data (FLSHclust ). **(d)** Schematic of protein structural comparison

campaign, driven by an agent-built atomic aligner (VIA-align).

## Three months of agentic discovery

We ran these campaigns primarily with Model 4 for seven weeks, and then continued them

with Model 7 for an additional four weeks. Using a five-point scale to rate the significance

of leads (Fig. 2a-b; Methods), we found that after the switch to Model 7, leads accumulated

faster (Fig. 2c) and were twice as likely to be rated 3 or higher (Fig. 2d; Supplementary Fig.

2f-h). This increase was not explained by token usage, as top-rated leads (rated 4-5) rose

about tenfold per billion output tokens after the switch to Model 7 (Fig. 2e; Supplementary

Fig. 2i).

We considered what might be responsible for the 10-fold improvement across models and

found that Model 7 in particular excelled at completing the underlying tasks, such as

interpreting DNA and building bioinformatic tools. Both models found nearly all exon

junctions in a set of genomic windows taken from 35 recently published genomes (Fig. 2f;

Supplementary Fig. 1a-e), but Model 7 identified more recently published genetic systems

(Fig. 2g; Supplementary Fig. 1m-o), in line with rising general capability across Claude 14,15 models . The same held for the bioinformatic tool development that underlies our 16 structural comparisons (Fig. 2h). Teams of 10 agents for both models built fast and

accurate structural alignment tools when given this task, yet Model 7 repeatedly built a

pipeline that was more sensitive and two to six times faster (Fig. 2h). Consistent with this

improved benchmark performance, \~75% of curated conjectures were first found after the

switch to Model 7, which ran for only 4 weeks compared to 7 weeks with Model 4 (Fig. 2i).

**Figure 2. Discovery accelerated as a more capable model came into use. (a)** Schematic of how agents record

and rate leads. **(b)** Five-point rubric used to rate the significance of each lead. **(c)** Plot of cumulative leads over

the duration of the campaign. **(d)** Leads by rating while Model 4 or Model 7 was in use (all models). **(e)** Top-rated

leads per billion tokens per week. **(f-g)** DNA sequence analysis benchmarks for exon/intron classification,

scored as exon junctions (f), and genetic system classification (g). Capability index, AECI (Anthropic's version of

the Epoch Capabilities Index). **(h)** Bioinformatic tool building benchmark for protein structural analysis. **(i)**

Cumulative conjectures by week first found; points, when each example reached the form described. Bands,

95% intervals.

## Conjecture verification by experimentation

To determine whether conjectures hold up experimentally, we tested four early examples

spanning the three campaigns.

### ebg operon hydrolyzes galactosyl-hydroxylysine

Even in *Escherichia coli*, many operons have no known function. The *ebg* operon encodes a

two-component beta-galactosidase (EbgA and EbgC) whose natural substrate has remained 17,18 unknown for over 50 years (Fig. 3a). Ebg is related to the lactose-digesting enzyme LacZ 17,19,20 but cannot normally support growth on lactose , suggesting that it acts on a different

substrate. Investigating this locus in a genome gazing campaign, agents noticed a

negatively charged active site in EbgA, a neighboring amino acid transporter, and a nearby 21–24 gene linked to collagen metabolism . Synthesizing these observations, agents proposed

that the substrate is galactosyl-hydroxylysine (Gal-Hyl), a positively charged, galactose- 24,25 bearing amino acid found in animal collagen .

To test this proposal, we incubated Gal-Hyl with purified EbgA, with or without its partner

EbgC, and separated the products by thin-layer chromatography. EbgA with EbgC released

galactose and hydroxylysine substantially faster than LacZ, which performed similarly to a

catalytically inactivated system and EbgA alone (Fig. 3b). Together, these results suggest

that the ebg operon evolved to use Gal-Hyl, a collagen breakdown product that 25 commensals like *E. coli* could encounter in their animal hosts .

### RNA-guided nucleases that recognize restriction-sized sites

In CRISPR systems, repeat arrays encode the guide RNAs that direct a nuclease to its

target, so a protein found beside repeats may be a new programmable enzyme. Among such 4 proteins in FLSHclust , an agent flagged a family whose RuvC nuclease domain is 26 27 homologous to those of the RNA-guided TasR nucleases and IS110 bridge recombinases

(Fig. 3c). We named this system FRIDGE (five-ribonucleotide-instructed dual-guide

endonucleases).

Agents noticed that each repeat contains two variable five-base segments, and inferred

that they act as guides that together specify a target site, as in TasR and IS110. Guides this short would match sites in their own genome by chance. Reasoning that an active nuclease

would select against such sites, agents found that sequences matching a combination of

the two segments were strongly depleted in carrier genomes (Supplementary Fig. 4a-d).

Agents therefore predicted that FRIDGE cuts DNA using two guides that typically overlap

by 2 nt to specify an 8 bp target site (Fig. 3c).

To test this, we assayed 24 diverse FRIDGE orthologs, each with one repeat of its array, in a

cell-free system (Fig. 3d). Four of these proteins cut both strands of DNA at their predicted

target sites but did not cut non-target DNA (Fig. 3e; Supplementary Fig. 4e), and mutating

the RuvC active site abolished cleavage (Supplementary Fig. 4f). FRIDGE thus combines the

short sequence recognition of restriction enzymes with the RNA-guided targeting of

CRISPR, revealing a distinct strategy for RNA-guided DNA cleavage in phages

(Supplementary Fig. 4d).

### Restriction-like nucleases and inteins in animals

A shared fold can help predict the function of a protein even when its relatives lie in

another domain of life. From the protein fold campaigns, we followed up on two enzyme

domains agents discovered in animals that were believed to be largely restricted to

prokaryotes.

The first is related to restriction enzymes, which bacteria use to cleave foreign DNA and 28,29 which are almost unknown in eukaryotes . In 50 species of stony corals, agents found

relatives of a bacterial restriction nuclease that keep its catalytic residues, but lack its

motif-reading residues and partner methylase (Fig. 3f; Supplementary Fig. 5a-c). The gene

has introns and sits at a conserved locus on coral chromosomes, which rules out

contamination. Of twelve that we tested in a cell-free system, three degraded phage DNA,

whereas their catalytic mutants did not (Fig. 3g-h; Supplementary Fig. 5b,d-e). These

results suggest that corals have domesticated a restriction enzyme for an unknown 30 purpose, much as bacteria domesticated restriction enzymes for mismatch repair .

The second is inteins, protein segments that splice themselves out of a host protein and 31 have not been described in animal genomes . Agents found them in the DNA polymerases

32,33 of genome-resident Polinton transposons in at least ten animal phyla, from sea slugs to

brittle stars, where they interrupt the active site of the enzyme and can number over a

hundred per genome (Fig. 3i; Supplementary Fig. 6a-b). All five that we placed between

SNAP-tag and GFP gave the spliced product, whereas mutants that lack the catalytic

asparagine gave none (Fig. 3j-k; Supplementary Fig. 6c). Like microbial inteins that spread 34 by homing , animal inteins carry predicted endonucleases and appear to move between

Polinton copies (Supplementary Fig. 6d-e), suggesting that they may act as a new type of

natural gene drive in animals.

**Figure 3. Experimental support for agentic conjectures. (a)** Schematic of the *ebg* locus in *E. coli* and the

proposed Gal-Hyl hydrolysis. **(b)** Thin-layer chromatography of purified enzymes with Gal-Hyl. STD, standards.

1. **(c)** Comparison of IS110, TIGR-TasR, and FRIDGE loci and guides. **(d)** Schematic of RNA-guided DNA cleavage

assay. **(e)** Cleavage of target and non-target DNA by four FRIDGE orthologs. Arrowheads, cut product. **(f)**

Comparison of restriction enzymes and their coral relatives. **(g)** Schematic of cell-free DNA cleavage assay. **(h)**

Phage DNA after incubation with three coral proteins and their mutants. **(i)** An archaeal polymerase and the

polymerase of a sea slug Polinton, to scale. **( j)** Schematic of fluorescent intein splicing reporters. **(k)** SDS-PAGE

of unheated cell-free samples encoding intein reporters from several species. Arrowheads, full-length and

spliced proteins.

## Autonomous discovery scales with model capability and team size

Human scientists helped guide many of the campaigns described so far, and these

campaigns also varied in agent model, agent team size, and supplied data. We therefore

asked whether agents could find significant leads without supervision. To test this, we ran

controlled campaigns without human input, in which teams of 1 to 100 agents searched the

three campaign datasets for 24 hours (Fig. 4a; Supplementary Fig. 7j; Methods).

We found that model capability is a major driver of both the number and the quality of

leads. With 30 agents, Model 7 produced the most leads (Fig. 4b), and its margin was even

larger for top-rated leads (Fig. 4c), where it led in all three datasets (Fig. 4d-f) and at every

team size (Supplementary Fig. 7a-b). Notably, top-rated leads per token rose roughly 14,15 exponentially with model capability , increasing about 50-fold across six models (Fig. 4g;

Supplementary Fig. 7g-i). We also found that larger teams produced top-rated leads faster,

as a single agent would need an estimated two months to match 24 hours of 100 agents

(Fig. 4h; Supplementary Fig. 7c-e). Large teams also recovered most top-rated leads of small

ones (Supplementary Fig. 7f). Together, these results suggest that agentic discovery scales

with both model capability and team size.

Finally, we asked whether agents could independently arrive at the conjectures that we had

selected. As a direct test of rederivation, we gave each model the data behind a conjecture,

with species names hidden and no access to the literature. An AI judge then scored the

share of each conjecture's claims that the model recovered (Fig. 4i). Model 7 stated the

central claim in 99.7% of attempts, compared with 97% for Model 4 and 91% for Mythos 5.2,

and recovered at least 90% of all claims for 89% of conjectures, compared with 79% and

53% (Fig. 4j-k; Supplementary Fig. 8a-e). When the data were withheld, Model 7 stated the

central claim of only one conjecture, suggesting that it reasoned from the data rather than

from memory (Supplementary Fig. 8b,f-h). Together, these results show that capable

models can derive our strongest leads from the underlying data without human input.

**Figure 4. Top-rated leads and rederivation scale with model capability. (a)** Schematic of the controlled 24-hour

campaigns. **(b-c)** All leads (b) and top-rated leads (c) of 30-agent teams over time. **(d-f)** Top-rated leads by initial

data source. **(g)** Top-rated leads per billion tokens and capability index (AECI); line, exponential fit. **(h)** Estimated

time for smaller teams of Model 7 to match 24 hours of 100 agents; lines, range of estimates. **(i)** Schematic of the

rederivation test. **( j-k)** Share of claims recovered for each conjecture, sorted by mean (j), and for the highlighted

examples (k).

## Compelling AI-generated conjectures

These recent advances in model capability have led to an abundance of compelling

conjectures that we have yet to explore experimentally. We describe six of these in detail

here.

### A candidate 23rd amino acid

Beyond the standard 20 amino acids, only selenocysteine and pyrrolysine are known to be 35,36 genetically encoded, and both are normally read from stop codons . Agents found that

several genera of soil Solirubrobacterales avoid the glutamate codon GAA at conserved

glutamates and encode an unusually long tRNA that reads this codon (Fig. 5a;

Supplementary Fig. 9a-b). These bacteria also encode an additional aminoacyl-tRNA 37 synthetase next to an enzyme related to homocysteine synthase (Fig. 5a; Supplementary

Fig. 9a). Agents proposed that the enzyme makes a new amino acid and the synthetase

loads it onto the long tRNA, listing homocysteate as a top candidate before looking for

further evidence.

38–41 To test this, agents turned to public soil metaproteomes from four locations that

contain these bacteria. More than 100 unique positions encoded by GAA had the mass of

homocysteate (165.010 Da; Supplementary Fig. 9c). In contrast, the mass of glutamate

(129.043 Da) appeared mostly at the other glutamate codon, GAG, even within the same

peptide (Fig. 5a; Methods). These bacteria may therefore encode a 23rd amino acid, which

would be the first new genetically encoded amino acid since 2002 (refs. 42,43), and the first

to replace a standard amino acid at a sense codon across many genes.

### mRNAs assembled from guide RNAs

In the mitochondria of trypanosomes and their relatives, many genes lie on a circular

genome (the maxicircle) as damaged cryptogenes. Guide RNAs encoded on separate DNA

minicircles direct the insertion and deletion of uridines in their mRNAs to restore complete 44,45 coding sequences . While surveying RNA editing in related organisms, agents found that

at least six mitochondrial mRNAs of the marine flagellate 10D (ref. 46) appeared to have no

associated gene or cryptogene DNA (Fig. 5b; Supplementary Fig. 9d).

Agents therefore turned to searching for partial DNA matches to these mRNAs. This

revealed thousands of \~800 bp minicircle-like DNAs, each carrying a \~35 nt match to the

RNA between conserved flanks. These DNAs are transcribed into antisense RNAs with the

uridine tail of trypanosome guide RNAs, suggesting that they act as guides. Joined by their

overlaps, they spell more than 500 codons of the essential mitochondrial gene *cox1*

(Supplementary Fig. 9e). In samples from several relatives, we also found partly assembled

transcripts that begin where guides do, capturing the assembly in progress (Fig. 5b;

Supplementary Fig. 9f). These results suggest that these mRNAs have no single gene of

their own and are instead assembled from small guide RNAs in a stepwise 3′ to 5′ manner

(Fig. 5b). Which enzymes copy the guides into the mRNA, how the correct order is ensured,

and why this lineage abandoned ordinary genes remain to be determined.

### Exons shorter than a triplet codon

Splicing normally joins exons that span many triplet codons, with occasional exceptions 47–50 where a gene has one or a few exons that are shorter than a codon . While searching

2,774 RNA-seq datasets for hypervariable transcripts, agents found arrays of short, regularly

spaced repeats in the genes of peritrich ciliates. The repeats were the short introns known 51 in this group of organisms , yet they are separated by 1-nt and 2-nt exons that alternate

throughout the gene. *Campanella sinica*, *Epistylis hentscheli*, and *Vorticella campanula*

together carry such arrays in about 700 genes in their DNA genomes (Fig. 5c), and most

RNA reads across these unusual genes show the short exons spliced together and the

intron repeats removed (Supplementary Fig. 9g; Methods). Only the stop codon TGA is

depleted in the reading frame that joins each 1-nt exon to the next 2-nt exon

(Supplementary Fig. 9h). Collectively, these data suggest that these ciliates assemble coding

sequences one or two nucleotides at a time via splicing.

### A new family of shark olfactory receptors

Sharks are famed for their sense of smell and can detect amino acids at nanomolar 52 concentrations , yet their genomes encode only a few dozen genes from the four families 53 of known olfactory receptors, compared with up to a thousand in many other vertebrates .

While examining organ-specific receptors in RNA from the cloudy catshark (*Scyliorhinus*

54 *torazame*) , an agent found four genes that were specific to an olfactory sac library and

that were annotated as the brain receptor GPR139.

Surprised to find four copies of a brain receptor expressed only in the nose, agents

searched shark genomes directly and found a large family of uncharacterized receptor

genes, which catalogs mostly omit or list as *GPR139*-like. Earlier studies had listed some 55,56 members or relatives of this family but did not link these genes to the nose . This family

usually has hundreds to thousands of intact genes in sharks, rays, and chimaeras, and

agents hypothesized they may be directly involved in olfaction (Fig. 5d; Supplementary Fig.

10a). Accordingly, agents observed in RNA-seq data from five olfactory samples of three

shark species that *GPR139*-like transcripts are expressed 24- to 42-fold more than genes

from the other four vertebrate olfactory families (Fig. 5d; Supplementary Fig. 10b). In one

species they were at least 27-fold higher in the nose than in four non-gonadal organs,

suggesting tissue-specific expression (Supplementary Fig. 10b). If these receptors are

expressed in olfactory neurons and respond to odorants, they would form a previously

unrecognized major family of olfactory receptors in cartilaginous fish.

### A candidate base editor in Wolbachia

Symbionts can pass DNA to their hosts, but to our knowledge none is known to edit host

genes. While surveying rRNA genes across eukaryotes, agents found that many moths and

butterflies carry C-to-T changes at specific sites in their rRNA genes. In a k-mer-based

genome-wide association scan of 448 genomes, agents found that the top hits mapped to a

family of proteins with tandem amino acid repeats that originates from the insect symbiont

*Wolbachia* (Supplementary Fig. 10c-e). Moreover, 80% of moth and butterfly species with

these genes, in *Wolbachia* or on insect chromosomes, carried the changes, compared with

8% without (Fig. 5e; Supplementary Fig. 10f).

To explain this association, agents proposed that these repeat-containing proteins bind and

modify the changed sites. Consistent with this, one hypervariable residue of each repeat 57,58 tends to match one base beside the changed site, as in TAL effectors . This code (Fig. 5e)

correctly predicted 58 to 70% of target bases, compared with 31% for a control. A similar 59 test using TAL effectors on their natural targets predicted 72% of bases (Supplementary

Fig. 10g-h; Methods). The proteins lack a known deaminase domain, so the mutagenic

activity may lie in their conserved C-terminus or in a partner recruited *in trans*. If

confirmed, this system would constitute a natural, programmable base editor and reveal a

symbiont that edits the genes of its host.

### Virus-like circular DNA swarms in molds

Most viruses encode their genes on a single molecule, either within a capsid during

infection or stored within a genome of a host organism. Agents exploring short-read

sequencing of mold genomes discovered hundreds of similar-length circular DNAs. This

collection of DNAs, most encoding one gene, includes 15 of 19 giant virus core genes

needed for transcription and DNA replication, but lacks the genes encoding the capsid,

suggesting some alternative mobilization mechanism (Fig. 5f; Supplementary Fig. 10i-j).

These circular DNAs discovered by our agent swarms occur in 235 of 1,101 Mucorales

strains, and appear to be vertically inherited for up to at least ten generations in one 60 published lineage . The replication and inheritance mechanism is unclear, but the

maintenance of transcription machinery and the similar size of rings within a sample

despite variable gene length (Fig. 5f) suggests the ring swarm is a mobile genetic element

distributed across many molecules that are maintained and inherited together. We named

these elements ring swarms, and suggest that they represent a new type of genetic entity 61–64 distinct from viruses and plasmids .

**Figure 5. Six conjectures that await experimental tests. (a)** Proposed encoding of homocysteate (Hca) by GAA,

and a mass spectrum of an RNA polymerase α peptide with both GAA and GAG codons, from farm soil (ref. 38).

1. **(b)** Proposed assembly of mRNAs from guide RNAs, and the share of gaps that end at a guide in a sister lineage.
2. **(c)** Splicing of 1 and 2 nt exons, and the number of genes with exon arrays. **(d)** Candidate shark olfactory

receptors, and their expression in five nasal samples of three other species. **(e)** Proposed base editing by

*Wolbachia* repeat proteins, and C-to-T changes in species with and without the gene. **(f)** DNA ring swarms with

giant virus genes, and the sizes of rings and their genes. n, mold samples.

# Discussion

Methodological advances have repeatedly transformed biology, but in recent years our

ability to collect data has outstripped the capacity to fully utilize it. AI agents are reversing

that trend, and they are able to prioritize and analyze extremely rich datasets. They are not

limited to predefined analyses, as they can run existing tools and build new ones when

these fall short. Above all else, they demonstrate an ability to reason over raw and

synthesized data alike, much like a scientist, and to connect it with established knowledge.

Deploying these agents at scale allowed us to generate biological hypotheses that are

plausible, impactful, and abundant.

The value of any hypothesis depends on its novelty, its impact, and the likelihood that it is

true. Purely computational systems can increasingly establish the first two, but the third

often depends on causative experimental validation. To that end, our verification of four

examples demonstrates that agents can accurately predict biological phenomena and,

critically, advise on the experiments that confirm them. Agents speed discovery not only by

reading more data, but also by producing predictions precise enough to be tested in a

single experiment. For example, AI agents deduced the RNA, the guides, and the targeting

rules of FRIDGE before we ran any pilot experiments, enabling us to successfully verify its

mechanism in our very first experiment. Agents could thus greatly accelerate experimental

biology as well, replacing rounds of exploratory work with precise validation.

What makes these results even more exciting is that our experimental validation lags

substantially behind the frontier of our AI-directed research campaigns. Three of the four

conjectures that we validated came from older models that performed significantly below

the current frontier. As we deployed more agents and more capable models, leads

accumulated faster, and their evidence and predictions became ever more compelling. As

an example, all of the six untested conjectures we highlight in this study were developed

after the switch to Model 7. Most leads that Claude rated highly on our significance scale

also came from this period, and their number per token rises exponentially with model

capability. In sum, we see evidence that, if given sufficient biological data, future models

will uncover new findings at an accelerated rate.

As high-quality hypotheses become abundant, curiosity and capacity to experimentally

validate interesting mechanisms will remain the limiting resources in science. The novel

biology uncovered in this work is already far more than one group can pursue, and testing

at a larger scale is needed to learn how often conjectures hold. We have therefore released

our conjectures with their supporting evidence on a public website (https://

conjectures.claude.com). We are also releasing VIA-align as an open-source tool and a

public version of our metagenomic database, mgdb, as a connector for Claude (https://

conjectures.claude.com/methods/mgdb). These conjectures and resources offer an early

look at a new way of making biological discoveries. Biology may be at a turning point, after

which the pace of discovery rises principally with the capability of agents tasked with

understanding it.

# References

1. R. Chikhi et al., Logan: Planetary-scale genome assembly surveys life's diversity. bioRxiv

\[Preprint\] (2024). doi:10.1101/2024.07.30.605881

1. J. Jumper et al., Highly accurate protein structure prediction with AlphaFold. Nature 596,

583–589 (2021). doi:10.1038/s41586-021-03819-2

1. I. Barrio-Hernandez et al., Clustering predicted structures at the scale of the known protein

universe. Nature 622, 637–645 (2023). doi:10.1038/s41586-023-06510-w

1. H. Altae-Tran et al., Uncovering the functional diversity of rare CRISPR-Cas systems with

deep terascale clustering. Science 382, eadi1910 (2023). doi:10.1126/science.adi1910

1. S. Doron et al., Systematic discovery of antiphage defense systems in the microbial

pangenome. Science 359, eaar4120 (2018). doi:10.1126/science.aar4120

1. E. Mordret et al., Protein and genomic language models uncover the unexplored diversity of

bacterial immunity. Science 392, eadv8275 (2026). doi:10.1126/science.adv8275

1. Anthropic, Formalizing Fermat's Last Theorem (2026). https://www.anthropic.com/

research/formalizing-fermats-last-theorem

1. Math Inc., Introducing Gauss, an agent for autoformalization (2025). https://www.math.inc/

gauss

1. N. Carlini, Building a C compiler with a team of parallel Claudes. Anthropic Engineering

(2026). https://anthropic.com/engineering/building-c-compiler

1. W. Lin, Scaling long-running autonomous coding. Cursor (2026). https://cursor.com/blog/

scaling-agents

1. Anthropic, Safely scaling multi-agent teams with Claude Fable 5.2. claude.dev (2026).

https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/

1. P. H. Yoon et al., Autonomous AI agents discover reverse transcriptases with tandem repeat

arrays. bioRxiv \[Preprint\] (2026). doi:10.64898/2026.10.05.755809

1. M. Varadi et al., AlphaFold Protein Structure Database in 2024: providing structure coverage

for over 214 million protein sequences. Nucleic Acids Research 52, D368–D375 (2024).

doi:10.1093/nar/gkad1011

1. A. Ho, J.-S. Denain, D. Atanasov, S. Albanie, R. Shah, A Rosetta Stone for AI benchmarks. arXiv

2512.00193 \[Preprint\] (2025).

1. METR, Independent assessment of AI R&D acceleration at Anthropic in October 2026 (5

November 2026). https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-

assessment/

1. Anthropic, How Claude is uplifting biomolecular modeling (17 September 2026). https://

www.anthropic.com/research/claude-uplifts-biomolecular-modeling

1. J. H. Campbell, J. A. Lengyel, J. Langridge, Evolution of a second gene for β-galactosidase in

*Escherichia coli*. Proceedings of the National Academy of Sciences 70, 1841–1845 (1973).

doi:10.1073/pnas.70.6.1841

1. A. C. Elliott et al., The catalytic consequences of experimental evolution. Studies on the

subunit structure of the second (ebg) β-galactosidase of *Escherichia coli*, and on catalysis by

ebgab, an experimental evolvant containing two amino acid substitutions. Biochemical Journal

282, 155–164 (1992). doi:10.1042/bj2820155

1. B. G. Hall, Changes in the substrate specificities of an enzyme during directed evolution of

new functions. Biochemistry 20, 4042–4049 (1981). doi:10.1021/bi00517a015

1. B. G. Hall, The EBG system of *E. coli*: origin and evolution of a novel β-galactosidase for the

metabolism of lactose. Genetica 118, 143–156 (2003). doi:10.1023/A:1024149508376

1. Y. Kurakata et al., Structural insights into the substrate specificity and function of

*Escherichia coli* K12 YgjK, a glucosidase belonging to the glycoside hydrolase family 63. Journal

of Molecular Biology 381, 116–128 (2008). doi:10.1016/j.jmb.2008.05.061

1. T. Miyazaki et al., Structure of a bacterial glycoside hydrolase family 63 enzyme in complex

with its glycosynthase product, and insights into the substrate specificity. FEBS Journal 280,

4560–4571 (2013). doi:10.1111/febs.12424

1. T. Miyazaki, A. Nishikawa, T. Tonozuka, Crystal structure of the enzyme-product complex

reveals sugar ring distortion during catalysis by family 63 inverting α-glycosidase. Journal of

Structural Biology 196, 479–486 (2016). doi:10.1016/j.jsb.2016.09.015

1. T. Miyazaki, Structure-function relationships of glycoside hydrolases belonging to family 63

(in Japanese). Doctoral thesis, Tokyo University of Agriculture and Technology (2014), section

4-4-7. https://tuat.repo.nii.ac.jp/record/1189

1. L. Moro, R. S. P. Mucelli, C. Gazzarrini, C. Modricky, F. Marotti, B. de Bernard, Urinary β-1-

galactosyl-O-hydroxylysine (GH) as a marker of collagen turnover of bone. Calcified Tissue

International 42, 87–90 (1988). doi:10.1007/BF02556339

1. G. Faure et al., TIGR-Tas: A family of modular RNA-guided DNA-targeting systems in

prokaryotes and their viruses. Science 388, eadv9789 (2025). doi:10.1126/science.adv9789

1. M. G. Durrant et al., Bridge RNAs direct programmable recombination of target and donor

DNA. Nature 630, 984–993 (2024). doi:10.1038/s41586-024-07552-4

1. D. S. Milner, J. G. Wideman, C. W. Stairs, C. D. Dunn, T. A. Richards, A functional bacteria-

derived restriction modification system in the mitochondrion of a heterotrophic protist. PLOS

Biology 19, e3001126 (2021). doi:10.1371/journal.pbio.3001126

1. A. Bernheim, J. Cury, E. Z. Poirier, The immune modules conserved across the tree of life:

Towards a definition of ancestral immunity. PLOS Biology 22, e3002717 (2024). doi:10.1371/

journal.pbio.3002717

1. C. Ban, W. Yang, Structural basis for MutH activation in *E. coli* mismatch repair and

relationship of MutH to restriction endonucleases. EMBO Journal 17, 1526–1534 (1998).

doi:10.1093/emboj/17.5.1526

1. C. M. Green, O. Novikova, M. Belfort, The dynamic intein landscape of eukaryotes. Mobile

DNA 9, 4 (2018). doi:10.1186/s13100-018-0111-x

1. M. Krupovic, J. H. Kuhn, M. G. Fischer, E. V. Koonin, Natural history of eukaryotic DNA

viruses with double jelly-roll major capsid proteins. Proceedings of the National Academy of

Sciences 121, e2405771121 (2024). doi:10.1073/pnas.2405771121

1. V. V. Kapitonov, J. Jurka, Self-synthesizing DNA transposons in eukaryotes. Proceedings of

the National Academy of Sciences 103, 4540–4545 (2006). doi:10.1073/pnas.0600833103

1. A. Burt, V. Koufopanou, Homing endonuclease genes: the rise and fall and rise again of a

selfish element. Current Opinion in Genetics & Development 14, 609–615 (2004). doi:10.1016/

j.gde.2004.09.010

1. N. Krahn, J. T. Fischer, D. Söll, Naturally occurring tRNAs with non-canonical structures.

Frontiers in Microbiology 11, 596914 (2020). doi:10.3389/fmicb.2020.596914

1. T. Mukai et al., Facile recoding of selenocysteine in nature. Angewandte Chemie

International Edition 55, 5337–5341 (2016). doi:10.1002/anie.201511657

1. F. Hasebe, K. Adachi, C. Maruyama, Y. Hamano, Discovery of a novel methionine

biosynthetic route via O-phospho-L-homoserine. Applied and Environmental Microbiology 90,

e01247-24 (2024). doi:10.1128/aem.01247-24

1. Z. Li et al., Genome-resolved proteomic stable isotope probing of soil microbial

communities using 13CO2 and 13C-methanol. Frontiers in Microbiology 10, 2706 (2019).

doi:10.3389/fmicb.2019.02706

1. B. J. Woodcroft et al., Genome-centric view of carbon processing in thawing permafrost.

Nature 560, 49–54 (2018). doi:10.1038/s41586-018-0338-1

1. R. M. Wilson et al., Soil metabolome response to whole-ecosystem warming at the Spruce

and Peatland Responses under Changing Environments experiment. PNAS 118, e2004192118

(2021). doi:10.1073/pnas.2004192118

1. U. Karaoz et al., Soil proteogenomics uncover microbial strategies for soil depth-specific

carbon cycling under whole-soil warming conditions. Nature Communications 17, 10740 (2026).

doi:10.1038/s41467-026-78137-0

1. G. Srinivasan, C. M. James, J. A. Krzycki, Pyrrolysine encoded by UAG in Archaea: charging

of a UAG-decoding specialized tRNA. Science 296, 1459–1462 (2002). doi:10.1126/

science.1069588

1. B. Hao et al., A new UAG-encoded residue in the structure of a methanogen

methyltransferase. Science 296, 1462–1466 (2002). doi:10.1126/science.1069556

1. R. Benne et al., Major transcript of the frameshifted coxII gene from trypanosome

mitochondria contains four nucleotides that are not encoded in the DNA. Cell 46, 819–826

(1986). doi:10.1016/0092-8674(86)90063-2

1. B. Blum, N. Bakalara, L. Simpson, A model for RNA editing in kinetoplastid mitochondria:

"guide" RNA molecules transcribed from maxicircle DNA provide the edited information. Cell

60, 189–198 (1990). doi:10.1016/0092-8674(90)90735-W

1. D. Zavadska et al., Phylogenomics of free-living neobodonids reveals they are a paraphyletic

group from which all other metakinetoplastids are descended. bioRxiv (2025).

doi:10.1101/2025.10.03.680260

1. L. Guo, C.-M. Liu, A single-nucleotide exon found in *Arabidopsis*. Scientific Reports 5, 18087

(2015). doi:10.1038/srep18087

1. H.-J. Osigus, M. Eitel, B. Schierwater, Deep RNA sequencing reveals the smallest known

mitochondrial micro exon in animals: The placozoan *cox1* single base pair exon. PLOS ONE 12,

e0177959 (2017). doi:10.1371/journal.pone.0177959

1. H. Yu et al., Pervasive misannotation of microexons that are evolutionarily conserved and

crucial for gene function in plants. Nature Communications 13, 820 (2022). doi:10.1038/

s41467-022-28449-8

1. B. Hegedüs et al., Morphogenesis, starvation, and light responses in a mushroom-forming

fungus revealed by long-read sequencing and extensive expression profiling. Cell Genomics 5,

100853 (2025). doi:10.1016/j.xgen.2025.100853

1. C. Li et al., Cellular remodeling during reversible life-stage transition in sessile ciliates:

Genomic and transcriptomic insights. Proceedings of the National Academy of Sciences 123,

e2536061123 (2026). doi:10.1073/pnas.2536061123

1. T. L. Meredith, S. M. Kajiura, Olfactory morphology and physiology of elasmobranchs.

Journal of Experimental Biology 213, 3449–3456 (2010). doi:10.1242/jeb.045849

1. M. Policarpo, M. W. Baldwin, D. Casane, W. Salzburger, Diversity and evolution of the

vertebrate chemoreceptor gene repertoire. Nature Communications 15, 1421 (2024). doi:10.1038/

s41467-024-45500-y

1. Y. Hara et al., Shark genomes provide insights into elasmobranch evolution and the origin of

vertebrates. Nature Ecology & Evolution 2, 1761–1771 (2018). doi:10.1038/s41559-018-0673-5

1. M. Rinne, Z.-U.-R. Tanoli, A. Khan, H. Xhaard, Cartography of rhodopsin-like G protein-

coupled receptors across vertebrate genomes. Scientific Reports 9, 7058 (2019). doi:10.1038/

s41598-018-33120-8

1. S. Yun et al., Prevertebrate local gene duplication facilitated expansion of the neuropeptide

GPCR superfamily. Molecular Biology and Evolution 32, 2803–2817 (2015). doi:10.1093/molbev/

msv179

1. J. Boch et al., Breaking the code of DNA binding specificity of TAL-type III effectors. Science

326, 1509–1512 (2009). doi:10.1126/science.1178811

1. M. J. Moscou, A. J. Bogdanove, A simple cipher governs DNA recognition by TAL effectors.

Science 326, 1501 (2009). doi:10.1126/science.1178817

1. A. L. Pérez-Quintero et al., An improved method for TAL effectors DNA-binding sites

prediction reveals functional convergence in TAL repertoires of *Xanthomonas oryzae* strains.

PLoS ONE 8, e68464 (2013). doi:10.1371/journal.pone.0068464

1. G. H. Giger et al., Inducing novel endosymbioses by implanting bacteria in fungi. Nature

635, 415–422 (2024). doi:10.1038/s41586-024-08010-x

1. J. Hänfler et al., Circular extrachromosomal DNA codes for a surface protein in the (+)

mating type of the zygomycete *Absidia glauca*. Current Genetics 22, 319–325 (1992). doi:10.1007/

BF00317929

1. J. M. Myers et al., Mycodnaviridae is a clade of giant viruses that persistently infect

zoosporic fungi. PLOS Biology 24, e3003937 (2026). doi:10.1371/journal.pbio.3003937

1. P. G. Heneghan, L. I. Salzberg, K. H. Wolfe, Evidence that zymocin-like killer plasmids were

present in the common ancestor of terrestrial fungi. Genome Biology and Evolution 18, evag157

(2026). doi:10.1093/gbe/evag157

1. M. Krupovic, E. V. Koonin, Polintons: a hotbed of eukaryotic virus, transposon and plasmid

evolution. Nature Reviews Microbiology 13, 105–115 (2015). doi:10.1038/nrmicro3389

1. J. S. Athukoralage et al., Prokaryotic homologs of the major vault protein form engineerable

vault nanocapsules. bioRxiv \[Preprint\] (2026). doi:10.64898/2026.11.04.764334

1. L. Holm, C. Sander, Protein structure comparison by alignment of distance matrices.

Journal of Molecular Biology 233, 123–138 (1993). doi:10.1006/jmbi.1993.1489

1. L. Holm, Benchmarking fold detection by DaliLite v.5. Bioinformatics 35, 5326–5327 (2019).

doi:10.1093/bioinformatics/btz536

1. L. Reifenrath et al., LoL-align: sensitive and fast probabilistic protein structure alignment.

Nature Methods 23, 2147–2150 (2026). doi:10.1038/s41592-026-03249-w

1. M. van Kempen et al., Fast and accurate protein structure search with Foldseek. Nature

Biotechnology 42, 243–246 (2024). doi:10.1038/s41587-023-01773-0

1. Y. Zhang, J. Skolnick, TM-align: a protein structure alignment algorithm based on the TM-

score. Nucleic Acids Research 33, 2302–2309 (2005). doi:10.1093/nar/gki524

1. T. Litfin, Y. Zhou, M. von Itzstein, Ultra-fast and highly sensitive protein structure alignment

with segment-level representations and block-sparse optimization. bioRxiv \[Preprint\] (2025).

doi:10.1101/2025.03.14.643159

1. R. S. Boger, J. A. Doudna, A zero-parameter biophysical model outperforms learned protein

structural alignments. bioRxiv \[Preprint\] (2026). doi:10.64898/2026.12.03.771265

1. M. Margelevičius, GTalign: spatial index-driven protein structure alignment, superposition,

and search. Nature Communications 15, 7305 (2024). doi:10.1038/s41467-024-51669-z

1. R. C. Edgar, Protein structure alignment by Reseek improves sensitivity to remote

homologs. Bioinformatics 40, btae687 (2024). doi:10.1093/bioinformatics/btae687

1. H. Cheng et al., ECOD: an evolutionary classification of protein domains. PLoS

Computational Biology 10, e1003926 (2014). doi:10.1371/journal.pcbi.1003926

1. T. Paysan-Lafosse et al., The Pfam protein families database: embracing AI/ML. Nucleic

Acids Research 53(D1), D523–D534 (2025). doi:10.1093/nar/gkae997

1. J.-M. Chandonia et al., SCOPe: improvements to the structural classification of proteins –

extended database to facilitate variant interpretation and machine learning. Nucleic Acids

Research 50, D553–D559 (2022). doi:10.1093/nar/gkab1054

1. M. Stanke et al., AUGUSTUS: ab initio prediction of alternative transcripts. Nucleic Acids

Research 34, W435–W439 (2006). doi:10.1093/nar/gkl200

1. G. Brixi et al., Genome modelling and design across all domains of life with Evo 2. Nature

652, 1349–1361 (2026). doi:10.1038/s41586-026-10176-5

1. F. Holst et al., Helixer: ab initio prediction of primary eukaryotic gene models combining

deep learning and a hidden Markov model. Nature Methods 23, 732–739 (2026). doi:10.1038/

s41592-025-02939-1

1. H. Li, Protein-to-genome alignment with miniprot. Bioinformatics 39, btad014 (2023).

doi:10.1093/bioinformatics/btad014

1. Anthropic, Evidence from scaling agents at Anthropic (15 December 2026). https://

www.anthropic.com/institute/scaling-agents

# Acknowledgments

We thank the scientists who reviewed conjectures before release for their feedback. We

thank the Aquatic Symbiosis Genomics project, ERGA-BGE, ATLASea (supported by the

French National Research Agency under France 2030, ANR-22-EXAT-0001 to 0004), and the

Catalan Initiative for the Earth BioGenome Project for genome assemblies. A portion of

these data were produced by the US Department of Energy Joint Genome Institute

(https://ror.org/04xm1d337; operated under Contract No. DE-AC02-05CH11231) in

collaboration with the user community.

# Author contributions

Conceptualization: P.H.Y., J.K., T.P., R.S.M., E.K.-A., M.G.D., N.T.P. Methodology and agent

systems: P.H.Y., J.K., T.P., R.S.M., A.L., P.Y., M.G.D. Computational investigation: P.H.Y., J.K.,

T.P., A.L., J.S.A., J.A.B., E.B.R., E.L.M., M.G.D., N.T.P. Experiments: P.H.Y., C.C., A.C., N.T.P.

Curation of conjectures: P.H.Y., J.K., T.P., R.S.M., C.C., A.C., A.L., J.S.A., P.Y., J.A.B., B.R.D.,

E.B.R., E.L.M., M.L.M., J.H., E.K.-A., M.G.D., N.T.P. Project administration: K.G., A.R.

Supervision: E.K.-A., M.G.D., N.T.P. Writing: P.H.Y., J.K., T.P., M.G.D., N.T.P.

# Competing interests

All authors are employees of Anthropic and may hold equity in the company. Anthropic has

filed provisional patent applications related to FRIDGE and Ebg. M.G.D. acknowledges

outside interest in Stylus Medicine.

# Data, code, and materials availability

The conjectures and their data packages are available through Claude Conjectures (https://

conjectures.claude.com). The sequence and structure data behind each conjecture are

public, and each data package lists its accession numbers. The source code of VIA-align is

being released under the Apache 2.0 license at https://github.com/anthropics/via-align. A

public version of mgdb, our metagenomic database, is being released as a connector for

Claude at [https://conjectures.claude.com/methods/mgdb](https://conjectures.claude.com/methods/mgdb).

# Materials and Methods

## Research campaigns

Campaigns were run primarily with two internal models, Model 4 from week 1 and Model 7

from week 8, alongside other Claude models. The models worked as agents that wrote and

ran code in a sandbox with standard bioinformatics programs, public databases, and a 12,65 metagenomic protein database . Some campaigns were fully autonomous after initiation.

In others, scientists posed a question and gave feedback in a shared discussion thread.

Agents chose their own analyses, often with access to the results of other campaigns, and

recorded each claim as a lead. Leads that scientists selected for release were termed

conjectures.

## Genome gazing

A total of 15.4 million windows of up to 64 kb (601 billion distinct bases) were sampled from

533,564 prokaryotic, eukaryotic, and viral genomes and contigs. The windows were read in

weeks 3 to 11 by an early version of Mythos 5.2, two other internal models, and, from week

8, Model 7. Each model received the sequence and its open reading frames (ORFs), without

tools or the organism name, and ran at extra-high reasoning effort. It was asked to report

“anything that seems novel, unusual, interesting or previously undescribed” and to score

each observation for interest. Separate agents then checked the highest-ranked

observations (1.5% of 280 million) against sequence, structure, and literature databases for

up to 4 h each. Of their 4.2 million reports, the 3.8 million not refuted or set aside were

counted as leads. These agents classified each lead as known, a new variant, a new member

of a family, or categorically new. Merging leads by wording gave 1.23 million groups, and

because a model judged 62% of 600 sampled merges to be correct, the number of unique

leads was estimated at 2.1 million.

## Re-examination of FLSHclust

Scientists directed agents to search the 127,994 repeat-associated protein clusters of 4 FLSHclust for systems that the published analysis had not described. The agents reviewed

approximately 100,000 clusters, reading up to 10 kb on either side of the gene of interest.

Structures were predicted with AlphaFold2 (ref. 2) for 3,196 protein families of unknown

function, from which an agent selected FRIDGE.

## Protein structure comparison with VIA-align

VIA-align was written by Claude agents, with scientists setting the goal and supplying a

benchmark. The program was run all-by-all on 2.27 million structures, mostly cluster 3,13 representatives of the AlphaFold Database . The 2.6 trillion pairs were first screened for

similar local geometry by a neural network trained on pairs of related structures. The 19.5

billion pairs that passed (fewer than 1%) were aligned by optimizing the DALI similarity 66 score . Agents then wrote programs to scan the top 5 billion pairs from the screen and

examined the hits.

68 69 70 VIA-align was compared with DaliLite v5 (ref. 67), LoL-align , Foldseek , TM-align , 71 73 74 SPfast , 0p (ref. 72), GTalign , and Reseek . Two sets were held out from development, 75 scored once, and rescored with the final program: 665 hard pairs from ECOD and 494

easier pairs from clans new in Pfam 39.0 (ref. 76). A shared domain was counted as found if

the alignment covered half of its core and scored above 99% of unrelated pairs.

The remaining sets were seen during development. The same criterion was applied to 234 77 SCOPe pairs , as isolated domains and as whole chains. On SCOPe40, the share of relatives

ranked above the first false hit was measured for 639 queries with family, superfamily, and 69 fold partners, using the published results of DALI, TM-align, and Foldseek . On whole

chains of SCOPe40 (3,408 queries), VIA-align was also run as an all-by-all search whose

score draws on other chains in the set. None of these chains was used to train the search,

but the set was used in tuning. Alignments were scored for core helices and strands on

1,812 pairs of AlphaFold models from 14 Pfam families in five superfamilies and for active-

site residues on 211 pairs of solved chains from different families. The time to align one

query with all structures was estimated from 20 queries on part of the database.

## Lead ranking and conjecture selection

Agents flagged promising leads for review and scored them for impact and evidence.

Agents also posted leads to a forum. The numbers of new leads posted and of those that

people engaged with (by a reply, link, or reaction) were estimated from a sample.

To select conjectures, approximately 690 highly ranked leads were reviewed by 17

scientists. Agents checked these against the literature and available data, and the claims

were narrowed to match the strength of the evidence. The leads were then ranked by

impact, odds of being true, novelty, and quality, using scores from Claude and scientists.

The top of this list was manually curated to produce the final conjecture list.

## Rubric rating of leads

The significance of leads was rated on a five-point rubric, from a minor detail (1) to broad

impact across biology (5), and leads rated 4 or 5 were defined as top-rated. Each lead was

rated two or three times by Model 7 (medium reasoning effort), blind to the model that had

recorded it and guided by approximately 50 example leads assessed by scientists. The

broadest claim supported by the lead's observations was assumed to be true and scored for

significance to biology and usefulness as a tool, and the higher score was kept.

## Time course of leads and conjectures

Flagged leads and genome gazing leads with a recorded date were counted cumulatively.

Claude classified the conjectures by data source and dated 267 by their first recorded

mention. Claude also read the records of 231 of the 270 conjectures to judge whether each

main claim rests on another team's result. Leads and conjectures from all models were

assigned by date to the Model 4 and Model 7 periods, which also differed in data, prompts,

and number of agents.

To compare the periods, Model 7 rated a stratified sample of 15,368 of the 112,943 flagged

leads dated through week 10, and counts were weighted to represent the full set. The 1,201

sampled leads rated 3 or higher were regraded without the examples, on the claim as

written, with the rubric alone, or with both of the latter changes. Weekly yield was

calculated as top-rated leads per billion output tokens of all models. Only agent sessions with dated token counts were used; these produced 57% of top-rated leads and did not

include genome gazing.

## Exon prediction benchmark

A total of 236 windows of 32 kb were selected at expressed, spliced genes in 35 eukaryotic

genomes released in GenBank after every model's training cutoff. Five Claude models (Opus

5, Opus 5.5, Mythos 5.2, Model 4, and Model 7) read each window at medium reasoning

effort, without tools or the organism name, and were asked to locate all coding exons. The 78 same windows were annotated with AUGUSTUS (species parameters chosen per genome), 79 80 with a gene finder trained on Evo 2 embeddings of 84 other genomes, and with Helixer 81 and miniprot . Predictions were scored for exact matches to the 2,131 coding exon

junctions observed in RNA-seq reads. The percentage found was averaged over species, and

replies cut at the output limit (160,000 tokens) were returned to the model in full with a

request for a final answer. Precision was the share of calls that the reads confirmed among

those that they could judge, and output tokens included reasoning.

To test prokaryotic annotation, the models, at medium effort, read 187 windows of up to 64

kb, with their ORFs, from 95 bacterial and archaeal genomes released after every model's

training cutoff (95 random and 92 containing an RNA feature other than a tRNA, or a

CRISPR array). The share of features in the NCBI annotation that each model found was

scored. No reply reached the output limit, and six refused replies counted as misses.

## Genetic system classification benchmark

A total of 101 loci that encode genetic systems were collected from 76 recent bioRxiv

preprints. The same five models read each locus twice, as described for genome gazing.

The Opus and Mythos models were rerun without the biological safety filter and with a

final answer requested when a reply reached the output limit (up to 160,000 tokens). Opus

5.5 wrote an answer key from each preprint. Two blinded judges, Opus 5.5 and Mythos 5.2,

used the key to score whether each reply named the correct type of system (and a third

vote by Opus 5.5 settled disagreements). After the scores were seen, 45 more loci were

collected and scored in the same way. Scores are reported separately for 47 loci published after the models' training cutoffs and 46 published before, with the exception of Model 4,

which omitted two in each set. Models 4 and 7 ran with all filters on and without a

requested final answer. Scores were compared with those of the specialist tools PADLOC,

Infernal with Rfam, ISEScan, IntegronFinder, MinCED, and CRISPRCasTyper, pooled as one

system. Seven other post-cutoff loci were left out because the finding, or related work by

the authors, was already public.

## Tool-building benchmark

Mythos 5.2, Model 4, and Model 7 were asked to write a protein structure search program

from scratch. Three teams of 10 agents per model worked offline for 6 h with five papers,

3,895 practice structures, and the scoring code. Their programs were compared on the

largest of four held-out sets (5,450 structures) at the shortest of three time limits (15.5 s).

Search sensitivity, the mean of six scores for finding and aligning true relatives, was plotted

against CPU time.

## Ebg expression and purification

EbgA with an N-terminal His tag was expressed from pET-21(+), alone or with untagged

EbgC, in *E. coli* T7 Express. Cultures (50 mL) were grown in Terrific Broth at 37 °C, induced

with 1 mM IPTG for 4 h, and lysed in B-PER. Proteins were purified by affinity (HisTrap) and

size-exclusion (Superose 6) chromatography, the latter in 50 mM HEPES pH 7.5, 300 mM

NaCl, 2 mM MgCl₂, and 0.5 mM TCEP. The catalytic mutant (EbgA E512Q with EbgC) was

purified in the same way.

## Gal-Hyl hydrolysis and thin-layer chromatography

Each enzyme (0.67 μM monomer) was incubated with 10 mM Gal-Hyl (MedChemExpress

HY-113230B) at 37 °C in 37.5 mM HEPES pH 7.5, 146 mM KCl, 2.9 mM MgSO₄, and 50 mM

NaCl. Reactions with EbgA, alone or with EbgC, were sampled at 5 min, 2 h, and 18 h.

Catalytic mutant, LacZ (Sigma G5635), and no-enzyme controls were sampled at 18 h. After

quenching at 80 °C for 5 min, 1 μL of each sample was spotted on silica plates, which were

developed in 1-butanol, acetic acid, and water (2:1:1). Products were stained with orcinol or ninhydrin and identified by co-migration with galactose and hydroxylysine standards.

Contrast and saturation were raised evenly across each plate image.

## FRIDGE target-site prediction

Agents working with scientists inferred a targeting rule from covariation between the two

variable five-base segments of each repeat, aided by two related structures. Sites were

predicted by treating these segments as overlapping guides that pair with opposite DNA

strands. To measure site depletion, guides were annotated in 43 complete FRIDGE-

encoding genomes, without blinding to the outcome. Each genome was searched for its

own predicted sites, and counts were compared with those expected under a fifth-order

Markov model. Reversed sites and sites with one mismatch served as controls.

## FRIDGE cleavage assay

Each of 26 FRIDGE orthologs was expressed with one repeat of its array in the PURExpress

cell-free system (New England Biolabs) at 37 °C for 4 h. Reactions were incubated for 2 h at

30 °C in 20 mM HEPES pH 7, 10 mM MgCl₂, and 1 mM DTT with about 20 nM of a 60-bp

DNA duplex that contained the predicted target site and carried 5′ 6-FAM on the top strand

and 5′ Cy5 on the bottom strand. Products were resolved on urea gels, and agents

quantified the bands.

Two orthologs could not be assayed. The other 24 were scored for cleavage of more than

10% of each strand, a threshold set after a pilot experiment. The four active orthologs were

retested in duplicate on their targets and on an unrelated, non-target duplex, beside Asp-

to-Ala mutants of the RuvC active site. Lanes were assigned by band pattern.

## Identification of coral nucleases

76 Agents identified coral relatives of Eco29kI from Pfam annotations (PF09517) and then

searched the genomes of 98 stony coral species. The resulting proteins were examined for

the six catalytic and three motif-reading residues of Eco29kI. Coral assemblies were

searched for a partner methylase, and hits were inspected manually. To test for

contamination, the genes flanking the nuclease were compared between species, and its introns were checked against 11 *Stylophora* RNA-seq libraries. Predicted nuclease

structures were later aligned to Eco29kI (PDB 3MX1) with VIA-align.

## Coral nuclease assay

Twelve coral proteins, including W04 (*Pocillopora capitata*), W08 (*Echinopora horrida*), and

W09 (*Astreopora myriophthalma*), were expressed in PURExpress at 37 °C for 4 h. Catalytic

mutants (W04 E134A, W08 E296A, and W09 E179A) and no-template reactions served as

controls. Without protein purification or quantification, reactions were incubated with

phage lambda (27 ng/μL) and ΦX174 DNA (10 ng/μL) in 20 mM HEPES pH 7.0, 10 mM MgCl₂,

and 1 mM DTT at 16 °C for 16 h. Products were resolved on agarose gels and scored for loss

of intact DNA. To look for discrete bands, the three active proteins were expressed again,

serially diluted, and assayed on unmethylated lambda DNA at 30 °C for 2 h, with mutant,

heated, and EDTA controls.

## Identification of animal inteins

Agents scanned 1,254 animal genomes for intein domains, traced hits to the DNA

polymerases of Polintons, and extended the search to further genomes and unassembled

reads. Predicted structures of ten of these polymerases were later aligned to the archaeal

intein PI-TkoII (PDB 2CW7) with VIA-align. Intact inteins (1,659 of 4,802) were checked for

both catalytic aspartates of the LAGLIDADG homing endonuclease. To test for intein

movement, Polinton copies within a genome were compared at synonymous sites.

Movement was inferred if their inteins were less than half as divergent as their

polymerases.

## Intein splicing assay

Five Polinton inteins were taken from genome assemblies (GCA\_964187785.1,

GCA\_964266695.1, GCA\_965120465.1, GCA\_977019725.1, and GCA\_051362365.1). Each was

inserted between SNAP-tag and GFP, with a TEV protease site before GFP. Controls were

the C-terminal Asn-to-Ala mutant of each intein, a known archaeal intein (Mvu-M7 Pol-3),

and an intein-free size marker.

In the reported experiment, synthetic templates were expressed in PURExpress at 30 °C for

approximately 5 h. SNAP-Surface 649 (5 μM) was added after approximately 3 h. Reactions

were diluted 3:7 to 100 mM Tris-HCl pH 8.0, 0.05% Triton X-100, and 1 mM DTT, held at 30

°C for 2 h and at 4 °C overnight, and stored frozen. Proteins were separated on 8 to 16%

Tris-glycine SDS-PAGE gels without heating and imaged for SNAP-Surface 649 and GFP

fluorescence (ChemiDoc MP). Brightness of the Solen lanes was raised linearly, apart from

the other lanes of the gel and equally for wild type and mutant.

## Controlled campaigns

In 24-h runs without human input, Opus 5, Mythos 5.1, Opus 5.5, Mythos 5.2, Model 4, and

Model 7 were compared. Each run used one of three datasets: 1) 199,214 prokaryotic

genomes plus viral and eukaryotic genomes, 2) the FLSHclust clusters, or 3) structural

matches from VIA-align and an earlier program. For every model and dataset, ten single

agents and three teams each of 10, 30, and 100 agents were run.

Agents were given the significance scale and asked to find anything novel or unusual, rule

out artifacts, and check the literature. They worked offline with standard bioinformatics

programs, structure predictions, and 4.9 million PubMed Central articles. All models ran at

maximum reasoning effort. Each team had a coordinating agent and shared messages,

leads, and code. Teams also created other roles, such as tool builders, peer reviewers, red

teams, and auditors, which a model labeled from the logs of 100 teams.

All grading was performed by Model 7. Each lead was rewritten in neutral words, and

duplicates were merged across runs. Two blinded graders then checked all leads rated 4 or

higher and a sample of the rest, and upheld leads were rated for significance as described

above.

To test for grader bias, samples of the leads were regraded by other Claude models, and the

ratings and the advantage of Model 7 over Mythos 5.2 were compared across graders.

Each lead was weighted by its uncalibrated probability of being true. Cumulative counts

were averaged over replicate runs for each dataset, and summed over datasets. Top-rated

leads of longer runs were plotted against time and output tokens to test for the delayed

82 scaling reported for agent teams . For each top-rated lead, the other runs on the same

dataset that also found it were counted. For teams of 30, the yield per token was fitted as 14,15 an exponential function of the capability index, AECI . To estimate the time that smaller

teams need to match 100 agents, longer runs of Model 7 (54 to 124 h) were extrapolated at

three growth rates, shown as a range with its midpoint.

## Rederivation test

12 Tests were built for the 270 curated conjectures . Each test contained the underlying loci,

usually with predicted structures, sequencing reads, or expression data. Organism names,

accessions, and functional annotations other than Pfam hits were removed. Seven models,

including Opus 4.6, were asked to report the features and likely function of the loci. They

worked offline at maximum reasoning effort with Pfam, Swiss-Prot, and programs

including HMMER, BLAST+, and Foldseek. Each model made 20 attempts per test, with up

to 15 h and 1 million output tokens per attempt. As a control, the prompt was given without

data or tools. A subset of tests was also run with less evidence: two sequences or two loci

without tools, or all loci with sequence tools only. In a separate recall test, Model 7 and

Mythos 5.2 were asked what they knew about each named organism, gene family, or

feature; no answer showed recall of the lead being tested, although Ebg and FRIDGE

predated the training cutoff of Model 7.

Claude Mythos 5 scored each report against a rubric of 5 to 10 claims. As a test of

specificity, look-alike tests were built for 12 leads from well-characterized systems, most of

them named in databases, and a blind judge rated whether the main claim of each report

was new, significant, and confidently stated.

## Metaproteomic search for homocysteate

Solirubrobacterales genomes were defined as carriers if they encoded a long GAA-reading

tRNA, an additional aminoacyl-tRNA synthetase, and a homocysteine synthase-like enzyme.

GAA usage at catalytic and invariant glutamates was compared between 63 carriers and 70

relatives. To examine the residue at GAA, agents reanalyzed published mass spectra from 38–41 farm, mire, bog, and forest soils (PXD011737 to PXD011739, PXD011891, PXD009096,

PXD019912, and PXD063748). Spectra were searched with programs written by the agents

(trypsin; precursor tolerance, 6 to 14 ppm, whole isolation window for farm soil; fragment

tolerance, 8 to 20 ppm) against proteins from the same soils or from 746 genomes of the

Genome Taxonomy Database with carrier-like codon usage. The homocysteate mass, first

seen in an exploratory search, was specified as a modification of glutamate (+35.967 Da).

Most searches allowed it only at GAA and included control masses and decoys; unmodified

peptides were filtered at a 1% false discovery rate in most searches (5% for farm soils). The

codons of each peptide were then read from soil DNA, and unmodified peptides were kept

only if assigned to carriers. Matches were inspected manually, and dozens that were

discordant with the codon and one contrary test were excluded. The remaining sites were

counted by codon.

In a post hoc analysis, peptides from 16 of the 30 forest soil runs were sequenced *de novo*

with an in-house program and matched to DNA reads. Agents selected 66 gene families in

which a peptide carried the homocysteate mass and scored their GAA and GAG positions

for this mass.

## Mapping of mitochondrial guide RNAs

Sequences of the *cox1*, *cob*, *nad1*, *nad4*, *nad5*, and *nad7* mRNAs were taken from public RNA 46 data of the flagellate 10D (CCAP 1982/1) . Their genes were sought in five seawater

metagenomes (940 million reads) that contained the 10D mitochondrial rRNA gene. Reads

were searched for 24-nt segments of each mRNA and, to detect cryptogenes, for 16-nt

segments with uridines removed; expected counts were scaled from the depth of the rRNA

gene or from gene depth in a relative.

Minicircle-like units with one short match to an mRNA were annotated as guide genes, and

their transcripts were identified in the RNA data. To reconstruct *cox1*, guides pooled from

three studies were joined by their overlaps. After inspection, 43 mRNA fragments

inconsistent with assembly from guides were excluded. To find partly assembled mRNAs, 18

RNA-seq runs of a sister lineage were searched for junctions between the common 5′

leader and an internal mRNA position. Such junctions were equally frequent in control mRNAs with neither guides nor detectable genes. The number of junctions at the first base

of a guide was compared with that expected by chance.

## Splicing analysis of ciliate exon arrays

Arrays of 1- and 2-nt exons were identified in long reads of *Campanella sinica*, *Epistylis* 51 *hentscheli*, and *Vorticella campanula* . To measure splicing, 94 arrays with RNA reads across

every splice junction were selected. Reads were kept if they matched an array exactly

(approximately 10% of reads) and spanned at least three introns. These 1,338 RNA reads

were weighted to correct for subsampling and scored for the share of introns removed.

To test for protein coding, TGA stop codons were counted in each frame of the longest

array per sequence group and compared with the number expected from the frequencies

of 1- and 2-nt exons in each array. To count genes, arrays of ten or more exons were

mapped to long-read assemblies, and spliced mRNAs supported by RNA reads (at least 90%

of 25-mers) were checked for a complete ORF.

## Shark receptor annotation and expression

Shark, ray, and chimaera genomes were searched with a sequence profile of the GPR139-

like family. Genes of the four known olfactory receptor families (OR, TAAR, V1R, and V2R)

were identified by profile search and counted if they encoded all seven transmembrane

helices without interruption. Expression was measured in public RNA-seq data from five

samples with olfactory tissue (three species), all already known to express the family, and

from two Greenland shark noses. Transcripts of this family and the four known olfactory 53 receptor families were counted to calculate the GPR139-like share. Including two nose-

enriched MS4A-like genes lowered this share below half in three of six species. Other shark

organs and the noses of seven other vertebrates were counted for comparison.

## Association analysis of Wolbachia repeat genes

C-to-T changes were counted among the rRNA gene copies of insect genome assemblies,

and 408 of 448 genomes could be classified as having (at least 10% of copies at any of seven

positions) or lacking (none at all seven) the changes. To find associated genes, agents

translated the genomes in six frames and split all ORFs of at least 120 codons into sevenresidue k-mers. From a random half, k-mers that passed frequency filters (including 2.5-

fold enrichment in changed genomes) were tested for association with the changes by a

Cochran-Mantel-Haenszel test stratified by genus, with Bonferroni correction for all 415

million.

The top-ranked k-mers all came from one family of *Wolbachia* repeat genes, with the top k-

mer lying in the repeats. This family occurs in four forms, of which the one with six

terminal repeats was analyzed further. Changes were counted in 864 moth and butterfly

species with or without this form.

## Inference of the Wolbachia repeat code

The tandem amino acid repeats were aligned to the DNA beside the C-to-T sites, with the

hypervariable residue of each repeat facing one base. The best-fitting alignments were

chosen using all sites, including those later held out. A residue-to-base code was fitted on

half of the aligned regions. Its accuracy on the other half was compared with the baseline

of always predicting the most common base. For reference, the TAL effector code was 59 scored on held-out natural targets of 14 effectors .

## Detection of ring swarms

DNA rings were identified in short-read assemblies of molds as small, A+T-rich contigs with

matching ends. They were searched for capsid genes and 19 core genes of giant viruses,

and hits were pooled across strains. Size, gene number, and gene length were measured in

23 libraries with at least 20 rings. Polymerase genes were also sought in all contigs and

reads of 59 positive strains. In seven long-read libraries, molecules that joined ring

sequence to chromosomes or to other rings were compared with the numbers expected if

rings were integrated or arrayed.

To determine prevalence, public sequencing libraries from 1,101 Mucorales strains were

surveyed without blinding. A strain was scored as positive if it had at least 20 rings and,

where annotated, four core gene families. Three positive libraries deposited under related

genera were reassigned to Mucorales by the sequence of a host gene. A further 27 held-out

strains were screened, none of which was positive. To assess inheritance, 316 rings of one

*Rhizopus microsporus* clone were sought in sequencing data from its published spore 60 lineage .

# Supplementary Information

**Supplementary Figure 1. Benchmarks of genome vision capability. (a)** Schematic of the exon benchmark. **(b)**

Exons found or missed by each method in an example window of *Agasicles hygrophila*. Found, all splice sites

matched. **(c-e)** Exon junctions found **(c)**, calls confirmed by RNA-seq reads **(d)**, and output tokens per window

**(e)**. Points, species; thick lines and bars, means. **(f)** Schematic of the annotation benchmark. **(g-l)** Annotated

features found in bacterial and archaeal genomes, by feature type. Other ncRNA, RNase P, tmRNA, SRP, and 6S

RNA. **(m)** Schematic of the genetic system classification benchmark. **(n)** Top three regions picked by each model

at a hand-picked locus of *Pantoea agglomerans*. Gold, reported antiphage defense gene. **(o)** Loci with the system

correctly named, for preprints posted before or after the training cutoffs. Thin lines, 95% intervals.

**Supplementary Figure 2. Leads, ratings, and origin of conjectures. (a)** Schematic of genome gazing. **(b)** DNA

read, by group. **(c)** Schematic of the novelty classes assigned by reviewing agents. **(d)** Leads by novelty class. **(e)**

Categorically new leads per 1,000 reports, by group, through week 9. **(f)** Five-point rubric, as in Fig. 2b. **(g)**

Flagged leads at or above each grade while Model 4 or Model 7 was in use (all models). **(h)** Fold increase in the

top-rated share between these periods under different grading prompts. Gray line, no change. **(i)** Output tokens

per week for Fig. 2e. **( j-k)** Conjectures by starting data **( j)** and by input from other teams **(k)**. Lines, 95%

intervals.

**Supplementary Figure 3. Design and benchmarks of VIA-align. (a)** Schematic of VIA-align, which uses the 66 scoring formula of DALI but does not run DaliLite. **(b)** Comparison of structure alignment programs. **(c-d)**

Shared domains found in two held-out sets **(c)** and in SCOPe pairs as isolated domains or whole chains **(d)**.

Lines, 95% intervals. **(e-f)** Relatives ranked above the first false hit in SCOPe40 domains **(e)** and whole chains **(f)**.

Only **(f)** ran VIA-align as a search that uses related chains. **(g)** Schematic of the test in **(h)**. **(h-i)** Core helices and

strands **(h)** and active-site residues **(i)** aligned between remote homologs. **( j)** Estimated time to align one query

with all structures. **(k)** Shared domains found in hard pairs against the time in **( j)**, which decreases to the right.

**Supplementary Figure 4. Target prediction and controls for FRIDGE. (a)** Schematic of the test for target site

depletion. **(b)** Predicted and reversed sites found and expected in FRIDGE-encoding genomes. One point is off

scale. **(c)** Depletion of exact sites and sites with one mismatch. Lines, 95% intervals. **(d)** FRIDGE-encoding

genomes by type. **(e)** Outcome of the cell-free cleavage screen. **(f)** Cleavage by wild-type FRIDGE orthologs and

RuvC mutants. Wild-type lanes are repeated from Fig. 3e.

**Supplementary Figure 5. Coral nucleases. (a)** Nuclease loci in coral genomes, to scale, with nuclease domains

widened. White, partial or altered copies. **(b)** Eco29kI and the tested coral proteins, aligned at the first catalytic

residue. Ticks, catalytic residues; gold, active proteins. **(c)** Alignment of Eco29kI and the three active proteins at

the catalytic residues. **(d-e)** Lambda DNA after incubation with serially diluted proteins **(d)** and controls **(e)**.

Bands near 1 kb, gene templates and an Eco29kI fragment.

**Supplementary Figure 6. Animal inteins. (a)** Intein copies in assembled genomes. Points, genomes; vertebrates,

pooled. **(b)** Estimated copies in groups seen only in unassembled reads. **(c)** SDS-PAGE as in Fig. 3k, for all five

inteins, a known archaeal intein, and an intein-free size marker. The first four inteins are repeated from Fig. 3k.

Arrowheads, full-length and spliced proteins; white lines, reordered lanes. **(d)** Schematic of the test for intein

movement. **(e)** Divergence of inteins and flanking polymerases between Polinton copies.

**Supplementary Figure 7. Controlled campaigns by team size and grader. (a-b)** All leads **(a)** and top-rated leads

1. **(b)** after 24 hours. Lines, standard errors. **(c-e)** Top-rated leads in longer runs of Model 7 by time **(c)** and by

output tokens **(d-e)**. Dashed box, region enlarged in **(e)**; points, end of run. **(f)** Top-rated leads also found by a

separate team of 100 agents. **(g)** Schematic of the regrading test. **(h)** Spearman correlation between grades of

the same leads. Diagonal, two grades by one model. **(i)** Top-rated leads per token of Model 7 relative to Mythos

5.2, pooled over team sizes, by grading model. Dashed line, grades used in Fig. 4; lines, 95% intervals. **( j)** Roles

seen in the logs of agent teams.

**Supplementary Figure 8. Rederivation test in detail. (a)** Schematic of the levels of evidence. Level 4 was used in

Fig. 4j and **(b-e)**. **(b)** Attempts that stated the main claim, with and without data. Lines, 95% intervals. **(c)**

Conjectures by the share of attempts that stated the main claim. **(d-e)** As in **(b)**, for original and narrowed main

claims **(d)** and for conjectures and other tested leads **(e)**. **(f)** As in **(b)**, by level of evidence. **(g)** Schematic of the

specificity control. **(h)** Reports judged new and significant, for new leads and similar known systems.

**Supplementary Figure 9. Further evidence for a 23rd amino acid, guide-built mRNAs, and exons shorter than**

**a codon. (a)** Genomes with each gene in two lineages of soil Solirubrobacterales and in related bacteria. **(b)**

Usage of A-ending Glu, Lys, and Gln codons in carriers and relatives. **(c)** GAA and GAG sites with the mass of

homocysteate (Hca) in selected gene families of a forest soil. **(d)** Gene fragments expected and found for six

mRNAs in seawater metagenomes. **(e)** Guide genes tiled along the *cox1* mRNA. **(f)** RNA read in which the leader

joins the *nad7* mRNA at the first base of a guide. Dots, G-U pairs. **(g)** Example exon array gene of *Epistylis*

*hentscheli*, with short exons widened. **(h)** TGA stop codons in each reading frame of the spliced arrays. Dotted

line, expected count.

**Supplementary Figure 10. Further evidence for shark receptors,** ***Wolbachia*** **repeat proteins, and ring swarms.**

1. **(a)** Intact receptor genes per genome, by family. **(b)** Expression of GPR139-like genes and the four known

olfactory receptor families. Points, samples. **(c)** Representative *Wolbachia* repeat proteins of each form, to scale.

1. **(d)** Schematic of the k-mer search and code inference. Gold G, base paired with the changed C. **(e)** Genomes

that encode the top-ranked k-mer. **(f)** Pairs of related moth and butterfly species in which only one has C-to-T

changes. **(g)** Bases aligned to each variable residue. **(h)** Accuracy on held-out bases. Bars, range over splits. **(i)**

Viral polymerase genes in strains with ring swarms. **( j)** Gene content of rings, by host genus.

# Supplementary Note 1. Description of VIA-align

Protein structure is conserved longer than sequence, so structural alignment can relate

proteins whose sequences no longer resemble each other. Predicted structures, however,

are whole chains in which a shared domain may make up a small part of each protein. 70 Programs that superpose whole chains, such as TM-align , often lose a domain that is 66,67 embedded in a long chain. DALI instead compares the pattern of distances between

residues in each protein and scores domain-sized pieces separately, so it can find a shared

domain inside a long chain, but it is too slow to compare millions of structures all-by-all. 69 Foldseek reaches this scale by encoding structures as strings of letters, but it finds fewer

distantly related pairs than DALI (Supplementary Fig. 3b-c). VIA-align was built to apply the

comparison of DALI at the scale of the AlphaFold Database (Supplementary Fig. 3a).

VIA-align works in three steps. First, a small neural network describes each residue by its

amino acid and surrounding backbone, and chains that share similar residues in the same

order are ranked as candidate pairs. Second, each pair is aligned on its own, without

comparing amino acids. Both chains are split into compact pieces, and the pair is scored by

its best-matching pieces, so that a shared domain is judged at its own size. Third, each

alignment is refined from starting points suggested by other structures. If A aligns with B

and B aligns with C, the path through B proposes how A aligns with C. Such paths also add

pairs during the search. The Claude agents that built the program proposed its name for

this step, in which A is aligned to C via B.

Given only two chains, VIA-align uses the second step alone. It then finds about as many

shared domains as DaliLite, including domains embedded in long chains, in several

hundred-fold less computing time (Supplementary Fig. 3c-d,j-k). On the 248 hard pairs

never met in development, it led DaliLite by 2.3 points (95% interval, −4.4 to 10.4). As a

search, it also draws on the other structures in the set and ranks more relatives above the

first false hit (Supplementary Fig. 3f). As a result, the rank and alignment of a pair depend

on the set that is searched. The search score was also fitted on cataloged protein families.

The all-by-all comparison stores which residues align in every hit, which links unannotated

proteins to characterized ones residue by residue.
