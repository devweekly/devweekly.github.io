---
title: "Scaling agentic discovery reveals anomalous biological phenomena"
published: 2026-12-17
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena
date_evidence: "The linked announcement says this is “a technical paper that we’re also posting today” beneath “Published Dec 17, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# Scaling agentic discovery reveals anomalous biological phenomena
URL: https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena

## Scaling agentic discovery reveals anomalous biological phenomena

Peter H. Yoon *, Jonah Kallenbach *, Tianyi Peng *, Raul S. Molina *, Chew Chai, Anqi Chen, Alex Lorenz, Januka S. Athukoralage, Peter Yin, Jacob A. Blum, Benjamin R. Doughty, Ethan B. Richman, Eli L. Moss, Morgan L. Maeder, Jonathan Hsu, Katherine Grue, Ammar Rizvi, Eric Kauderer-Abrams †, Matthew G. Durrant †, Nicholas T. Perry †

Anthropic, San Francisco, CA, USA

### Abstract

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
*These authors contributed equally.  
†Correspondence: ekabrams@anthropic.com, mdurrant@anthropic.com,  
nicholasp@anthropic.com  

### Introduction

Public biological datasets encompassing genomes, proteomes, and predicted structures are  
a valuable and rapidly growing resource for discovery 1–3. However, their enormous size and  
rapid growth have limited their impact, as their analysis is restricted to groups with  
sufficient computational expertise and biological judgment. Bioinformatic pipelines can  
search these datasets at scale, but typically detect features selected in advance, capturing  
only a small fraction of what the datasets contain. Even then, the outputs of these pipelines  
can be too vast for experts to manually inspect and interpret 4–6.  
Artificial intelligence (AI) agents could close this gap by flexibly exploring and analyzing  
these datasets at scale. Agents, often collaborating in large teams, have made major  
advances in mathematics and software 7–11, where verifiability gives instant feedback and  
allows rapid iteration. In biology, most questions can only be answered by experiment,  
which can be slow and costly. Often, only a few hypotheses can be tested, so reasoning and  
judgment in deciding which ones to pursue play a major role in biological discovery. To  
drive progress without immediate feedback from experiments, agents would need to  
exercise such judgment themselves.  
We previously observed this kind of judgment when we asked Claude agents to find new  
reverse transcriptase systems through their partner proteins. One agent went beyond the  
initial request and instead flagged a reverse transcriptase system that colocalized with an  
unusual non-coding repeat array 12. We therefore wondered how large swarms of agents  
would perform if given large datasets and broad freedom to use their own judgment on  
what to explore.  
Here, we show that agents can exercise their judgment and analytical capabilities across  
diverse data types to uncover new biology. Exploring genomes, transcriptomes, proteomes,  
and protein structures, we observed agents record and rank millions of research leads.  
Agentic discovery is repeatable and scales, as more capable models find many more top  
rated leads and larger teams find them sooner. We curate well-supported and potentially  
significant leads that we call conjectures. We verify four conjectures experimentally and  
describe others that await testing, including a candidate 23rd amino acid, putative new  
1  

mechanisms of RNA splicing and assembly, and a potential genome editor. We share hundreds more through the Claude Conjectures catalog, an open resource of conjectures for the community to evaluate and pursue.

### Results

