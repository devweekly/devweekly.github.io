---
title: "FlashProve: an open-source library for provable inference"
published: 2026-11-02
source: anthropic.com
content_type: research
source_url: https://www.anthropic.com/document/flashprove-technical-report
date_evidence: "Report title page: “November 2026”. Its linked research release is marked “Published Nov 2, 2026”."
content_status: partial
captured_at: 2026-12-18
---

# FlashProve: an open-source library for provable inference
URL: https://www.anthropic.com/document/flashprove-technical-report

## FlashProve: an open-source library for

## provable inference

Roy Rinberg (Anthropic), Alex Allain (Anthropic), Alessandro Chiesa (EPFL, StarkWare), Miranda Christ (MIT, RESI), Rahul Dalal (Anthropic STEM Fellows Program, Succinct), Giacomo Fenzi (EPFL), Ben Mayer (Anthropic Fellows Program, MIT), Guy Weissenberg (EPFL) *

November 2026

#### Contents

1. Zero knowledge and succinctness . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 2  
2. The power of cryptographic hash functions . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 4  
3. Anatomy of a zero-knowledge succinct argument . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 4  
4. Formalization in Lean . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 6  
5. Technical overview: a look at the protocol . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 8  
5.1 Toolkit for IOPs . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 8  
5.2 Toolkit for zkML . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 10  
5.3 A simplified IOP for inference . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 12  
5.4 From IOP to FlashProve . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 15  
6. Implementation: running a 400B model on one GPU . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 16  
7. Limitations . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 17  
Appendix: post-hoc verification & non-determinism . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 18  
Bibliography . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 20  

This report provides a technical description of FlashProve, a system for provable inference of large  
Mixture-of-Experts (MoE) language models. For discussion of the context and motivations for the  
development of the system, please see our companion blog post.  
When a client sends a prompt to a model provider, the client sees only the generated tokens and has  
no guarantee that the provider uses the claimed model. The provider could instead use a smaller/  
weaker model, or even switch models between requests. Publishing the model architecture and  
weights would, in principle, enable verification. However, most providers keep this information  
secret, and even with access to it, most clients would lack the resources to run the model themselves  
and verify its output.  
FlashProve addresses this problem by enabling provable inference for a Mixture-of-Experts model  
(specifically, Llama 4 Maverick). In an offline phase, the provider commits to the model's weights  
using a short hiding commitment that even “weak” clients can store. For each client request, the  
provider proves that it correctly evaluated the committed model on the client's input. The core  
of FlashProve is a cryptographic proof that is zero-knowledge (revealing no information about  
the model's weights) and succinct (allowing clients to verify the result much faster than running  
inference themselves).  

*Author order: Anthropic authors first, then alphabetical order.

In a companion blog post, we discuss the broader motivation for this system. Here, we focus on  
the technical foundations of FlashProve. The system realizes a cryptographic protocol known as a  
zero-knowledge succinct argument, which builds on two active research areas lying at the inter  
section of coding theory, computational complexity, and cryptography: "zkSNARKs" and "zkML".  
Our protocol employs battle-tested cryptography that is widely deployed in peer-to-peer systems  
(e.g., L2 networks such as Starknet or Mantle for blockchains like Ethereum) and authentication  
systems (e.g., anonymous credentials in Google Wallet). In particular, the protocol relies on the  
security of hash functions and offers post-quantum security (plausible security even against future  
quantum attackers). Our protocol, its security properties, and corresponding security analyses are  
specified in Lean, a proof assistant that enables formal mathematical verification.  
FlashProve is intended as a demonstration of what can be achieved today in provable inference;  
we chose not to incorporate in this demonstration all optimizations that are possible with current  
techniques, prioritizing an early release. We believe that there is compelling work to be done in this  
direction, and we encourage the community to pay (even more!) attention to this exciting crossover  
between cryptographic proofs and AI safety.  
We describe FlashProve and its security guarantees by answering the following questions.  
1. Which security properties does the protocol provide?  
2. Which cryptographic assumptions underlie these properties?  
3. What does the protocol look like?  
4. What formal coverage do we provide in Lean?  
After that we give:  
5. a technical overview of the main ideas underlying the protocol,  
6. a taste of the engineering work that enables the reported efficiency, and  
7. the main limitations of our system.  

