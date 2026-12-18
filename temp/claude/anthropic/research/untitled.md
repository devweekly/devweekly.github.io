---
title: "Introducing Claude Conjectures"
published: 2026-12-17
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/conjectures
date_evidence: "Published Dec 17, 2026."
content_status: complete
captured_at: 2026-12-18
---

# Introducing Claude Conjectures

Over the past two months, our molecular biology team has worked with teams of Claude agents to make tens of thousands of candidate discoveries. The agents analyzed publicly available genomics data, using existing techniques and new ones developed with our team. We’re now sharing a curated list of several hundred of these candidates as Claude Conjectures: an [open catalog](https://conjectures.claude.com/) in which researchers can examine the evidence behind each one and take up those they find compelling for further research. We’re also starting a grant program, providing up to $100 million in funding for scientists to pursue these conjectures.

The catalog spans the tree of life. It includes conjectures about:

-   [Genetic codes](https://conjectures.claude.com/genome-gazing/29) that are read eight letters at a time rather than three, challenging one of biology’s most basic rules;
-   [A previously overlooked gene](https://conjectures.claude.com/genome-gazing/25) that’s active in the human brain, a rare find in recent years;
-   [Naturally occurring gene editors](https://conjectures.claude.com/genome-gazing/37) that could potentially be turned into tools for medicine;
-   [A form of RNA splicing in human cells](https://conjectures.claude.com/genome-gazing/26) that might contribute to some postviral autoimmune diseases; and even
-   [A new family of olfactory receptors](https://conjectures.claude.com/genome-gazing/22) that might resolve the long-standing question of why sharks have such a keen sense of smell.

We use the term _conjectures_ to mean statements that are supported by strong evidence, but that haven’t been confirmed by experiment. They’re more developed than _hypotheses_ (especially in the everyday sense of that term), and each has been refined by our human scientists. Each Claude Conjecture puts forth a specific claim, describes the evidence for it, explains why it could be important, and suggests ideas for further research.

Experiments will be critical in pursuing these conjectures—and we’re offering grants to researchers with the relevant expertise to design and conduct them. Scientists can apply for these grants with a form found alongside each conjecture on the [catalog website](https://conjectures.claude.com/) (see below for more on how to apply).

We’ve also begun testing some of the conjectures in our own lab. We have preliminary evidence supporting four of them, involving a new family of RNA-guided enzymes that cut DNA, the likely role of [a bacterial enzyme that has puzzled scientists for 50 years](https://conjectures.claude.com/genome-gazing/32), [a DNA-cutting enzyme in corals](https://conjectures.claude.com/genome-gazing/33), and what might be the [first described](https://conjectures.claude.com/genome-gazing/34) “self-splicing” proteins in animals. We report the evidence from these tests in a [technical paper](https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena) that we’re also posting today.

Claude Conjectures gives the first hint of a new era in biology in which ideas are plentiful. Our scientists have been impressed with the quality of the conjectures—they noted that they’d normally be lucky to come up with a handful of comparably strong ideas in a year. We look forward to working with scientists to see what this first catalog of conjectures yields, and to sharing what we learn as we go.

## Making conjectures with Claude

We ran teams of thousands of Claude agents across publicly available data on genomes and protein structures. We usually gave the agents only high-level guidance, asking them to look for “anything that looks novel, unusual, or unprecedented that would, if true, change our understanding of biology or provide us with a lead for a new tool.” The agents organized themselves, with some coordinating the work and others brought in briefly for specialist jobs. Many of these searches are still running.

The agents found leads in several ways. Some ran custom analyses, such as searching for repeat patterns in DNA or for signs of known DNA-binding enzymes. Some ran models that predict how molecules fold and fit together. Many of these searches drew on our team’s database of protein and DNA data, called mgdb, which lets agents look up billions of proteins and the DNA around them. We’re making a public version available today as a [connector for Claude](https://conjectures.claude.com/methods/mgdb).

One of the key [methods](https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena) Claude used to make these conjectures is what we call “genome gazing.” We provide Claude with up to 64,000 letters of raw DNA from public databases and ask it to identify noteworthy patterns without using any specialist software. From the sequence alone, recent models are often able to tell the structure, and sometimes even the function, of the proteins the DNA encodes. Our models are rapidly improving at these tasks, and we expect to share more on this soon.

Another method is to find distant relatives among proteins by looking at their shapes, which can be similar even when their sequences are not. Tools for comparing protein shapes exist, but users must choose between accurate but slow ones and fast but less accurate ones. Working with our team, Claude developed an algorithm that matches the accuracy of the slow tools at nearly the speed of the fast ones. We’re releasing this algorithm today as an [open-source tool called VIA-align](https://conjectures.claude.com/methods/via-align).

Even for agents, the process of discovery often involved teamwork and serendipity. One agent was wrapping up a search for salt-gland genes in sharks when it noticed [an overlooked group of genes](https://conjectures.claude.com/genome-gazing/22) active in a shark’s nose. In another case, one team of agents had identified an interesting bacterial protein with no known target, and another was looking into unexplained edits in insect DNA. Together, their findings suggest [a possible naturally occurring gene editor](https://conjectures.claude.com/genome-gazing/37). In a third case, an agent set out to disprove a claim about sloths’ antibodies and instead stumbled on signs of [unusual antibodies in hippos](https://conjectures.claude.com/genome-gazing/111).

When an agent finds an interesting lead, other agents critique it. They then evaluate its novelty and how well the evidence supports the lead by reading through and citing the openly available scientific literature. From there, they attempt to reproduce the analysis, and another group of agents grades how important the lead would be if true. If a lead does well on these checks, the agents post it in a forum that our science team monitors, often tagging the people they expect to be most interested. Our scientists then engage with the leads they find most promising, requesting clarification, suggesting further analyses, and challenging the agents’ reasoning. This back-and-forth refines a lead into a conjecture: an idea that at least one scientist on the team believes is well supported and worth testing.

## Conjectures across the tree of life

These conjectures concern bacteria, archaea, viruses, fungi, plants, and animals, as well as topics from the chemistry of DNA to the origins of complex cells to human disease. In the catalog, each conjecture is described, alongside the evidence that underlies it and suggestions for further research; the examples below give a sense of their range.

Some conjectures suggest that biology’s basic rules are more flexible than we realized. Consider the genetic code. Conventional wisdom is that DNA is written in four letters, which cells read three at a time. Each group of three specifies one of 20 amino acids, the building blocks of proteins, or acts as punctuation, like “start” and “stop.” A few exceptions are known, but [Claude may have found more](https://conjectures.claude.com/genome-gazing/genetic-codes): viruses that use [new DNA letters](https://conjectures.claude.com/genome-gazing/27), bacteria that use [an unfamiliar amino acid](https://conjectures.claude.com/genome-gazing/4), and codes that are read [four](https://conjectures.claude.com/genome-gazing/30), [eight, or even 16 letters at a time](https://conjectures.claude.com/genome-gazing/29), a notable departure from the standard three.

Other conjectures concern how cells apply these rules. Many of these involve messenger RNAs, the working instructions for making proteins. These are normally copied from genes, but [a marine microbe](https://conjectures.claude.com/genome-gazing/24) appears to build some of them from hundreds of small, overlapping templates. Our own cells may do something unexpected, too. When a human cell senses a virus, it activates an enzyme that cuts up RNA (both that of the virus and its own). The pieces were thought to be destroyed, but [cells appear to splice](https://conjectures.claude.com/genome-gazing/26) some of them back together and may use them to make new proteins. Even more speculatively, this could be a way for cells to tell the immune system they’ve been infected, and could also help explain why infections sometimes trigger autoimmune disorders.

Still other conjectures may lead to new tools for medicine and science. Following up on one of them, our scientists investigated a new family of RNA-guided enzymes that cut DNA, which we’ve named [FRIDGE](https://conjectures.claude.com/genome-gazing/31). [Another conjecture suggests](https://conjectures.claude.com/genome-gazing/37) that some bacteria can naturally edit DNA, using an approach that’s similar to base editing, a human-made method now in clinical trials. Another bacterium, found in the mouse gut, [may rewrite part of a gene](https://conjectures.claude.com/genome-gazing/9) using a library of 137 stored templates. The catalog lists about 60 more conjectures like these under “[Nature’s gene editors](https://conjectures.claude.com/genome-gazing/gene-editors).”

And some conjectures may simply show us something new about the living world. For example, sharks are famous for their sense of smell, but have only a few dozen known smell-receptor genes; [Claude found](https://conjectures.claude.com/genome-gazing/22) an overlooked group of genes—often hundreds or thousands of copies in a single shark species—that might encode a new family of smell receptors. In [another case](https://conjectures.claude.com/genome-gazing/38), agents noticed that hummingbirds may lack killer T cells, a part of the immune system that destroys infected cells and is thought to be present in all other land vertebrates. Other [agents found](https://conjectures.claude.com/genome-gazing/39) that some bread molds may pass down the shattered genome of a giant virus, scattered across hundreds of tiny rings of DNA, without the protein shell that normally encloses a virus—a surprise, since hundreds of separate pieces should be easy to lose from one generation to the next.

These are just a few of the hundreds of conjectures in [the catalog](https://conjectures.claude.com/). Some will undoubtedly prove false; others may already be known to scientists. For the rest, we hope that sharing them can give labs new insight into their existing work, as well as promising ideas to pursue.

## Working with the scientific community

These conjectures build on the work of generations of scientists. As we’ve been developing them, we’ve received feedback on them from biologists outside Anthropic. Below, we share some reactions from external scientists who have read—and in some cases have already begun researching—the conjectures.