Lead generation from distinct biological data types  
To observe what agents can find in existing public data, we staged different biological  
datasets for Claude models to explore in open-ended research campaigns (Fig. 1a). These  
campaigns primarily used two internal Claude models, Model 4 and Model 7. Some  
campaigns were fully autonomous while others incorporated human expert feedback to  
refine and expand leads (Methods). In each, agents freely analyzed the data and developed  
new software to generate leads, and often drew inferences by reading the data directly  
without using analysis tools (Supplementary Fig. 1).  
Together, the campaigns produced approximately 2.3 million unique leads, of which about  
331,000 were flagged as promising and further reviewed and extended by other agents.  
Agents were not isolated from each other, and leads were often derived from cross  
campaign collaborations (Supplementary Fig. 2k). Agents filtered the leads based on the  
strength of the supporting evidence and potential impact, and posted ~60,000 to a forum  
for human review (Methods). From these, we engaged with ~2,000, ultimately curating 270  
conjectures for reporting in this study (Fig. 1a; Supplementary Fig. 2j; Methods).  
Our three main campaigns explore data with different levels of processing: raw sequence, a  
published analysis, and an agent-built resource. In the first campaign, we gave agents ~600  
billion bases from ~530,000 genomes and contigs, broken into windows of up to 64 kb, and  
asked Claude to use its ability to interpret raw DNA without tools to identify existing and  
novel genetic elements 12. Agents with access to tools then followed up on these candidates.  
We call this general approach “genome gazing.” This was by far our largest campaign and  
generated the majority of our ~2.3 million distinct leads (Fig. 1b; Supplementary Fig. 2a-e).  
In the second campaign, agents re-examined a published analysis, FLSHclust 4, a database of  
~130,000 protein clusters associated with DNA repeat arrays, and recorded about 7,600  

leads (Fig. 1c). In the third, agents derived 73,000 leads after developing VIA-align, a rapid protein structure search and alignment program, and comparing 2.6 trillion pairs of 2.27 million protein structures all-by-all 3,13(Fig. 1d; Supplementary Fig. 3; Supplementary Note 1).

Figure 1. Agentic research campaigns from diverse data sources. (a) Schematic of agentic research with human review. (b) Schematic of genome gazing, in which agents read raw DNA and note unusual features. (c) Schematic of exploring human-processed genomics data (FLSHclust 4). (d) Schematic of protein structural comparison campaign, driven by an agent-built atomic aligner (VIA-align).

Three months of agentic discovery  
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
(Fig. 2g; Supplementary Fig. 1m-o), in line with rising general capability across Claude  
models 14,15. The same held for the bioinformatic tool development that underlies our  
structural comparisons 16 (Fig. 2h). Teams of 10 agents for both models built fast and  
accurate structural alignment tools when given this task, yet Model 7 repeatedly built a  
pipeline that was more sensitive and two to six times faster (Fig. 2h). Consistent with this  
improved benchmark performance, ~75% of curated conjectures were first found after the  
switch to Model 7, which ran for only 4 weeks compared to 7 weeks with Model 4 (Fig. 2i).  