### 1. Zero knowledge and succinctness

A cryptographic proof system consists of two algorithms: a prover and a verifier. The prover seeks to convince the verifier that a statement is true. In our setting, the statement takes the form: “The (committed) model, given the user's input token(s), produces the claimed output tokens.” The proof system must satisfy two fundamental properties:

• Completeness. If the prover follows the protocol and the statement is true, the verifier accepts. In our setting, the verifier accepts a proof of correct inference using the prescribed model weights.  
• Soundness. Any malicious prover can convince the verifier of a false statement only with negligible probability. In our setting, the verifier rejects attempts to claim an incorrect output token at any checked position or use weights that differ from the prescribed ones. Our proof system provides computational soundness: false statements may admit convincing proofs, but finding them is computationally infeasible (it would require "breaking" the underlying  

cryptography). This relaxation is necessary to achieve succinctness.1 Cryptographers refer to proof systems with such computational security guarantees as argument systems. FlashProve must account for committed model weights, which determine the computation being verified. Hence we use a commit-and-prove proof system that separates the prover's work into two phases. In the offline phase, the prover commits to the model weights and publishes a short digest. In the online phase, the prover proves the correctness of each inference relative to those committed weights. The proof system must additionally satisfy the key properties we highlighted above.

• Succinctness. Proofs are much shorter than the computations they certify, and verification is much cheaper than executing those computations. This is crucial in our setting. Model weights occupy terabytes of storage, and inference requires powerful hardware such as an H100 GPU. Yet the verifier must run on consumer hardware without storing model weights or rerunning inference.  
• Zero knowledge. The proof reveals nothing beyond the validity of the claimed inference. In particular, it hides both the model weights and the intermediate steps of the inference compu tation, even across repeated requests using the same committed weights.  

1The proof system provides an even stronger property: computational knowledge soundness. (This is common for proof systems of this type.) Informally, this means that any malicious prover that convinces the verifier with more than negligible probability must “know” the weights and a correct trace of computation that explain the claimed output token (given the user’s input tokens).

### 2. The power of cryptographic hash functions

Much of cryptography relies on structured hardness assumptions involving algebraic objects such as elliptic curves and lattices. While these structures enable rich functionality (e.g., key agreement and encryption), future attackers might exploit such structures to solve the underlying problems more efficiently. In contrast, some cryptography can be based exclusively on unstruc tured assumptions, such as hash functions. Amazingly, this includes zero-knowledge succinct arguments! In particular, FlashProve relies on the assumption that the cryptographic hash function BLAKE2 (more precisely, the compression function inside BLAKE2) behaves like a random function. More formally, we prove soundness and zero-knowledge in the random oracle model (ROM) [BR93], where the prover and verifier share access to a uniformly random function (modeling BLAKE2). Although the ROM is an idealized model, it provides a compelling basis for long-term security and precise quantitative security guarantees.2 Our protocol can be instantiated with any hash function that is believed to behave like a random oracle, allowing us to replace BLAKE2 if it is weakened or a more efficient alternative arises.

### 3. Anatomy of a zero-knowledge succinct argument

Hash functions can be used to construct succinct arguments via an elegant recipe [Kil92, Mic00, BCS16]; these are known as hash-based succinct arguments (sometimes also as STARKs [BBHR19]).

2The random oracle is an idealized model: its security proofs do not give formal guarantees of security of the protocol when the random function is replaced with a concrete hash function (such as BLAKE2). The assumption that a concrete cryptographic hash function behaves “sufficiently like a random function” is called the random oracle heuristic. The random oracle heuristic underlies almost all modern applied cryptography protocols. This heuristic has counterexamples: protocols that can be proven secure in the ROM but are insecure for any concrete hash function. These rely on diagonal ization arguments that do not seem to apply in our setting [CGH04, GK03, BBHMR19, KRS25, Fen26].

