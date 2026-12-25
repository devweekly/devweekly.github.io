---
title: "Introducing GPT-Live-1.2 with full-duplex video"
published: 2026-12-18
source: OpenAI
content_type: news
source_url: "https://openai.com/index/introducing-gpt-live-1-2/"
date_evidence: "文章正文标注 December 18, 2026"
content_status: complete
captured_at: 2026-12-22
---

Introducing GPT-Live-1.2 with full-duplex video \| OpenAI

December 18, 2026

[Release](https://openai.com/research/index/release/) [Product](https://openai.com/news/product-releases/)

# Introducing GPT‑Live‑1.2 with full-duplex video

A new voice model that can listen, speak, and see—all at the same time

People use live video in ChatGPT Voice to show what they’re working on, from decorating a birthday cake to changing a tire.

![Live Video in ChatGPT Voice — Hero poster](https://images.ctfassets.net/kftzwdyauwt9/52ICSRK3Ipmor2fJcYEBj1/83bdf3ab1c0b6fbed3ac5a59614e5534/live-video-in-chatgpt-voice-hero-poster.jpg?w=3840&q=50&fm=webp)

00:0001:16

Listen to article8:30

We’re introducing GPT‑Live‑1.2, our smartest and most natural-sounding voice model yet, with native support for full-duplex video.

With GPT‑Live‑1.2, **ChatGPT can listen, speak, and see all at once** with the same natural back-and-forth you’re used to with earlier GPT‑Live models. Live video is particularly useful for things like step-by-step guidance, proactive feedback, and translating written text. For example, you can point your camera at furniture you’re assembling and get live updates during each step of the process, or translate street signage while traveling abroad.

You’re always in control of what ChatGPT sees – the camera is only active when you turn on live video to ask questions about the world around you. You can also share your phone screen with ChatGPT and talk through what’s currently visible, like a car insurance form you’re filling out or finding your way around a new app.

GPT‑Live‑1.2 is now the default voice model for Plus, Pro, Business, and Enterprise users in ChatGPT, and includes live video and screen sharing on iOS and Android. It also powers voice in Codex and calls with your dot. GPT‑Live‑1.2 Quip is the default voice model for Free and Go users in ChatGPT. It brings better intelligence than GPT‑Live‑1.1 alongside improved audio perception and instruction following to our most accessible plans. We’re also launching 15 new voices in English (UK, India, Australia, Ireland), Egyptian Arabic, Mandarin Chinese, Spanish (Spain), and Turkish, bringing a total of 41 unique voices across 11 languages to ChatGPT.

Developers can now use GPT‑Live‑1.2 in the OpenAI API, including full-duplex video capabilities. We’re also launching 10 new voices in the API across Turkish, Mandarin, Spanish, Korean, Egyptian Arabic, and Indian English—bringing the total number of API voices you can choose to 40.

## Native full-duplex video

[GPT‑Live‑1](https://openai.com/index/introducing-gpt-live/) introduced a full-duplex audio architecture, allowing the model to listen and speak at the same time. GPT‑Live‑1.2 extends this architecture to live video — enabling the model to listen, speak, and **see** all at once.

During voice conversations in ChatGPT, the model continuously processes speech and video frames from your camera or shared phone screen. At the same time, it determines when to speak or when to delegate more complex reasoning tasks to our frontier models. This lets the model do things like troubleshoot hardware issues, translate written text, or give visual feedback, all in real time.

Your browser does not support the video tag.![Full-duplex video — Opening frame for CDN playback](https://images.ctfassets.net/kftzwdyauwt9/33PMzwxcS4kNQxyaUA4jJD/076ee1da8158351851dbe8fa017a4fa4/full-duplex-video-native-poster.svg?w=3840&q=50)

## Improved intelligence and naturalness

GPT‑Live‑1.2 is much better at reasoning through what you’ve said and following your instructions, including things like how detailed responses should be and when and how it should chime in. Conversations also feel more natural and expressive, with more authentic and consistent accents across a wide range of languages. Even in noisy environments, it can distinguish between speakers, keep track of who said what, and recognize when it’s being addressed.

## Evaluations

GPT‑Live‑1.2 scored higher than or tied every other model we evaluated on 4 out of 5 video benchmarks.

52.337.744.761.580.037.717.812.557.854.449.8³——62.0—52.3——61.2—33.532.435.4——

## Video¹

Search evaluations

| Benchmark | Metric | GPT-Live-1.2 (Astra 6.3) | Gemini Live Duplex 1 (Medium)¹ | Gemini 4 Live (High) | Inkling Interaction | TML-Interaction-Small |
| --- | --- | --- | --- | --- | --- | --- |

No matching evaluations

GPT‑Live‑1.2 also scored higher than every other model on 4 out of 5 voice benchmarks.

88.391.360.895.594.084.783.337.394.918.583.682.734.094.760.079.0\*79.3—92.621.5\*82.0\*84.7—92.781.0\*88.086.950.295.238.0\*66.7\*66.9—96.2\*22.5\*—88.4————83.8—89.8—

## Voice⁵

Search evaluations

| Benchmark | Metric | GPT-Live-1.2 (Astra 6.3) | GPT-Live-1.2<br>Quip (Astra 6.3) | GPT-Live-1.1 (Astra 6.0) | Gemini 4 Live (High) | Gemini Live<br>Duplex 1 (Medium) | Gemini Live 1 (High) | Grok Voice 3.0 | Inkling<br>Interaction (Inkling 2) | Muse Realtime Voice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

No matching evaluations

All scores in both tables are percentages. A dash means we don’t report a comparable score.

## Show ChatGPT what you see

Live video in ChatGPT enables use cases that weren’t possible with voice alone. ChatGPT can now see the world around you and proactively respond to what it sees in real-time, making it particularly useful for answering questions, solving problems with step-by-step guidance, learning with proactive feedback, and translating written text.

**Answer questions about the world around you**

ChatGPT can help you follow your curiosity and answer questions about your surroundings. You can point it at a plant you want to identify, a city landmark you want to learn more about, or a parking sign you’re trying to decipher.

To use live video in ChatGPT, start a voice conversation and click the video icon in the top right corner. Once a live video session has started, you can have a conversation with ChatGPT about what your camera sees.

A person points their phone at the bay and asks ChatGPT about the view.

![ChatGPT live video — Bay view opening frame](https://images.ctfassets.net/kftzwdyauwt9/3dbhWfnNLBmL62EgBL3mKS/bec4308b9e8ae5ce3e77c4c431893298/chatgpt-live-video-bay-view-opening-poster.png?w=3840&q=50&fm=webp)

00:00

**Troubleshoot problems with step-by-step guidance**

ChatGPT can also guide you through solving everyday problems, such as troubleshooting a broken dishwasher, replacing a flat tire, or learning a new recipe. Show it what you see, and it can walk you through what to do step-by-step.

ChatGPT follows along as a person mixes pancake batter and offers step-by-step guidance.

![ChatGPT live video — Pancake mix poster](https://images.ctfassets.net/kftzwdyauwt9/4osVKegR4nNkF1FddAabQr/168a49dd286d8ea36f1b4c1c82117901/chatgpt-live-video-pancake-mix-poster.png?w=3840&q=50&fm=webp)

00:00

**Learn something new**

Full-duplex video lets ChatGPT listen, speak, and see simultaneously, so it can proactively chime in when it makes sense. During an intensive yoga session, it could react at the very moment when your form in a specific pose starts to waver.

**Translate written text**

When traveling somewhere you don’t speak the language, ChatGPT with live video can be particularly helpful with translating restaurant menus, navigating street signage, or explaining museum signs.

A person shows ChatGPT a restaurant menu written in Traditional Chinese and asks for a translation.

![ChatGPT live video — Menu translation poster](https://images.ctfassets.net/kftzwdyauwt9/7gcpDWPl04xCXLSilyB2qD/83c4f73701f6114731d7d64e1d8af470/chatgpt-live-video-menu-translation-poster.png?w=3840&q=50&fm=webp)

00:00

**Share your screen**

Screen sharing lets you talk to ChatGPT about an app, document, or anything else on your phone screen. For example, if you’re exploring a new app or trying to change an unfamiliar phone setting, you can share your screen and have ChatGPT guide you through it as you go.

To share your screen, open the + menu during a voice conversation and select “Share screen.”

![Three iPhone screens show how to share your screen in ChatGPT Voice. Tap the plus button, choose Share screen, then tap Start Sharing with ChatGPT selected.](https://images.ctfassets.net/kftzwdyauwt9/61CA0V3ADvoQf4I4AAfsbs/ec73e2daac47d1b7a392acea548fca82/chatgpt-voice-screen-sharing.png?w=3840&q=90&fm=webp)

## Build audio-visual agents with the OpenAI API

Ryan Callaghan, an AI voice solutions engineer at Fin, describes using GPT-Live-1.2 for customer service.

![Fin Voice with GPT-Live-1.2 — Video poster](https://images.ctfassets.net/kftzwdyauwt9/4mkwl5pnAWK7RS4LcDsdJ1/a21516e704c41f665295d7dc714c2d85/fin-voice-customer-story-poster.png?w=3840&q=50&fm=webp)

00:00

GPT‑Live‑1.2 with live video is available in the OpenAI API, enabling developers to build voice agents that can hear, speak, and see at the same time. For example, an agent can guide a customer through connecting the right cables on a new router, while a software agent can follow a user’s shared screen and walk them through creating their first dashboard.

For more control over the pace of conversation, developers can also adjust how quickly the model responds with the new `speech_eagerness` parameter. Turn it up for faster back-and-forth exchanges, or down to give users more time to pause and think.

1 of 4

> “GPT‑Live‑1.2 has made Fin Voice noticeably more reliable. In our tests, it reduced hallucinations in voice generation by an order of magnitude and improved answer reliability by about 20% compared to GPT‑Live‑1.1.”

—Alihan Zihna, Staff Machine Learning Scientist, Fin

## Building on our commitment to empower everyone

One of the most meaningful applications of realtime AI models is empowering people with disabilities. [Skydive⁠](https://openai.com/index/meet-skydive/) is a recent example of how AI can help those with limited mobility navigate their computers and get things done using only their voice. Similarly, GPT‑Live‑1.2 with live video can help people who are blind or have low vision navigate the world more independently.

Be My Eyes is an app that connects people who are blind or have low vision with sighted volunteers and AI-powered visual assistance. They have been testing GPT‑Live‑1.2 to help users get real-time guidance about their surroundings and complete everyday tasks with confidence.

> “Be My Eyes is on a mission to make the world more accessible to people who are blind or have low vision. GPT‑Live‑1.2 gives people greater independence in everyday life — by helping a parent work through homework with their child, offering feedback on an outfit or makeup for a night out with friends, or letting someone know when their taxi pulls up.”

—Mike Buckley, CEO, Be My Eyes

> “The way I approach makeup as a blind person has always, always been to research the life out of whatever look I'm trying out. Today, live video walked me through a lighter smoky eye. I've never done one that minimal before, and this was a brand new selection of eyeshadow colors. It guided me correctly, advised me on very light product placement because pressed powder is a nightmare, and it made sure I was symmetrical. There has been no model that can react quickly enough to do this before. I'm so impressed. More than that, I am deeply moved. I've avoided eyeshadow palettes for my whole life. This will change people's lives who have never had this freedom before.”

—Danielle, Be My Eyes user

## Safety

GPT‑Live‑1.2 builds on the safety training and safeguards of our previous voice models and introduces additional protections designed specifically for live video. We trained the model to recognize cues from video inputs and take potential risks into account when responding.

We expanded our audio safety evaluations to better reflect everyday conversations, including how the model handles sensitive topics and interacts with teens.

For video, we added video-input safety training and developed new evaluations using both filmed and synthetic footage.

GPT‑Live‑1.2 outperformed GPT‑Live‑1.1 on most of our audio safety evaluations. It also outperformed Advanced Voice Mode on our video safety evaluations. GPT‑Live‑1.2 Quip was broadly on par with the safety performance of GPT‑Live‑1.1 Quip. You can read more about safety testing in the [GPT‑Live 1.2 system card⁠(opens in a new window)](https://deploymentsafety.openai.com/gpt-live-1-2).

## Availability & limitations

GPT‑Live‑1.2 is now the default voice model in ChatGPT, Codex, and Dots for all Plus, Pro, Business, and Enterprise users. GPT‑Live‑1.2 Quip is now the default voice model for Free and Go users in ChatGPT.

Live video and screen sharing are now available in ChatGPT on iOS and Android for all Plus, Pro, Business, and Enterprise users. These features are no longer powered by Advanced Voice, which we retired earlier this month.

Developers can build with GPT‑Live‑1.2 in the OpenAI API. See our [developer documentation⁠(opens in a new window)](https://developers.openai.com/api/docs/guides/live) for implementation details and examples.

While using live video, the model may make mistakes, such as missing quick movements, misreading small text, or claiming you completed a step you actually skipped. We’ll continue to work on improving the live video experience over time.

- [2026](https://openai.com/research/index/?tags=2026)

## Author

OpenAI

## Evaluation notes

1. 1\. For video, unless otherwise noted, competitor scores are sourced from their respective blog posts or original research papers. We evaluated Gemini Live Duplex 1 through the Gemini Live API with default system instructions and medium thinking level.

2. 2\. ProactiveVideoQA, Charades, and RepCount-A follow the streaming evaluation protocols described by Thinking Machines Lab.

3. 3\. Gemini 4 Live reports results only on the WEB+EGO subset of ProactiveVideoQA. On the same subset, GPT-Live-1.2 scores 50.6%.

4. 4\. We adapted AV-SpeakerBench for streaming evaluation by synthesizing speech for the instructions, questions, and answer choices and streaming each video with its original audio.

5. 5\. For voice, we used published scores from [Artificial Analysis⁠(opens in a new window)](https://artificialanalysis.ai/speech-to-speech) and [τ-bench⁠(opens in a new window)](https://taubench.com/leaderboard/?benchmark=voice). We ran additional evaluations to fill gaps. An asterisk (\*) marks our runs on non-OpenAI models.

6. 6\. On [τ-Entity⁠(opens in a new window)](https://taubench.com/leaderboard/?benchmark=voice&domain=intake) (pass³), a task passes only if the model captures the correct name, email address or other detail in all three audio conditions.

7. 7\. We gave [interruptions and backchannels⁠(opens in a new window)](https://artificialanalysis.ai/speech-to-speech#conversational-dynamics-full-duplex-bench-subset-category-breakdown-chart) equal weight.

8. 8\. We gave [side conversations and background speech⁠(opens in a new window)](https://github.com/DanielLin94144/Full-Duplex-Bench) equal weight.


## Keep reading

[View all](https://openai.com/news/)

![OpenAI Voyager above a teal mesh and green particles framed by a grid.](https://cdn.openai.com/mdx-assets/9d62293a-2c41-4545-882c-e572feccec50/9b750b69-9cb0-7359-2a8b-c7268181fadf.f8b6a317.png)

[Introducing OpenAI Voyager\
\
ReleaseDec 21, 2026](https://openai.com/index/voyager/)

![GPT-6.2 Cyber — Sunrise art card](https://images.ctfassets.net/kftzwdyauwt9/5G1IixGDdTlYxvgLxfmXK3/e6c2197087baae6320a73c560ed25834/gpt-6-2-cyber-sunrise-card.png?w=3840&q=90&fm=webp)

[Introducing GPT-6.2 Cyber\
\
ProductDec 21, 2026](https://openai.com/index/introducing-gpt-6-2-cyber/)

![Market beyond your means — Cover](https://images.ctfassets.net/kftzwdyauwt9/1MSUaYft7QXxCPNRVqapS9/a0963728647270322c5658e21ca41300/market-beyond-your-means-cover.png?w=3840&q=90&fm=webp)

[Market beyond your means\
\
ProductDec 18, 2026](https://openai.com/index/market-beyond-your-means/)