Figure 2. Discovery accelerated as a more capable model came into use. (a) Schematic of how agents record and rate leads. (b) Five-point rubric used to rate the significance of each lead. (c) Plot of cumulative leads over the duration of the campaign. (d) Leads by rating while Model 4 or Model 7 was in use (all models). (e) Top-rated leads per billion tokens per week. (f-g) DNA sequence analysis benchmarks for exon/intron classification, scored as exon junctions (f), and genetic system classification (g). Capability index, AECI (Anthropic's version of the Epoch Capabilities Index). (h) Bioinformatic tool building benchmark for protein structural analysis. (i) Cumulative conjectures by week first found; points, when each example reached the form described. Bands, 95% intervals.

Conjecture verification by experimentation  
To determine whether conjectures hold up experimentally, we tested four early examples  
spanning the three campaigns.  
ebg operon hydrolyzes galactosyl-hydroxylysine  
Even in Escherichia coli, many operons have no known function. The ebg operon encodes a  
two-component beta-galactosidase (EbgA and EbgC) whose natural substrate has remained  
unknown for over 50 years 17,18(Fig. 3a). Ebg is related to the lactose-digesting enzyme LacZ  
but cannot normally support growth on lactose 17,19,20, suggesting that it acts on a different  
substrate. Investigating this locus in a genome gazing campaign, agents noticed a  
negatively charged active site in EbgA, a neighboring amino acid transporter, and a nearby  
gene linked to collagen metabolism 21–24. Synthesizing these observations, agents proposed  
that the substrate is galactosyl-hydroxylysine (Gal-Hyl), a positively charged, galactose  
bearing amino acid found in animal collagen 24,25.  
To test this proposal, we incubated Gal-Hyl with purified EbgA, with or without its partner  
EbgC, and separated the products by thin-layer chromatography. EbgA with EbgC released  
galactose and hydroxylysine substantially faster than LacZ, which performed similarly to a  
catalytically inactivated system and EbgA alone (Fig. 3b). Together, these results suggest  
that the ebg operon evolved to use Gal-Hyl, a collagen breakdown product that  
commensals like E. coli could encounter in their animal hosts 25.  
RNA-guided nucleases that recognize restriction-sized sites  
In CRISPR systems, repeat arrays encode the guide RNAs that direct a nuclease to its  
target, so a protein found beside repeats may be a new programmable enzyme. Among such  
proteins in FLSHclust 4, an agent flagged a family whose RuvC nuclease domain is  
homologous to those of the RNA-guided TasR nucleases 26 and IS110 bridge recombinases 27  
(Fig. 3c). We named this system FRIDGE (five-ribonucleotide-instructed dual-guide  
endonucleases).  
Agents noticed that each repeat contains two variable five-base segments, and inferred  
that they act as guides that together specify a target site, as in TasR and IS110. Guides this  
7  
short would match sites in their own genome by chance. Reasoning that an active nuclease  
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
Restriction-like nucleases and inteins in animals  
A shared fold can help predict the function of a protein even when its relatives lie in  
another domain of life. From the protein fold campaigns, we followed up on two enzyme  
domains agents discovered in animals that were believed to be largely restricted to  
prokaryotes.  
The first is related to restriction enzymes, which bacteria use to cleave foreign DNA and  
which are almost unknown in eukaryotes 28,29. In 50 species of stony corals, agents found  
relatives of a bacterial restriction nuclease that keep its catalytic residues, but lack its  
motif-reading residues and partner methylase (Fig. 3f; Supplementary Fig. 5a-c). The gene  
has introns and sits at a conserved locus on coral chromosomes, which rules out  
contamination. Of twelve that we tested in a cell-free system, three degraded phage DNA,  
whereas their catalytic mutants did not (Fig. 3g-h; Supplementary Fig. 5b,d-e). These  
results suggest that corals have domesticated a restriction enzyme for an unknown  
purpose, much as bacteria domesticated restriction enzymes for mismatch repair 30.  
The second is inteins, protein segments that splice themselves out of a host protein and  
have not been described in animal genomes 31. Agents found them in the DNA polymerases  

of genome-resident Polinton transposons 32,33in at least ten animal phyla, from sea slugs to brittle stars, where they interrupt the active site of the enzyme and can number over a hundred per genome (Fig. 3i; Supplementary Fig. 6a-b). All five that we placed between SNAP-tag and GFP gave the spliced product, whereas mutants that lack the catalytic asparagine gave none (Fig. 3j-k; Supplementary Fig. 6c). Like microbial inteins that spread by homing 34, animal inteins carry predicted endonucleases and appear to move between Polinton copies (Supplementary Fig. 6d-e), suggesting that they may act as a new type of natural gene drive in animals.

Figure 3. Experimental support for agentic conjectures. (a) Schematic of the ebg locus in E. coli and the proposed Gal-Hyl hydrolysis. (b) Thin-layer chromatography of purified enzymes with Gal-Hyl. STD, standards. (c) Comparison of IS110, TIGR-TasR, and FRIDGE loci and guides. (d) Schematic of RNA-guided DNA cleavage assay. (e) Cleavage of target and non-target DNA by four FRIDGE orthologs. Arrowheads, cut product. (f) Comparison of restriction enzymes and their coral relatives. (g) Schematic of cell-free DNA cleavage assay. (h) Phage DNA after incubation with three coral proteins and their mutants. (i) An archaeal polymerase and the polymerase of a sea slug Polinton, to scale. (j) Schematic of fluorescent intein splicing reporters. (k) SDS-PAGE of unheated cell-free samples encoding intein reporters from several species. Arrowheads, full-length and spliced proteins.

Autonomous discovery scales with model capability and team size  
Human scientists helped guide many of the campaigns described so far, and these  
campaigns also varied in agent model, agent team size, and supplied data. We therefore  
asked whether agents could find significant leads without supervision. To test this, we ran  
controlled campaigns without human input, in which teams of 1 to 100 agents searched the  
three campaign datasets for 24 hours (Fig. 4a; Supplementary Fig. 7j; Methods).  
We found that model capability is a major driver of both the number and the quality of  
leads. With 30 agents, Model 7 produced the most leads (Fig. 4b), and its margin was even  
larger for top-rated leads (Fig. 4c), where it led in all three datasets (Fig. 4d-f) and at every  
team size (Supplementary Fig. 7a-b). Notably, top-rated leads per token rose roughly  
exponentially with model capability 14,15, increasing about 50-fold across six models (Fig. 4g;  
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

Figure 4. Top-rated leads and rederivation scale with model capability. (a) Schematic of the controlled 24-hour campaigns. (b-c) All leads (b) and top-rated leads (c) of 30-agent teams over time. (d-f) Top-rated leads by initial data source. (g) Top-rated leads per billion tokens and capability index (AECI); line, exponential fit. (h) Estimated time for smaller teams of Model 7 to match 24 hours of 100 agents; lines, range of estimates. (i) Schematic of the rederivation test. (j-k) Share of claims recovered for each conjecture, sorted by mean (j), and for the highlighted examples (k).

Compelling AI-generated conjectures  
These recent advances in model capability have led to an abundance of compelling  
conjectures that we have yet to explore experimentally. We describe six of these in detail  
here.  
A candidate 23rd amino acid  
Beyond the standard 20 amino acids, only selenocysteine and pyrrolysine are known to be  
genetically encoded, and both are normally read from stop codons 35,36. Agents found that  
several genera of soil Solirubrobacterales avoid the glutamate codon GAA at conserved  
glutamates and encode an unusually long tRNA that reads this codon (Fig. 5a;  
Supplementary Fig. 9a-b). These bacteria also encode an additional aminoacyl-tRNA  
synthetase next to an enzyme related to homocysteine synthase 37(Fig. 5a; Supplementary  
Fig. 9a). Agents proposed that the enzyme makes a new amino acid and the synthetase  
loads it onto the long tRNA, listing homocysteate as a top candidate before looking for  
further evidence.  
To test this, agents turned to public soil metaproteomes from four locations 38–41 that  
contain these bacteria. More than 100 unique positions encoded by GAA had the mass of  
homocysteate (165.010 Da; Supplementary Fig. 9c). In contrast, the mass of glutamate  
(129.043 Da) appeared mostly at the other glutamate codon, GAG, even within the same  
peptide (Fig. 5a; Methods). These bacteria may therefore encode a 23rd amino acid, which  
would be the first new genetically encoded amino acid since 2002 (refs. 42,43), and the first  
to replace a standard amino acid at a sense codon across many genes.  

mRNAs assembled from guide RNAs In the mitochondria of trypanosomes and their relatives, many genes lie on a circular genome (the maxicircle) as damaged cryptogenes. Guide RNAs encoded on separate DNA minicircles direct the insertion and deletion of uridines in their mRNAs to restore complete coding sequences 44,45. While surveying RNA editing in related organisms, agents found that at least six mitochondrial mRNAs of the marine flagellate 10D (ref. 46) appeared to have no associated gene or cryptogene DNA (Fig. 5b; Supplementary Fig. 9d).

Agents therefore turned to searching for partial DNA matches to these mRNAs. This revealed thousands of ~800 bp minicircle-like DNAs, each carrying a ~35 nt match to the RNA between conserved flanks. These DNAs are transcribed into antisense RNAs with the uridine tail of trypanosome guide RNAs, suggesting that they act as guides. Joined by their overlaps, they spell more than 500 codons of the essential mitochondrial gene cox1 (Supplementary Fig. 9e). In samples from several relatives, we also found partly assembled transcripts that begin where guides do, capturing the assembly in progress (Fig. 5b; Supplementary Fig. 9f). These results suggest that these mRNAs have no single gene of their own and are instead assembled from small guide RNAs in a stepwise 3′ to 5′ manner (Fig. 5b). Which enzymes copy the guides into the mRNA, how the correct order is ensured, and why this lineage abandoned ordinary genes remain to be determined.

Exons shorter than a triplet codon  
Splicing normally joins exons that span many triplet codons, with occasional exceptions  
where a gene has one or a few exons that are shorter than a codon 47–50. While searching  
2,774 RNA-seq datasets for hypervariable transcripts, agents found arrays of short, regularly  
spaced repeats in the genes of peritrich ciliates. The repeats were the short introns known  
in this group of organisms 51, yet they are separated by 1-nt and 2-nt exons that alternate  
throughout the gene. Campanella sinica, Epistylis hentscheli, and Vorticella campanula  
together carry such arrays in about 700 genes in their DNA genomes (Fig. 5c), and most  
RNA reads across these unusual genes show the short exons spliced together and the  
intron repeats removed (Supplementary Fig. 9g; Methods). Only the stop codon TGA is  
depleted in the reading frame that joins each 1-nt exon to the next 2-nt exon  
(Supplementary Fig. 9h). Collectively, these data suggest that these ciliates assemble coding  
sequences one or two nucleotides at a time via splicing.  
A new family of shark olfactory receptors  
Sharks are famed for their sense of smell and can detect amino acids at nanomolar  
concentrations 52, yet their genomes encode only a few dozen genes from the four families  
of known olfactory receptors, compared with up to a thousand in many other vertebrates 53.  
While examining organ-specific receptors in RNA from the cloudy catshark (Scyliorhinus  
14  

torazame) 54, an agent found four genes that were specific to an olfactory sac library and that were annotated as the brain receptor GPR139. Surprised to find four copies of a brain receptor expressed only in the nose, agents searched shark genomes directly and found a large family of uncharacterized receptor genes, which catalogs mostly omit or list as GPR139-like. Earlier studies had listed some members or relatives of this family but did not link these genes to the nose 55,56. This family usually has hundreds to thousands of intact genes in sharks, rays, and chimaeras, and agents hypothesized they may be directly involved in olfaction (Fig. 5d; Supplementary Fig. 10a). Accordingly, agents observed in RNA-seq data from five olfactory samples of three shark species that GPR139-like transcripts are expressed 24- to 42-fold more than genes from the other four vertebrate olfactory families (Fig. 5d; Supplementary Fig. 10b). In one species they were at least 27-fold higher in the nose than in four non-gonadal organs, suggesting tissue-specific expression (Supplementary Fig. 10b). If these receptors are expressed in olfactory neurons and respond to odorants, they would form a previously unrecognized major family of olfactory receptors in cartilaginous fish.

A candidate base editor in Wolbachia  
Symbionts can pass DNA to their hosts, but to our knowledge none is known to edit host  
genes. While surveying rRNA genes across eukaryotes, agents found that many moths and  
butterflies carry C-to-T changes at specific sites in their rRNA genes. In a k-mer-based  
genome-wide association scan of 448 genomes, agents found that the top hits mapped to a  
family of proteins with tandem amino acid repeats that originates from the insect symbiont  
Wolbachia (Supplementary Fig. 10c-e). Moreover, 80% of moth and butterfly species with  
these genes, in Wolbachia or on insect chromosomes, carried the changes, compared with  
8% without (Fig. 5e; Supplementary Fig. 10f).  
To explain this association, agents proposed that these repeat-containing proteins bind and  
modify the changed sites. Consistent with this, one hypervariable residue of each repeat  
tends to match one base beside the changed site, as in TAL effectors 57,58. This code (Fig. 5e)  
correctly predicted 58 to 70% of target bases, compared with 31% for a control. A similar  
test using TAL effectors on their natural targets predicted 72% of bases 59(Supplementary  
15  

Fig. 10g-h; Methods). The proteins lack a known deaminase domain, so the mutagenic activity may lie in their conserved C-terminus or in a partner recruited in trans. If confirmed, this system would constitute a natural, programmable base editor and reveal a symbiont that edits the genes of its host.

Virus-like circular DNA swarms in molds  
Most viruses encode their genes on a single molecule, either within a capsid during  
infection or stored within a genome of a host organism. Agents exploring short-read  
sequencing of mold genomes discovered hundreds of similar-length circular DNAs. This  
collection of DNAs, most encoding one gene, includes 15 of 19 giant virus core genes  
needed for transcription and DNA replication, but lacks the genes encoding the capsid,  
suggesting some alternative mobilization mechanism (Fig. 5f; Supplementary Fig. 10i-j).  
These circular DNAs discovered by our agent swarms occur in 235 of 1,101 Mucorales  
strains, and appear to be vertically inherited for up to at least ten generations in one  
published lineage 60. The replication and inheritance mechanism is unclear, but the  
maintenance of transcription machinery and the similar size of rings within a sample  
despite variable gene length (Fig. 5f) suggests the ring swarm is a mobile genetic element  
distributed across many molecules that are maintained and inherited together. We named  
these elements ring swarms, and suggest that they represent a new type of genetic entity  
distinct from viruses and plasmids 61–64.  

Figure 5. Six conjectures that await experimental tests. (a) Proposed encoding of homocysteate (Hca) by GAA, and a mass spectrum of an RNA polymerase α peptide with both GAA and GAG codons, from farm soil (ref. 38). (b) Proposed assembly of mRNAs from guide RNAs, and the share of gaps that end at a guide in a sister lineage. (c) Splicing of 1 and 2 nt exons, and the number of genes with exon arrays. (d) Candidate shark olfactory receptors, and their expression in five nasal samples of three other species. (e) Proposed base editing by Wolbachia repeat proteins, and C-to-T changes in species with and without the gene. (f) DNA ring swarms with giant virus genes, and the sizes of rings and their genes. n, mold samples.

### Discussion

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

As high-quality hypotheses become abundant, curiosity and capacity to experimentally validate interesting mechanisms will remain the limiting resources in science. The novel biology uncovered in this work is already far more than one group can pursue, and testing at a larger scale is needed to learn how often conjectures hold. We have therefore released our conjectures with their supporting evidence on a public website (https:// conjectures.claude.com). We are also releasing VIA-align as an open-source tool and a public version of our metagenomic database, mgdb, as a connector for Claude (https:// conjectures.claude.com/methods/mgdb). These conjectures and resources offer an early look at a new way of making biological discoveries. Biology may be at a turning point, after which the pace of discovery rises principally with the capability of agents tasked with understanding it.

### References

(1) R. Chikhi et al., Logan: Planetary-scale genome assembly surveys life's diversity. bioRxiv [Preprint] (2024). doi:10.1101/2024.07.30.605881

(2) J. Jumper et al., Highly accurate protein structure prediction with AlphaFold. Nature 596, 583–589 (2021). doi:10.1038/s41586-021-03819-2

(3) I. Barrio-Hernandez et al., Clustering predicted structures at the scale of the known protein universe. Nature 622, 637–645 (2023). doi:10.1038/s41586-023-06510-w

(4) H. Altae-Tran et al., Uncovering the functional diversity of rare CRISPR-Cas systems with deep terascale clustering. Science 382, eadi1910 (2023). doi:10.1126/science.adi1910

(5) S. Doron et al., Systematic discovery of antiphage defense systems in the microbial pangenome. Science 359, eaar4120 (2018). doi:10.1126/science.aar4120

(6) E. Mordret et al., Protein and genomic language models uncover the unexplored diversity of bacterial immunity. Science 392, eadv8275 (2026). doi:10.1126/science.adv8275

(7) Anthropic, Formalizing Fermat's Last Theorem (2026). https://www.anthropic.com/ research/formalizing-fermats-last-theorem

(8) Math Inc., Introducing Gauss, an agent for autoformalization (2025). https://www.math.inc/ gauss

(9) N. Carlini, Building a C compiler with a team of parallel Claudes. Anthropic Engineering (2026). https://anthropic.com/engineering/building-c-compiler

(10) W. Lin, Scaling long-running autonomous coding. Cursor (2026). https://cursor.com/blog/ scaling-agents

(11) Anthropic, Safely scaling multi-agent teams with Claude Fable 5.2. claude.dev (2026). https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/

(12) P. H. Yoon et al., Autonomous AI agents discover reverse transcriptases with tandem repeat arrays. bioRxiv [Preprint] (2026). doi:10.64898/2026.10.05.755809

(13) M. Varadi et al., AlphaFold Protein Structure Database in 2024: providing structure coverage for over 214 million protein sequences. Nucleic Acids Research 52, D368–D375 (2024). doi:10.1093/nar/gkad1011

(14) A. Ho, J.-S. Denain, D. Atanasov, S. Albanie, R. Shah, A Rosetta Stone for AI benchmarks. arXiv 2512.00193 [Preprint] (2025).

(15) METR, Independent assessment of AI R&D acceleration at Anthropic in October 2026 (5 November 2026). https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration assessment/

(16) Anthropic, How Claude is uplifting biomolecular modeling (17 September 2026). https:// www.anthropic.com/research/claude-uplifts-biomolecular-modeling

(17) J. H. Campbell, J. A. Lengyel, J. Langridge, Evolution of a second gene for β-galactosidase in Escherichia coli. Proceedings of the National Academy of Sciences 70, 1841–1845 (1973). doi:10.1073/pnas.70.6.1841

(18) A. C. Elliott et al., The catalytic consequences of experimental evolution. Studies on the subunit structure of the second (ebg) β-galactosidase of Escherichia coli, and on catalysis by ebgab, an experimental evolvant containing two amino acid substitutions. Biochemical Journal 282, 155–164 (1992). doi:10.1042/bj2820155

(19) B. G. Hall, Changes in the substrate specificities of an enzyme during directed evolution of new functions. Biochemistry 20, 4042–4049 (1981). doi:10.1021/bi00517a015

(20) B. G. Hall, The EBG system of E. coli: origin and evolution of a novel β-galactosidase for the metabolism of lactose. Genetica 118, 143–156 (2003). doi:10.1023/A:1024149508376

(21) Y. Kurakata et al., Structural insights into the substrate specificity and function of Escherichia coli K12 YgjK, a glucosidase belonging to the glycoside hydrolase family 63. Journal of Molecular Biology 381, 116–128 (2008). doi:10.1016/j.jmb.2008.05.061

(22) T. Miyazaki et al., Structure of a bacterial glycoside hydrolase family 63 enzyme in complex with its glycosynthase product, and insights into the substrate specificity. FEBS Journal 280, 4560–4571 (2013). doi:10.1111/febs.12424

(23) T. Miyazaki, A. Nishikawa, T. Tonozuka, Crystal structure of the enzyme-product complex reveals sugar ring distortion during catalysis by family 63 inverting α-glycosidase. Journal of Structural Biology 196, 479–486 (2016). doi:10.1016/j.jsb.2016.09.015

(24) T. Miyazaki, Structure-function relationships of glycoside hydrolases belonging to family 63 (in Japanese). Doctoral thesis, Tokyo University of Agriculture and Technology (2014), section 4-4-7. https://tuat.repo.nii.ac.jp/record/1189

(25) L. Moro, R. S. P. Mucelli, C. Gazzarrini, C. Modricky, F. Marotti, B. de Bernard, Urinary β-1galactosyl-O-hydroxylysine (GH) as a marker of collagen turnover of bone. Calcified Tissue International 42, 87–90 (1988). doi:10.1007/BF02556339

(26) G. Faure et al., TIGR-Tas: A family of modular RNA-guided DNA-targeting systems in prokaryotes and their viruses. Science 388, eadv9789 (2025). doi:10.1126/science.adv9789

(27) M. G. Durrant et al., Bridge RNAs direct programmable recombination of target and donor DNA. Nature 630, 984–993 (2024). doi:10.1038/s41586-024-07552-4

(28) D. S. Milner, J. G. Wideman, C. W. Stairs, C. D. Dunn, T. A. Richards, A functional bacteria derived restriction modification system in the mitochondrion of a heterotrophic protist. PLOS Biology 19, e3001126 (2021). doi:10.1371/journal.pbio.3001126

(29) A. Bernheim, J. Cury, E. Z. Poirier, The immune modules conserved across the tree of life: Towards a definition of ancestral immunity. PLOS Biology 22, e3002717 (2024). doi:10.1371/ journal.pbio.3002717

(30) C. Ban, W. Yang, Structural basis for MutH activation in E. coli mismatch repair and relationship of MutH to restriction endonucleases. EMBO Journal 17, 1526–1534 (1998). doi:10.1093/emboj/17.5.1526

(31) C. M. Green, O. Novikova, M. Belfort, The dynamic intein landscape of eukaryotes. Mobile DNA 9, 4 (2018). doi:10.1186/s13100-018-0111-x

(32) M. Krupovic, J. H. Kuhn, M. G. Fischer, E. V. Koonin, Natural history of eukaryotic DNA viruses with double jelly-roll major capsid proteins. Proceedings of the National Academy of Sciences 121, e2405771121 (2024). doi:10.1073/pnas.2405771121

(33) V. V. Kapitonov, J. Jurka, Self-synthesizing DNA transposons in eukaryotes. Proceedings of the National Academy of Sciences 103, 4540–4545 (2006). doi:10.1073/pnas.0600833103

(34) A. Burt, V. Koufopanou, Homing endonuclease genes: the rise and fall and rise again of a selfish element. Current Opinion in Genetics & Development 14, 609–615 (2004). doi:10.1016/ j.gde.2004.09.010

(35) N. Krahn, J. T. Fischer, D. Söll, Naturally occurring tRNAs with non-canonical structures. Frontiers in Microbiology 11, 596914 (2020). doi:10.3389/fmicb.2020.596914

(36) T. Mukai et al., Facile recoding of selenocysteine in nature. Angewandte Chemie International Edition 55, 5337–5341 (2016). doi:10.1002/anie.201511657

(37) F. Hasebe, K. Adachi, C. Maruyama, Y. Hamano, Discovery of a novel methionine biosynthetic route via O-phospho-L-homoserine. Applied and Environmental Microbiology 90, e01247-24 (2024). doi:10.1128/aem.01247-24

(38) Z. Li et al., Genome-resolved proteomic stable isotope probing of soil microbial communities using 13CO2 and 13C-methanol. Frontiers in Microbiology 10, 2706 (2019). doi:10.3389/fmicb.2019.02706

(39) B. J. Woodcroft et al., Genome-centric view of carbon processing in thawing permafrost. Nature 560, 49–54 (2018). doi:10.1038/s41586-018-0338-1

(40) R. M. Wilson et al., Soil metabolome response to whole-ecosystem warming at the Spruce and Peatland Responses under Changing Environments experiment. PNAS 118, e2004192118 (2021). doi:10.1073/pnas.2004192118

(41) U. Karaoz et al., Soil proteogenomics uncover microbial strategies for soil depth-specific carbon cycling under whole-soil warming conditions. Nature Communications 17, 10740 (2026). doi:10.1038/s41467-026-78137-0

(42) G. Srinivasan, C. M. James, J. A. Krzycki, Pyrrolysine encoded by UAG in Archaea: charging of a UAG-decoding specialized tRNA. Science 296, 1459–1462 (2002). doi:10.1126/ science.1069588

(43) B. Hao et al., A new UAG-encoded residue in the structure of a methanogen methyltransferase. Science 296, 1462–1466 (2002). doi:10.1126/science.1069556 23

(44) R. Benne et al., Major transcript of the frameshifted coxII gene from trypanosome mitochondria contains four nucleotides that are not encoded in the DNA. Cell 46, 819–826 (1986). doi:10.1016/0092-8674(86)90063-2

(45) B. Blum, N. Bakalara, L. Simpson, A model for RNA editing in kinetoplastid mitochondria: "guide" RNA molecules transcribed from maxicircle DNA provide the edited information. Cell 60, 189–198 (1990). 

[Showing characters 0 to 39633. Call web_fetch_exa with this URL and offset=39633 to read more.]