• Step 1: Construct a probabilistic proof for the desired statement.  
• Step 2: Use Merkle commitments to compress the probabilistic proof into an interactive protocol.3  
• Step 3: Use the Fiat–Shamir transformation to collapse the interaction into a single message. We elaborate on each step. The discussion below focuses on succinctness; additionally achieving zero-knowledge requires adaptations in each step, and is comparatively less hard. Interested readers can learn more about this recipe in this video by PurpleMind, and in the [CY24] textbook. Step 1: The starting point is an information-theoretic notion known as an Interactive Oracle Proof (IOP) [BCS16, RRR16]. This is an interactive protocol between a prover and a verifier in which the prover sends long message strings and the verifier accesses these long messages via so-called point queries (a query ( , ) retrieves the -th symbol of the -th prover message). A beautiful line of work starting in the 1990s, with notions such as Interactive Proofs [BM88, GMR89] and Proba bilistically Checkable Proofs [BFLS91, FGLSS96, AS98, ALMSS98], tells us that every computation admits an IOP in which the prover is relatively efficient (compared to the proved computation) and the verifier is super fast (it makes very few queries and performs only cheap computations). Informally, the prover encodes the proved computation in a redundant way, and the verifier asks random questions that involve few queries to the prover’s long messages; amazingly, even if the prover lies about the computation’s result, the verifier will catch the lie with high probability with few queries! In a way, IOPs are to computation what error-correcting codes are to information. Step 2: Using an IOP in practice requires somehow “implementing” the query interface for the verifier. Simply sending the long prover messages to the verifier eliminates any succinctness gained by querying them; on the other hand, the verifier cannot trust the prover to truthfully answer queries. This tension can be resolved via a commit-then-open construction that relies on cryptog raphy. Specifically, the IOP is compiled into an interactive protocol where the prover sends only short messages. This relies on hash trees, also known as Merkle commitment schemes. Informally, a hash tree enables anyone to compute a short commitment to a long vector, and subsequently reveal the values of any desired vector entries by supplying a corresponding authentication path to check against the prior commitment. Hash trees directly lead to a simple idea: the prover sends short commitments to oracles instead of the oracles themselves; later on, when the verifier wishes to query an oracle, the prover can reveal the queried locations along with opening proofs certifying the claimed values. Step 3: The interactive protocol is compiled into a non-interactive protocol (i.e., a single prover to-verifier message) by applying the Fiat–Shamir transformation [FS86, BCS16]. The starting point is that in the IOP from Step 1, and therefore also in the corresponding “compressed” inter active protocol from Step 2, the verifier’s messages to the prover are all simple: uniform random challenges. We saw before that a (deterministic) hash function like BLAKE2 can be idealized as a truly random function, and we can use this intuition to have the prover emulate the interaction with the verifier on its own. Informally, the prover derives each verifier challenge by applying the hash function to the transcript of interaction so far. The prover can then send its (compressed)  

3Specifically, an interactive argument, that is, an interactive proof system in which the soundness property is compu tational (holds against all efficient provers, in this setting assuming the hash function used to construct the hash tree is secure).

messages as a single message to the verifier. The verifier can rederive the challenges and check that  
the resulting transcript of interaction is an accepting one.  
The step that requires careful adaptation to our setting (provable inference) is designing a suitable  
IOP (Step 1). The other two steps (Step 2 and Step 3, known as the BCS transformation [BCS16,  
CY24]), while deserving careful optimization and engineering, are "orthogonal" to the specific  
choice of statement proved/verified. We discuss the IOP and other ideas in the technical overview  
further below.  

### 4. Formalization in Lean

All mathematical analyses of our protocol are formalized in Lean, a “proof-assistant” programming language used to express formal statements of theorems and their demonstrations. This signifi cantly increases the trust one can place in the protocol: one must only ensure that the statement of the main theorem about the protocol is correct, without any need to inspect the mathematical derivations that establish the theorem. (This is provided the Lean checker is correct, of course.) We specify several items in Lean.

