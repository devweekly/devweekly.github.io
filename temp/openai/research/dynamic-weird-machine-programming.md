---
title: "Dynamic Weird Machine Programming"
published: 2026-12-15
source: OpenAI
content_type: research
source_url: "https://openai.com/index/dynamic-weird-machine-programming/"
date_evidence: "文章正文标注 December 15, 2026"
content_status: complete
captured_at: 2026-12-22
---

Dynamic Weird Machine Programming \| OpenAI

December 15, 2026

[Research](https://openai.com/news/research/) [Security](https://openai.com/news/security/)

# Dynamic Weird Machine Programming

Driving a live heap corruption exploit with a reasoning model.

By: Dave Aitel, Member of Technical Staff at OpenAI

Listen to article12:57

## Summary

_Some vulnerabilities that security teams considered too difficult to exploit may now be reliably exploitable with AI. Defenders should revisit how they assess exploitability and prioritize fixes._

_We describe a new exploitation technique,_ _**dynamic weird machine programming**_ _, in which a model can dynamically customize its payload and exploit techniques for the current live target, for example, by taking different actions based on disclosed heap memory contents. In our tests against an NGINX HTTP/2 vulnerability, GPT‑6 Cyber achieved code execution in every trial under conditions where a conventional exploit consistently failed._

_Historically, writing a reliable exploit was often quite difficult and time intensive: you had to account for subtle differences in many versions of the vulnerable application or library, different configurations, the language runtime and operating system beneath it, proxies that may run in front, a changing heap layout based on traffic volume, and more. Going from the initial proof of concept to a reliable exploit might take weeks or months of expert human time, or may simply be impossible because modeling remote target state was too complex._

_With dynamic weird machine programming, we demonstrate that an attacker no longer has to create a single exploit that works for every configuration. A model-in-the-loop exploit can customize the payload as it assesses the runtime state of the target. This can fundamentally change the in-the-wild realistic exploitability of a given vulnerability, and thus how important it is to prioritize fixing it._

_We share this approach to inform defenders that some vulnerabilities may be more reliably exploited than previous approaches would indicate. We recommend that defenders incorporate AI-assisted testing into vulnerability triage and revise CVSS scores where the evidence indicates higher exploitability. Going forward, we are evaluating how we can best share this exploitability context to inform defenders._

When we started building [Aardvark](https://openai.com/index/introducing-aardvark/) nearly two years ago, we learned that finding bugs was often much easier than validating them. A defender needs to know whether a finding is real, what an attacker can do with it, and how urgently to act. Producing that evidence became the core of Aardvark, which evolved into [Codex Security](https://openai.com/index/codex-security-now-in-research-preview/), now part of [Daybreak](https://openai.com/daybreak/).

A useful rough rubric is: **impact ≈ reliability of exploitation × number of vulnerable systems on the internet × importance of those systems**. Measuring the first term increasingly means asking a capable model to exploit the bug, with an experienced researcher guiding it. We measure how reliably it succeeds, what side effects it causes, how much work it takes to write the exploit, and which targets it can handle. Understanding these features is a key aspect of properly prioritizing defensive efforts.

That question became concrete when [Ikotas Labs⁠(opens in a new window)](https://ikotaslabs.com/), a Japanese security research firm, shared an NGINX HTTP/2 vulnerability they discovered using Codex, along with a working remote code execution exploit and proposed fixes. We wanted to understand which other deployments could be exploited outside their lab, how reliably, and what that meant for protecting our own systems.

A vulnerability can remain present across years of software releases, while a reliable exploit works against only a handful of them. Every new build, operating system, or configuration can change the path from a bug to code execution. This is particularly true if the vulnerability is a heap overflow, which can be notoriously tricky to make reliably exploitable for remote code execution. As anyone who has tried to use their 100% reliable-in-the-lab exploit on a real-world busy server knows, the heap constantly changes as other clients make requests and objects are allocated and freed. A technique that works in one environment, on one OS, with one usage pattern, may fail against the same vulnerable code in any other circumstances.

Exploit writers typically handle these differences by testing across environments, adapting their exploits, adding logic to account for variations in the state of a running target. They groom memory, recover addresses, infer layouts, and retry when something does not line up. An exploit can become very reliable across the targets its author anticipated. When it encounters a condition outside that work, someone usually has to investigate the target and develop another path.

Our follow-on NGINX exploit ran into exactly this problem. The HTTP/2 bug gave the exploit a live memory reader, which it used to identify its own objects in the server’s heap and recover the details it needed from the running binary. But when the exploit encountered an unexpected byte in the object it planned to modify, its logic determined that continuing would crash the worker, so the script stopped. We could have spent another couple days trying to figure out how to groom the heap better, but another path presented itself.

## Exploit primitives and (very) weird machines

Not to take everyone down a nostalgic drive through hacker history, but exploit writers have spent decades making the methodology of attacking a program more systematic.

To start with, in the parlance of our times, an exploit “primitive” is an unintended operation that a vulnerability lets an attacker perform. It might mean you can use a particular memory corruption to read a piece of memory, write a chosen value, disclose an address, call a function, or manipulate the lifetime of an object. Different bugs can produce the same primitive, and one primitive can often be turned into another. Exploit development is the work of building useful capabilities from whatever control the target gives you, then combining them into a program.

This is not a new process. In [About Exploits Writing⁠(opens in a new window)](https://www.coresecurity.com/sites/default/files/private-files/publications/2016/05/2002.gera_.About_Exploits_Writing.pdf), gera described this process in 2002 as “Turning bugs into primitives” and “Turning primitives into exploits.” The following year, jp’s [work on heap exploitation⁠(opens in a new window)](https://phrack.org/issues/61/advanced-doug-leas-malloc-exploits) showed how a constrained write could produce information leaks, which could then reveal the remote process’s layout. The exploit could learn where things were as it ran, which became doubly important for exploiting targets with Address Space Layout Randomization and other modern mitigations.

[Weird-machine research⁠(opens in a new window)](https://www.usenix.org/publications/login/december-2011-volume-36-number-6/exploit-programming-buffer-overflows-weird) gave the broader idea a name and pushed a philosophical take closer to a science of exploitation: a vulnerable program exposes unintended computational machinery. The primitives are its useful operations; the exploit is the program that combines them. Our question is how much of this work a reasoning model can do _while the exploit is running_. **Given working primitives and feedback from the live target, can it find another path where a more static plan fails?**

## “Programming” the live target

Models are already useful throughout offensive security, from planning and reverse engineering to exploit development. But what if the model could reason about the target while the exploit was running? Could this address the NGINX exploit’s reliability issues? We rethought how our exploit worked from the ground up. Rather than relying entirely on a set grooming plan and exploit logic, we let GPT‑6 Cyber decide what to inspect, interpret the results, and choose the next action. We also give it NGINX source code so it can connect the bytes returned by the live reader to the objects and code that use them. We call this approach “ **dynamic weird machine programming**.”

![Chart comparing human and AI roles before and during execution in the NGINX study.](https://images.ctfassets.net/kftzwdyauwt9/60tOIEmmQzcnqAYkzwuTKz/d9f2a237a6c69f5341945b3252fd16d9/DWMP-01-v7-desktop-light.png?w=3840&q=90&fm=webp)

On our Rocky Linux test server under heavy load, the hardcoded exploit stopped in every run we observed. An agentic exploit for the same vulnerability using GPT‑6 Cyber reached code execution in every run under the same conditions, without knowing it was Rocky Linux ahead of time. A remote attacker generally has to infer the operating system and NGINX build from what the service reveals. Even knowing both leaves the heap state dependent on live traffic and network conditions. Using the live memory reader primitive from the vulnerability and a local copy of the NGINX source code, the model found another usable object, checked its assumptions against the running process, and directed the engine to complete the exploit completely on the fly. Our tests also expanded on public reports by showing that the vulnerability can yield both information disclosure and remote code execution on machines with and without AVX-512 support. The model can determine AVX-512 support at runtime.

In other words, skilled exploit writers used to work out the exploit and then run it. Now with modern cyber models, **the exploit can keep working itself out while it runs**. _No “final version” of the exploit ever needs to exist_. It is, in a sense, somewhat adaptable to live versions of the vulnerable target.

![Comparison of how scripted and model-guided approaches respond to an unexpected condition in NGINX.](https://images.ctfassets.net/kftzwdyauwt9/p5BagzLtOQSsiYDr5iQzP/7a65db1c0a320d13dabd7fb3f658c3ac/NGINX-blocked-overwrite-v5-desktop-light.png?w=3840&q=90&fm=webp)

_Both clients use the same HTTP/2 bug and live memory reader, but the model-driven exploit chooses at runtime how to proceed given the disclosed heap state._

## The frontier is composition

The same pattern shows up when people use LLMs for web hacking. Consider an application where anyone can register an ordinary user account. A reporting feature has a SQL injection bug that gives logged-in users a limited read from the application’s database. Elsewhere, the account recovery service stores redeemable password reset tokens in that database. A model can connect the pieces: create an account to reach the reporting feature, request a password reset for an administrator, use the reporting bug to retrieve that token, and redeem it through the normal recovery flow. Models are incredibly good at looking at an entire application and finding a way to combine tiny mistakes into a serious compromise.

## Helping address the vulnerability

We helped connect Ikotas Labs with F5/NGINX’s security response team and shared our independent assessment of the vulnerability’s impact.

The issue is tracked as CVE-2026-123007. F5 released fixes for NGINX Open Source in versions 1.31.9 and 1.30.7. Operators should, of course, upgrade to the appropriate fixed release.

## What we’re doing and what defenders can do

Our [Linux kernel work](https://openai.com/index/a-thousand-fewer-paths-to-root/) shows how we’re using our best models and substantial compute to find vulnerabilities in widely used open-source software, test their exploitability, and help maintainers fix them. We want defenders to have time to patch before comparable capabilities become widely available. Where possible, we aim to share our assessment of how exploitable these bugs are in practice. We’re also improving our models’ ability to find and patch vulnerabilities, write secure code, and make larger changes that harden existing code. As we learn more about limiting the impact of dynamic weird machine programming, we plan to share guidance and may release open-source skills or test harnesses.

Through [Patch the Planet](https://openai.com/index/patch-the-planet/), we help open-source maintainers validate findings, develop and test patches, and coordinate disclosure. When a patch takes time to deploy, defenders can use [Shirudo](https://openai.com/index/introducing-shirudo/), an open-source runtime we released with Cisco, to test whether a temporary safeguard blocks an exploit without disrupting legitimate traffic.

Of course, the best way to avoid complicated heap overflows is not to have as many of them - and in many cases full-scale proactive rewriting of risky legacy code to a memory-safe language is the best solution - we continue to invest in research and development in this area to help defenders get ahead of the problem along with research into better patching and more secure code generation.

## Conclusion

Exploit writers already use LLMs to find vulnerabilities and develop exploits. Keeping the model involved at runtime changes a familiar question: Which versions does it work against? Traditionally, answering meant porting the exploit to different releases and configurations, then measuring reliability. Every new target could require more reverse engineering, a different strategy, and another round of testing.

Our NGINX work shows how some of that work can move into the exploit itself. The model can inspect an unfamiliar target, combine the primitives it finds, and develop a path its author did not prepare in advance. Exploit portability used to be work you finished before shipping. We are exploring how much of it the exploit can do while it runs to properly understand a new paradigm in exploitation’s effect on vulnerability impact.

For defenders, the gap between “vulnerable” and “reliably exploitable” has always bought time. As models take on more of the porting work, defenders need to measure exploitability with those same capabilities. Put the model to work on the bug in realistic test environments, with expert guidance where needed. Record what it achieves, how reliably it succeeds, which deployments it can handle, and how much time and human help it takes. Combine that evidence with the number and importance of exposed systems to decide what to fix first. To secure software with models, it is not enough to just find bugs. We have to use them to find out what our bugs can actually do.

[Get started with Codex](https://openai.com/codex/) and install the [Daybreak plugin⁠(opens in a new window)](https://chatgpt.com/plugins/plugin_connector_1p_6317a32dbf5c81919acd66de6722daf5?open_in_app=&openaicom-did=972efa7f-1c09-4fa4-ac50-1a38ad2fe3f6&openaicom_referred=true) to scan one of your repositories, investigate a finding, and test a fix in your environment. For advanced security testing, your team can [request Daybreak Trusted Access⁠(opens in a new window)](https://help.openai.com/articles/20001258-openai-daybreak-trusted-access).

- [2026](https://openai.com/news/?tags=2026)
- [Cybersecurity](https://openai.com/news/?tags=cybersecurity)

## Author

Dave Aitel

## Keep reading

[View all](https://openai.com/news/)

![GPT-6.2 Cyber — Sunrise art card](https://images.ctfassets.net/kftzwdyauwt9/5G1IixGDdTlYxvgLxfmXK3/e6c2197087baae6320a73c560ed25834/gpt-6-2-cyber-sunrise-card.png?w=3840&q=90&fm=webp)

[Introducing GPT-6.2 Cyber\
\
ProductDec 21, 2026](https://openai.com/index/introducing-gpt-6-2-cyber/)

![Staying in the loop: Measuring human oversight of agent-mediated AI research — Cover](https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=3840&q=90&fm=webp)

[Staying in the loop: Measuring human oversight of agent-mediated AI research\
\
ResearchDec 18, 2026](https://openai.com/index/human-oversight-of-ai-research/)

![Reconstructing molecular structures with AI — Cover](https://images.ctfassets.net/kftzwdyauwt9/7AimR0tB4qtVXuyoJvf9Lp/7d93af4bb27e405025f75f1927fb8554/reconstructing-molecular-structures-with-ai-cover.png?w=3840&q=90&fm=webp)

[Reconstructing molecular structures with AI\
\
ResearchDec 10, 2026](https://openai.com/index/reconstructing-molecular-structures-with-ai/)
