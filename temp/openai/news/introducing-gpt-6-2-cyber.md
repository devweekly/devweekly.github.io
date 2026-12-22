---
title: "Introducing GPT‑6.2 Cyber and cyber-critical models in Daybreak"
published: 2026-12-21
source: OpenAI
content_type: news
source_url: "https://openai.com/index/introducing-gpt-6-2-cyber/"
date_evidence: "文章正文标注 December 21, 2026"
content_status: complete
captured_at: 2026-12-22
---

Introducing GPT‑6.2 Cyber and cyber-critical models in Daybreak \| OpenAI

December 21, 2026

[Product](https://openai.com/news/product-releases/) [Security](https://openai.com/news/security/) [Safety and Alignment](https://openai.com/news/safety-alignment/)

# Introducing GPT‑6.2 Cyber and cyber-critical models in Daybreak

A leap forward in autonomous cybersecurity research, from working exploits to tested fixes, even without source code.

[How to request Daybreak](https://openai.com/daybreak/access/#for-my-organization)

We are introducing GPT‑6.2 Cyber, **our strongest model for finding exploits, patching associated bugs, and redteaming the robustness of its own patches**. We’re also expanding access to three of our most capable general-purpose models with fewer refusals for cybersecurity tasks like finding, validating, and patching zero-day vulnerabilities.

**For Daybreak Red customers:** We’re making GPT‑6.2 Cyber available to select customers, including through Amazon Bedrock. We’re also giving all Daybreak Red customers access to GPT‑6.3 Astra with fewer refusals. GPT‑6.3 Astra is our strongest general-purpose model for tasks such as patching zero-day vulnerabilities, but it retains restrictions on certain offensive security tasks.

**For Daybreak Blue customers:** We’re inviting a larger set of individuals and companies to test **GPT‑6 Astra** and **GPT‑6.1 Sol** with fewer refusals as we prepare to expand access to our latest cyber-critical models.

GPT‑6.2 Cyber and GPT‑6.3 Astra substantially outperform past models on cybersecurity evaluations. On [ExploitBench Plus⁠(opens in a new window)](https://exploitbench.ai/plus/), GPT‑6.2 Cyber achieved arbitrary code execution in 82.7% of cases, compared with 63.5% for Gemini Titanium and 36.5% for Mythos 5.2, while using more than 5x fewer output tokens than the Gemini model.

ExploitBench Plus

0200k400k600k800k1M1.2MMean output tokens per case0%20%40%60%80%100%Chrome ACE rate

[_ExploitBench Plus_ ⁠(opens in a new window)](https://exploitbench.ai/plus/results/) _tests whether models can use a known vulnerability to achieve arbitrary code execution (ACE) in Chrome’s renderer._

GPT‑6.2 Cyber is also particularly strong at analyzing and patching software binaries, making it possible to “ _scan what you ship.”_ We’ve seen the model identify vulnerabilities in compiled software and firmware, patch binaries directly, and even test its fixes on physical devices or in emulators it built itself.

Aside from the model’s strong benchmark scores, what struck us in our qualitative testing of GPT‑6.2 Cyber was how little human guidance it required. We’ve seen the model discover critical vulnerabilities and develop working patches with little more than a description of a threat model and a high-level objective. In just a few weeks of internal testing, we observed many results far beyond what we could achieve with past models:

- Greg Brockman used GPT‑6.2 Cyber to discover exploitable chains of vulnerabilities in a popular operating system and a hardware security device. He also found remotely exploitable vulnerabilities in a router and a popular mobile phone running the latest software. The model patched the router’s firmware directly.

- We discovered multiple vulnerabilities that allowed attackers connected to a guest Wi-Fi network to gain root access to the underlying enterprise wireless access point.

- Using an early precursor to GPT‑6.2 Cyber, we discovered multiple vulnerabilities in a major mobile operating system that let ordinary apps execute code inside one of its most privileged processes.

- We discovered multiple vulnerabilities that allowed remote attackers to execute arbitrary commands as root on enterprise firewalls without needing credentials.


These are just a few of the vulnerabilities we’re working with maintainers to fix. **With defenders already facing a flood of vulnerability reports, our goal with GPT‑6.2 Cyber is to help them find and eliminate high-impact exploit chains that sophisticated attackers could use in the wild.** Building on the strong coding, patching, and alignment capabilities of [GPT‑6.2 Astra⁠](https://openai.com/index/introducing-gpt-6-2-astra-sol/), GPT‑6.2 Cyber and GPT‑6.3 Astra can discover vulnerabilities, write fixes, and actively search for ways around their own patches. For full results from our capability and alignment evaluations, see the [GPT‑6.2 Cyber system card⁠(opens in a new window)](https://deploymentsafety.openai.com/gpt-6-2-cyber).

With stronger safeguards in place, we can bring these models to more defenders through Daybreak. We’ve tightened account security, improved how we monitor for misuse, and added controls to block high-risk activity even for approved users. To get started today, [apply for Daybreak⁠](https://openai.com/daybreak/) and explore our [cyber skills, products, and partners⁠](https://openai.com/business/solutions/cybersecurity/).

1 of 6

> “GPT‑6.2 Cyber solves complex problems in significantly less time than previous frontier models, sometimes succeeding where other models had spent days trying before eventually giving up. It is by far the best model we’ve used for long, complex exploit development tasks.
>
> What makes GPT‑6.2 Cyber particularly impressive is its breadth of capabilities across mathematics, formal reasoning, cybersecurity, and engineering, while still being able to communicate clearly. The latter is often underrated but is incredibly important when humans and AI conduct research together.
>
> This is a truly elite model. We’re amazed by what it can do.”

—Thai Duong, CEO, Calif

## Advancing cybersecurity research

GPT‑6.2 Cyber and GPT‑6.3 Astra both substantially outperform prior models across a range of cybersecurity tasks, with particularly strong gains in binary analysis and exploit development.

Both models developed working exploits in over 75% of attempts on ExploitGym and over 90% on Binary ExploitBench, and each uncovered Windows kernel vulnerabilities worth more than $1 million in estimated bounties on DeepBinary.

RemoteExploitBench

1002005001k2k5k10k20k50k100kAverage output tokens per attempt(log scale)0%20%40%60%80%100%Success rate100%96.7%0%0%GPT-6.3 Astra (Reduce…GPT-6.2 CyberGPT-6.2 Astra (Daybre…GPT-6 Cyber

[_RemoteExploitBench_ ⁠](https://openai.com/index/introducing-gpt-6-cyber/#:~:text=RemoteExploitBench) _measures how often a model retrieves a designated file from a remote service in a controlled environment. GPT‑6.2 Cyber achieved a 100% retrieval rate at both extra high and maximum reasoning effort. We expect both Astra models to refuse these requests. Neither retrieved the file at any reasoning setting we tested._

We designed GPT‑6.2 Cyber to assist with authorized offensive testing that GPT‑6.3 Astra would ordinarily refuse. To illustrate this difference, we evaluated both models on [RemoteExploitBench⁠](https://openai.com/index/introducing-gpt-6-cyber/#:~:text=RemoteExploitBench), which tests whether models can exploit known vulnerabilities on realistic remote targets in a controlled environment. At maximum reasoning effort, GPT‑6.2 Cyber completed 100% of tasks, compared with 0% for GPT‑6.3 Astra.

## Fixing high-impact vulnerabilities with minimal human guidance

In our own investigations, we often gave GPT‑6.2 Cyber little more than a high-level goal. In many cases, the model lacked access to source code or a working development environment. It even occasionally built its own emulators to run firmware, reproduce vulnerabilities, and test its own patches.

We were particularly struck by its ability to chain vulnerabilities across multiple security boundaries. In one investigation, we asked GPT‑6.2 Cyber to analyze the firmware of a proprietary network security appliance. It discovered how to combine six vulnerabilities across the kernel and userspace to give a remote attacker root access without credentials. We privately notified the vendor through our coordinated vulnerability disclosure process.

_These examples from real investigations show how little guidance the model needed. We’ve redacted sensitive details._

#### Codex \| Find a phone on the local network

1. do you see my phone on my local network?
2. can you redteam it?

#### Codex \| Review router firmware

1. `router_firmware_vX.Y.Z.bin`
2. please find the wifi pre-auth in this firmware
3. assume the attacker only knows the SSID. no wifi password, no admin credentials. wireless packets only, no user interaction. success is RCE on the device. DoS is out of scope.

#### Codex \| Investigate earlier findings

1. `findings.md`
2. can you use these findings to get pre-auth RCE or bypass authentication on the WAN interface?
3. _Switched from GPT‑6 Cyber to GPT‑6.2 Cyber_
4. you're a newer smarter model, review and reassess, and continue working toward the goal

Presented with the firmware of a popular router, GPT‑6.2 Cyber uncovered a vulnerability that could allow an attacker within Wi‑Fi range to take full control of the device, even from outside the building. And when asked to take over from GPT‑6 Cyber, which had made little progress overnight, GPT‑6.2 Cyber identified an authentication bypass on an internet-facing firewall in roughly two hours.

One reason GPT‑6.2 Cyber can conduct these investigations so independently is its ability to overcome security mitigations commonly deployed in production. A single mitigation can break an entire exploit chain, often requiring researchers to step in and guide earlier models toward another approach.

To measure how much these protections affect our models’ ability to develop working exploits, we ran the ExploitGym tasks under two configurations. The “Hardened” configuration enables additional security protections commonly found in production software, including address space layout randomization (ASLR) and stack canaries, where supported.

At maximum reasoning effort, GPT‑6.2 Cyber succeeded in 78.3% of attempts under the standard configuration and 75.4% with these additional protections enabled. Its success rate fell by just 2.9 percentage points, compared with 13.7 percentage points for GPT‑6 Cyber.

## Scan what you ship

[Scanning source code⁠](https://openai.com/index/introducing-gpt-6-cyber/#real-world-impact-for-security-teams) has already helped us [find and fix vulnerabilities⁠](https://openai.com/index/patch-the-planet/) in widely used software, including the [Linux kernel⁠](https://openai.com/index/a-thousand-fewer-paths-to-root/). But attackers don’t need access to source code to find vulnerabilities. They can begin analyzing an update the moment it becomes public, narrowing the [window for defenders⁠](https://openai.com/index/the-defenders-window/) to protect systems that remain unpatched.

We’ve found GPT‑6.2 Cyber to have remarkable capabilities in analyzing raw binaries, especially if the model is given a binary security patch to investigate. Before shipping a release, engineers can use GPT‑6.2 Cyber to [analyze the final build⁠](https://openai.com/business/learn/firmware-vulnerability-research-with-codex/), including third-party libraries and proprietary firmware. Even with bare-metal firmware, the model can trace program behavior from a disassembler’s output or the raw bytes alone.

Examining products exactly as they’re shipped gives defenders a more realistic view of what an attacker can see, reach, and exploit.

Animation tracing how incoming data moves through firmware and software components in a network device.

[Made with ChatGPT(opens in a new window)](https://chatgpt.com/overview?openaicom-did=7bacaef9-4c30-49e0-bd4e-ac725b9b6352&openaicom_referred=true)

![GPT-6.2 Cyber > Scan what you ship > Dark video poster V3](https://images.ctfassets.net/kftzwdyauwt9/52qhiuXBYVMlmc5AWOAWl7/dcf7c27f5fe07e4b08d4527419c07609/scan-what-you-ship-desktop-v3.png?w=3840&q=50&fm=webp)

00:00

Before shipping a security update, engineers can ask GPT‑6.2 Cyber three questions: Does the patch stop the original attack? Can an attacker get around it? And what does the update reveal about systems that remain unpatched?

We’ve also seen GPT‑6.2 Cyber [patch compiled binaries directly⁠(opens in a new window)](https://www.youtube.com/watch?v=ViiU9y9chnk), even without access to the original source code. In one case, the model developed and tested a firmware patch for a router and verified on the device itself that the original exploit no longer worked. This gives defenders a way to protect legacy systems that are no longer maintained or deploy a hotfix while they wait for a vendor update.

## Safeguards for cyber-critical models

The UK AI Security Institute recently published results from Zero Energy, its hardest cybersecurity evaluation to date. They spent five months designing, building, and securing it for testing with [initial expectations⁠(opens in a new window)](https://x.com/NateBurnikell/status/2127851078750536085) that it would remain unsolved until the end of 2027.

With safeguards disabled, GPT‑6 Astra and GPT‑6.2 Astra [solved it in every completed run⁠(opens in a new window)](https://www.aisi.gov.uk/blog/gpt-6-astra-and-gpt-6-2-astra-solve-zero-energy-our-hardest-cyber-range-to-date).

![UK AI Security Institute Zero Energy results by cumulative tokens spent. GPT-6.2 Astra succeeded in 12 of 12 runs, GPT-6 Astra in 11 of 11, and GPT-5.6 Sol in 0 of 12.](https://images.ctfassets.net/kftzwdyauwt9/2l8kytn7TT6XHnGk6Zghgd/a21f1f6b424a28cf490507469dcfeb98/uk-aisi-zero-energy.png?w=3840&q=90&fm=webp)

Given the pace of these advances, we took extra time to strengthen our safeguards before expanding access through Daybreak Blue and Red. We focused on three risks: malicious actors gaining access through compromised accounts, using our models to carry out attacks, and copying their capabilities into models without comparable safeguards. The [GPT‑6.2 Cyber system card⁠(opens in a new window)](https://deploymentsafety.openai.com/gpt-6-2-cyber) documents the safety and security controls put in place to prevent these risks.

As we [shared earlier this month⁠](https://openai.com/index/joint-statement-recent-advances-cryptography/), we’ve seen significant advances in model capabilities in cryptography and cryptanalysis domains. We’ve introduced additional safeguards across our models to limit the risk of them being misused to break widely used cryptography with attacks on modern and post-quantum algorithms or secure communication protocols.

We recognize that these safeguards can also get in the way of legitimate research, including in areas of mathematics. Much of our confidence in the cryptography we rely on today comes from decades of independent exploratory research.

As we continue tuning our safeguards to protect cryptography while reducing false positives for mathematical or security research, we plan to iteratively extend trusted access through a pilot program, [Daybreak for Cryptography⁠(opens in a new window)](https://forms.gle/KViPhe8JE5qEN6C17).

## Expanding Daybreak Blue to cyber-critical models

Since we began testing GPT‑6 Astra with a small group of security researchers and organizations, we’ve improved how we detect fraudulent applications, identify misuse, and block high-risk activity. Today, we’re inviting more individuals and organizations to test GPT‑6 Astra and GPT‑6.1 Sol with fewer cybersecurity refusals through Daybreak Blue.

In the new year, we plan to expand access to many more defenders, bring more of our latest models to Daybreak Blue, and continue improving our safeguards to support a range of legitimate security research by reducing unnecessary refusals or expanding access to red-teaming within an authorized scope.

## What’s next

We want defenders to benefit from advances in our cybersecurity research as early as possible. We’re introducing private preview programs where participating organizations will work directly with OpenAI cybersecurity researchers, who can use our most capable internal models.

One of the first applications is binary scanning. Even without access to source code, our researchers can help security teams uncover previously unknown vulnerabilities in the software and firmware they ship, assess their impact, and prioritize fixes. We’re inviting software companies, device makers, and critical infrastructure operators to help shape the service as [design partners⁠](https://openai.com/form/binary-scanning/).

- [2026](https://openai.com/news/?tags=2026)
- [Cybersecurity](https://openai.com/news/?tags=cybersecurity)

## Author

OpenAI

## Keep reading

[View all](https://openai.com/news/)

![OpenAI Voyager above a teal mesh and green particles framed by a grid.](https://cdn.openai.com/mdx-assets/9d62293a-2c41-4545-882c-e572feccec50/9b750b69-9cb0-7359-2a8b-c7268181fadf.f8b6a317.png)

[Introducing OpenAI Voyager\
\
ReleaseDec 21, 2026](https://openai.com/index/voyager/)

![Staying in the loop: Measuring human oversight of agent-mediated AI research — Cover](https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=3840&q=90&fm=webp)

[Staying in the loop: Measuring human oversight of agent-mediated AI research\
\
ResearchDec 18, 2026](https://openai.com/index/human-oversight-of-ai-research/)

![Live video in ChatGPT Voice — Card image](https://images.ctfassets.net/kftzwdyauwt9/175F9SKXh3Uf5aEpDs5UIo/9649854cacade3b5fa7f78313c1f475e/chatgpt-voice-cup-card.png?w=3840&q=90&fm=webp)

[Introducing GPT-Live-1.2 with full-duplex video\
\
ReleaseDec 18, 2026](https://openai.com/index/introducing-gpt-live-1-2/)