• A formal relation ℛ︀ that captures all correct inference computations according to the given model.  
• The abstract properties of the cryptographic proof system that we construct: the completeness property; the soundness property; and the zero-knowledge property.4 These properties, as explained in Section 2 above, are in an "idealized" world where the hash function is modeled as a truly random function, i.e., the random oracle model (ROM).  
• The protocol, i.e., the prover and verifier functions. The main theorem informally states "The protocol is an argument system in the ROM for the relation ℛ︀ that satisfies the following error bounds: (i) the completeness error is at most 1; (ii) the soundness 4The succinctness property can just be measured. There is no need to formalize it in Lean.  

error is at most 2; and (iii) the zero-knowledge error is at most 3." Here 1, 2, 3 are concrete (small)  
numbers in [0, 1] that quantify the security properties of the protocol implemented in FlashProve.  
The executable code of the C++ prover and verifier are obtained by AI agents from their Lean  
representations. In addition, we provide a verifier that is purely written in Lean compiled from the  
description of the protocol; while it is slower than the C++ verifier, the executable Lean verifier  
is formally guaranteed to be sound up to additionally trusting the Lean compiler (used to execute  
Lean code). At this time, formal equivalence of the C++ code to the Lean specification is not proved.  
The full formal security statements and protocol compiler are presented in an interactive viewer  
(download lean/STATEMENTS.html from the repository and open it in a browser). They have been  
checked for correctness both by hand and by an AI agent. We expect that it should not take an  
expert more than a few hours to independently audit them. Finally, for full trust, we point out the  
following standard guidelines for properly validating lean proofs.  
There are broad efforts in the succinct-argument community to specify in Lean the entire “stack” of  
techniques in modern zkSNARKs. These include ArkLib (formally verified IOP-based zkSNARKs),  
VCVio [TH24, TDWHH26], CompPoly (computable polynomials and finite fields), part of the  
Ethereum Foundation’s Verified zkEVM initiative and its Rust-to-Lean pipeline [KCT26]. The  
Proximity Prize [ABF26] motivated the autoresearch challenge better.codes (for a Reed–Solomon  
proximity problem), which spurred others such as zk.golf (for verified circuits) and snark.fast  
(for post-quantum proving speed). Earlier and parallel mechanizations include [BM24] (pairing  
based SNARKs in Lean 3), [AGLST22, AGGLNST26] (Cairo and the S-two AIR) and Isabelle/  
STARK [Mar26]. These efforts aim to ultimately also include executable code, to enable end-to-end  
high-assurance realizations of these systems. Our Lean work builds on these previous ideas and  
infrastructure.  

### 5. Technical overview: a look at the protocol

FlashProve does not claim to be a paradigm shift compared to prior art, nor does it claim to introduce  
completely new methods. In contrast, FlashProve can be viewed as a bespoke composition of state  
of-the-art building blocks developed in the "zkSNARK" and "zkML" research areas. The composition  
is intricate (and the executable code highly optimized), but its salient feature is that FlashProve fits  
well-established paradigms. In particular, the majority of the system is stated and proved at the level  
of an IOP over a given linear code, while hash functions enter only through Merkle commitments  
and the Fiat–Shamir transformation (with some optimizations). Hence big parts of the system  
concern only information-theoretic constructs that are well-suited for automated formalization and  
optimization.  
In the following technical overview we highlight some of the ideas borrowed from the IOP/  
zkSNARK literature as well as from the zkML literature, then explain how these are combined in  
FlashProve.  

#### 5.1 Toolkit for IOPs

IOP constructions crucially rely on error-correcting codes, the same concept underlying modern telecommunications. A code is a map that expands an input message to a longer output codeword. The added length creates redundancy so that, e.g., one can recover the original message even if a few entries of the codeword are corrupted.

Similarly, instead of adding redundancy to a message, an IOP adds redundancy to a computation; the verifier of an IOP is then able to check the correctness of a large computation while making only a few queries to the prover messages and performing cheap tests. Codes play a prominent role in enabling such capabilities. Below we highlight some of the ideas from the IOP literature that we use in FlashProve.

• Zero-knowledge encoding. The prover in an IOP typically starts by sending an oracle that encodes the (private) witness of the computation. Yet the answers to queries may leak  

FlashProve: an open-source library for provable inference information about the private witness. To prevent this leakage, one uses a zero-knowledge code [ISVW13, BCL22, CFW26]: a code that encodes a message using randomness to ensure that a bounded number of locations of the codeword do not reveal information about the encoded message.

• Sumcheck. The sumcheck protocol [LFKN92] is the workhorse of probabilistic proofs. It is an elegant interactive protocol that reduces checking the sum of a multivariate polynomial over many points to the value of the polynomial at one random point. This simple primitive is used throughout FlashProve: in folding (next), lookup subroutines, and to reduce computation to claims on the message encoded by sent oracles. This results in two thousand sumchecks per inference request, accounting for 90-95% of all the interaction rounds of the IOP used in FlashProve. For privacy at a small overhead, we use a zero-knowledge variant with small masks [XZZPS19, CFW26].  
• Fold and hop. Inference claims are reduced to linear claims on the oracles sent by the prover. These linear claims are as large as the computation itself, and to achieve succinctness we pro gressively reduce problem size. In line with state-of-the-art IOPs [ACFY25, NA25, CFW26], we combine three ingredients: sumcheck, interleaved codes, and code-switching. Code interleaving is a method to endow linear error-correcting codes with structure that allows shrinking the problem size [AHIV17, BCG20, GLSTW23, ACFY25, NA25, CFW26] by encoding a message by “stacking” multiple encodings of different message chunks via a small code. The codes we consider are linear, and the sumcheck protocol can be used to “squish” the stacked words together, reducing the size and creating a new claim on a single small encoding. This technique is followed by code-switching [RR20] to hop from one code to another: we transfer claims relative to a code to claims relative to another code of the same size. We use this to switch to another interleaved code, allowing us to reduce problem size further (and use codes better suited for small problem sizes via “code rate improvement” [ACFY24, ACFY25]). While the strategy is code-agnostic, we choose to use Reed–Solomon codes for their efficient encoding and zero knowledge properties [AHIV17].  
• List-decoding and out-of-domain samples. Succinctness depends on the analysis of the protocol, in particular on the proximity parameter that it allows: the (Hamming) distance that oracles can be from an honest codeword. The larger this parameter, the more efficient the protocol, but the harder its analysis. State-of-the-art IOPs operate in the list-decoding regime:  

FlashProve: an open-source library for provable inference the proximity parameter is large enough that there might be many codewords close to an oracle. We are no exception, and achieving this efficiency requires using out-of-domain samples to uniquely identify a codeword within the list [BGKS20, ACFY24, ACFY25, BCFW25] and using state-of-the-art mutual correlated agreement theorems for Reed–Solomon codes [BCIKS20, BCHKS25, ABF26, ProxPrize].

#### 5.2 Toolkit for zkML

FlashProve relies on many ideas developed in the zkML literature. We highlight some of these ideas below in order to give a taste of how the specific structure of inference computations affects the design of a zero-knowledge succinct argument.

• MoE benefits the prover. Mixture-of-Experts (MoE) [JJNH91, SMMDLHD17] is a widely used architecture for large language models; such models include Mixtral [Jia24], DeepSeek-V3 [Dee24], Llama 4 [Met25], and gpt-oss [Ope25]. A model processes a token through a sequence of layers, each consisting of a few matrix products with weight matrices. In an MoE model, a  

FlashProve: an open-source library for provable inference layer may hold many experts (groups of matrix products of the same shape) and a router (one small matrix product that scores the experts from the token’s vector); only the highest-scoring experts run. In Llama 4 Maverick, one of 128 experts runs in each MoE layer, plus a shared expert, so a token uses 17 billion of the model’s 400 billion weights. MoE is particularly suitable for IOPs, because the prover’s work per token can match the model’s: the trace (the values that the prover encodes as oracles) holds for each token only the values of the experts that ran and the choice itself. Checking the choice requires only the router’s product and a comparison of scores, which is small compared with the products of a single expert. The choices, which depend on the weights, are hidden from the verifier by the zero-knowledge encoding of the trace. The trace holds each choice as an indicator vector over the experts, and the verifier checks the products of the expert that ran as a sum over all experts weighted by the vector's entries, so its queries to the weights do not depend on which expert ran.

• Quantization via integer arithmetic. Language models are commonly quantized: their weights and activations are scaled and rounded to small integers, which cuts memory and inference time with a small loss in accuracy [JKC18, XLS23]. Quantization also suits proof systems. Most IOPs work over a finite field , and integer arithmetic coincides with arithmetic in as long as all input/output values stay in the interval (− /2, /2). Many zkML systems prove such integer-quantized models [GGG17, FQZDC21, LXZ21, KHSS22, CWS24, SLZ24, QSL25], since their outputs are considered to be close enough to the true models being served. The additional complication this adds is that values must be kept in this range throughout the computation, and the verifier needs to be convinced of that fact.5  

5The quantized model proved here was chosen to make zkML work. It says nothing about how inference is implemented in production at Anthropic or elsewhere.

• Lookups. Native ML computations, even quantized ones, require operations such as nonlinear ities and comparisons (e.g. softmax, SiLU, ReLU), which are expensive to express as arithmetic over finite fields. Lookup protocols [BCGJM18, GW20, Hab22, STW24] can be used to address this: the nonlinear operations are known in advance and can be written down publicly, much like trigonometric tables. Given a table computing the function , the prover claims that each pair ( , ) is a row of a public table of all pairs ( , ( )). The verifier can check such a claim via a grand product argument [GWC19] or the sumcheck-based LogUpGKR protocol [GKR08, Tha13, Hab22, PH23]. The lookup method works for any , regardless of its complexity, but one has to cleverly keep the table size under control, as it affects the complexity of the resulting proof system. In our setting the tables stay small because the model needs each function on only 2 16 inputs; beyond that, for example, the sigmoid linear unit (SiLU) is cut off and the softmax exponential is rounded to zero.  

#### 5.3 A simplified IOP for inference

We explain how to combine the above ideas: we describe the flow of a simplified IOP for  
inference; after that we outline the main differences from the actual implementation.  
A modular blueprint. The organizing idea of our IOP for inference is modularity. Each piece of  
the IOP is an interactive oracle reduction (IOR) [BCGGRS19, BMNW25, BCFW25, CFW26]: an  
interactive protocol that reduces a "difficult" claim about an oracle to a "simpler" claim. The sum  
check protocol [LFKN92] is the prototypical example: it reduces checking the sum of a polynomial’s  
evaluations at many points to checking the value of the polynomial evaluated at a single point  
(chosen at random during the protocol).  
Linear claims. All reductions in the IOP start from high-level objectives of the verifier (e.g.,  
checking that an expert’s computation is correct relative to the given model, or checking that values  
lie in a range) and end in linear claims on the encoded messages. A linear claim for an oracle asserts  
that the inner product of a vector (known to the verifier and the prover) and the alleged underlying  
message equals a given target value. Linear claims are convenient because one can batch them  
via random linear combinations. This final claim includes a proximity claim for the oracle and a  
linear claim on the message (allegedly) encoded in the oracle; this fits known techniques in the IOP  
literature [ACFY25, CFW26].  
The simplified IOP. To give an idea of how the above components combine, we describe an IOP  
for proving the inference of a Mixture-of-Experts model given:  
• , a matrix of weights (a matrix of small integers in a fixed public layout); and  
• Enc, a zero-knowledge encoding. The model's architecture is a fixed sequence of steps, known to both parties, each consisting of either a matrix product with a slice of whose result is requantized (a certain rounding right shift [JKC18]) back to small integers, or an elementwise nonlinearity, whose small-integer output is read from a public table.  
• Offline phase. The one-time offline phase is to convince the verifier about properties of the committed weights, which are going to be assumed in subsequent online phases. 1. The prover holds the weights and sends Enc( ), the zero-knowledge encoding of .  

2. The prover and the verifier run an IOP to check that Enc( ) is "well-formed": (a) Enc( )  
is close to a codeword; (b) that codeword encodes a matrix (of the prescribed shape) whose  
entries are small integers in a certain range.  
3. The prover and the verifier interactively reduce these claims to multiple linear claims on  
the message underlying the encoding, and engage in proximity tests (with respect to the  
oracle Enc( )) with these linear constraints.  
• Online phase. The online phase can be run multiple times, for each inference request from the verifier on the model whose encoding was sent (as an oracle) in the offline phase. 1. A request is a sequence of tokens (the prompt followed by the reply) and a range of positions in it. The claim to verify is that, for every position in the range, the next token is the committed model's greedy choice (the token with the largest score among all tokens of the vocabulary). 2. The verifier sends the request to the prover, who responds with a zero-knowledge encoding of an inference evaluation trace (detailing the computation’s value after each multiplication, rounding, or nonlinearity step in the architecture) such that: (a) each step's output is the relevant function of its inputs and of ; (b) in each expert layer, the expert that ran is the one with the largest router score; (c) all values of the trace lie in their ranges, so that arithmetic in the field coincides with arithmetic over the integers; and (d) at every position in the range, the token there has the largest score. 3. The prover and the verifier again reduce the above assertions to linear claims. Each condition that the verifier would like to check can be formulated as a polynomial constraint between values of the trace and of , or a lookup of such a polynomial into a public table. 4. All linear claims of the request, on the trace oracles and on Enc( ), are checked by the same generic proximity tests with linear constraints as in the offline phase. During the execution of these protocols, the verifier queries Enc( ) and the encoding of the trace. Security guarantees.  
• Soundness. The soundness properties of the reductions of each of the verifier’s claims guar antee that the probability, over the randomness sent by the verifier to the prover during the  

FlashProve: an open-source library for provable inference protocol, that the verifier approves an incorrect request (some token in the checked range is not the greedy choice of the weights pinned down in the offline phase) is small.

• Zero knowledge. As long as the number of queries made by the verifier to the sent oracles is small, the encoded messages (i.e., the model’s weights and the evaluation trace) remain hidden. In particular, the specific choice of expert at any step remains hidden (as this may reveal some information about the weights). One may wonder why we can assume that the verifier makes only a small number of queries to the oracles, while in reality the verifier may want to extract information on the weights. This is because the compilation to a non-interactive protocol “enforces” an honest behavior on the verifier’s side [BCS16]. (A separate point altogether is how to ensure that the zero-knowledge encoding of the weights sent in the offline phase does not “wear out”; this is handled via link proofs, discussed further below.) The implemented IOP vs. the above description. The above is a simplified version of the IOP in FlashProve, which differs somewhat for the sake of efficiency.  
• Batching. The simplified IOP proves one request and checks its linear claims on Enc( ) by a proximity test on Enc( ). FlashProve proves a batch of requests together. Each request keeps its own trace oracles and its own reductions, but their claims on Enc( ) are combined, so Enc( ) is queried once per batch rather than once per request. This reduces the number of queries to the encoding, which also matters for the query budget of the zero-knowledge encoding. While a batch mixes requests of different clients, each client receives only its own part of the proof plus the shared part, revealing nothing about the other requests (not even how many there were).  
• Segments. The simplified IOP sends the whole trace as one oracle, so the prover would hold the trace and its encoding until the proximity test at the end. That is far more than one GPU holds, and FlashProve is designed to run on one GPU. So it splits the model’s layers into segments: the prover sends the trace of one segment, reduces its claims, and carries forward only the few values that the next segment reads, so GPU memory holds one segment at a time. The cost is more rounds, since the segments are proved one after the other.  

• Approximate range checks. The simplified IOP checks that every value of the trace lies in its range, one lookup per value. This is expensive, and FlashProve instead checks random sums of the entries of a whole matrix at once. The cost is imperfect completeness: a sum of honest values can be large by chance, so an honest prover is sometimes rejected (with tiny probability). Imperfect completeness has implications for zero-knowledge as well: a rejected request might leak information about the weights. This can be fixed via retrying via a different source of randomness; we plan to address this in a future release.  

#### 5.4 From IOP to FlashProve

We use BLAKE2 to compile the IOP for inference outlined above into the non-interactive protocol  
used in FlashProve. This mostly follows the standard recipe outlined in Section 3, but we make  
some adjustments motivated by our setting. We highlight two: one motivated by hiding weights  
across many requests; and the other motivated by concurrent executions on a GPU.  
Commit-and-prove hash-based arguments. Our setting differs from the usual one in the  
IOP literature: the weights are committed once and many requests are proved against the same  
commitment.6 For security we need:  
1. Binding: no prover can produce accepting proofs for weights other than the committed  
ones.  
2. Privacy: the commitment can be reused for many proofs without revealing anything about  
the weights beyond the requests and their replies.  
Using the tools discussed above, one natural approach would be to use a zero-knowledge encoding  
for the weights. The obstacle is the query bound: an encoding hides the weights only while a  
bounded number of its entries are queried, and every proof reads a few. Our solution to this is link  
proofs: The prover proves once that its first encoding is well-formed, then sends further encodings  
of the same weights with fresh randomness, each with a link proof that it holds the same weights  
as the first; proofs of requests use the further encodings, so no encoding is read beyond its bound,  
and one commitment supports as many proofs as there are linked encodings. This idea is inspired  
by similar solutions used in hash-based signatures (see [BHHLNPSSW15] and references therein),  
where a one-time (or few-time) signature scheme is “lifted” to a many-time signature scheme via a  
tree-like structure.  
Fiat–Shamir on a directed acyclic graph. The Fiat–Shamir transformation (Step 3) derives each  
verifier challenge by hashing the previous challenge together with the prover’s new message. This  
hash chain prevents a prover from choosing a message after seeing its challenge. But it is a strict  
serialization: round + 1 cannot start until round is hashed.  
FlashProve derives challenges for the underlying IOP in a more general and flexible way. A session  
proves multiple requests at once. Each request runs its own preamble (its segments, lookups, and  
∼2000 sumchecks), independently of the others; at the end their claims on Enc( ) meet in one  
shared proximity test, after which each request has a few final rounds of its own. The prover runs  
these preambles concurrently on one GPU, overlapping the serial hashing of one request with the  

6The same setting, with pairing-based commitments, is studied for zkML in [LVAKH24]. Different techniques are needed for commit-and-prove hash-based SNARKs.

heavy commitment work of another. Each client must receive its own proof, learning nothing about the rest of the batch. So the chain is forked and joined: one chain per request, a join into a shared chain for the shared rounds, and a fork back into per-request chains. The join is a small Merkle tree over the end values of the request chains; the shared chain starts from its root. A client’s proof contains its own chain, the shared chain, and the opening of its own leaf. These dependencies form a directed acyclic graph. Why is this secure? In a chain, a challenge binds the whole transcript before it. In a DAG, a challenge binds only the branches it depends on. A cheating prover can finish one request’s chain, then choose another request’s messages with that knowledge, or rederive one branch repeatedly while holding the others fixed. An IOP property that suffices to absorb this freedom is (a suitable extension of) round-by-round soundness [CCHLRR18, CMS19]. Hence we establish this property (with explicit error bounds) for all relevant IOR subprotocols, which is inherited by the final IOP.

### 6. Implementation: running a 400B model on one GPU

We measured an implementation of the protocol on Llama 4 Maverick, which has 400B parameters and 128 experts, using the 

[Showing characters 0 to 39585. Call web_fetch_exa with this URL and offset=39585 to read more.]
