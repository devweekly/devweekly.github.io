---
title: "The next generation of game development"
published: 2026-12-21
source: OpenAI
content_type: publication
source_url: "https://openai.com/index/next-generation-game-development/"
date_evidence: "文章正文标注 December 21, 2026"
content_status: complete
captured_at: 2026-12-22
---

The next generation of game development \| OpenAI

December 21, 2026

# The next generation of game development

![Skye, a little monster with shaggy cream fur, curved horns, and bright blue eyes.](https://cdn.openai.com/ctf-cdn/86171526-9d1e-4a03-b9ec-04ba2f110df8/2c4f55e5-d4ae-4f9e-97c3-9eb4c22f615a.webp)

Listen to article10:08

A behind-the-scenes look at how OpenAI and its partners used AI to build games.

![The future of game development](https://images.ctfassets.net/kftzwdyauwt9/iw2I4ebsnns94WpseTHX9/859116a87bd354e0a6a4a7f608c2a693/362efe43eae95122eb1f5948f509f0f7.png?w=3840&q=50&fm=webp)

00:0004:12

The time and cost of building a game often determine which ideas get explored and which features get developed. With our latest AI models, game developers can test more ideas in less time, take on more ambitious projects, and spend more time refining what makes a game fun to play.

Through [OpenAI Voyager⁠](https://openai.com/index/voyager/), we’re giving select companies and research organizations earlier access to our most advanced AI capabilities. The first model we are making available through the Voyager program, GPT‑Ada, can create increasingly realistic, fully editable 3D worlds. They can handle much of the technical work involved in building those worlds while giving artists precise control over everything from the way a character moves to how light falls across a room.

To explore what these capabilities could mean for game developers and animation studios, we used GPT‑Ada to build two games.

- Alongside filmmakers at [Native Foreign⁠(opens in a new window)](https://nativeforeign.co/) and [Amersia⁠(opens in a new window)](https://amersia.ai/), we turned the world of their upcoming animated film CRITTERZ into a playable game. Using footage and concept art from the production, GPT‑Ada recreated the film’s characters and environments and animated them in new situations.

- At OpenAI, a small team built an original game from scratch in [Unreal Engine⁠(opens in a new window)](https://www.unrealengine.com/), drawing on what we learned from experts at Epic Games. With GPT‑Ada, the team tested dozens of prototypes and created a world in which players could break apart hundreds of individually modeled objects.


For game studios, faster prototyping gives developers greater creative freedom to explore ideas in parallel. For filmmakers, it could make it practical to develop a game alongside a film, with each informing the other as the story evolves.

Here’s what we learned while building two games in two weeks.

## Bringing an animation to life as a game

A gameplay tour of the island in CRITTERZ

![Game development > CRITTERZ island tour poster](https://images.ctfassets.net/kftzwdyauwt9/2PAogoMOeUC7GAnaJyEsw1/08252b15d581c71584bad54b297a8415/dc01c7adf851cb3bb3b5d776cc827073.jpg?w=3840&q=50&fm=webp)

00:00

- [Download CRITTERZ for Mac(opens in a new window)](https://cdn.openai.com/ctf-cdn/17bce258-4161-41af-982f-6ce1a4db4be9/CRITTERZ-Mac.zip)
- [Download CRITTERZ for Windows(opens in a new window)](https://cdn.openai.com/ctf-cdn/4bcd248e-1cd1-484b-89e8-189a00488009/CRITTERZ-Windows.zip)

_Note: The CRITTERZ game is a research preview. Performance may vary, and the game may not run on all devices. The file size is approximately 1.8 GB._

Native Foreign, the studio behind the animated short CRITTERZ, is now developing a feature-length animation with Amersia. In collaboration with the filmmakers, a small team at OpenAI used footage and concept art from the production to recreate the film’s island in Unreal Engine using GPT‑Ada.

Adapting an animated film into a game requires creating a world that players can explore from any angle and characters that can respond to situations the filmmakers never animated. GPT‑Ada’s advances in video understanding, 3D modeling, and animation helped us do this while preserving the visual style and personality of the original film.

### Skye and the island

We wanted players to recognize Skye, the film’s main character, from her first few steps.

Given clips from the film and 2D concept art, GPT‑Ada identified the timing of Skye’s movements and the subtleties of her gestures. It used that understanding to create a playable 3D character, generating the geometry, textures, materials, and animations that determine how she looks and moves.

GPT‑Ada could then draw on those movements to animate Skye in situations that never appeared in the film. When Skye climbs out of a pond, for example, she shakes herself dry in a way that’s consistent with how she moves on screen.

To give artists finer control over Skye’s expressions, we used Codex to build a custom tool called Character Studio. Artists could adjust Skye’s eyebrows, eyelids, and mouth independently, then experiment with different versions of the same expression.

Your browser does not support the video tag.![Game development > Character Studio poster](https://images.ctfassets.net/kftzwdyauwt9/1ywJwFJ3cXyiyMXx7CQX0P/1fc493e973a231e095bcb7a2d81a6107/96420aeeab47b267ac7b63c22605582c.jpg?w=3840&q=50&fm=webp)

00:00

GPT‑Ada also built the island’s landscape and the systems that govern how players interact with it.

It sculpted mountain ridges, shaped winding tree roots, and scattered ferns along the trails. It created the meshes and textures for the landscape, shaders that made grass bend as Skye passed, and reflections that rippled across the lake. It also implemented the physics governing Skye’s glider, accounting for how wind and gravity affect her flight at different speeds.

GPT‑Ada’s ability to work across these disciplines in parallel meant the team could experiment with gameplay while the island was still taking shape. As we refined the landscape, we could also test how Skye moved through it and how the environment responded to her.

### Turning the island into a game

Once we had the character and the world, we turned to the story. Throughout the main missions, Skye needs to navigate broken platforms behind a waterfall, navigate a spider cave, and scale a root wall.

We used GPT‑Ada in Codex to build another custom tool that let us plot Skye’s adventure on a 3D map, place characters, write their dialogue, and trace the route from one challenge to the next. The model turned those instructions into a playable mission. An hour after giving it the map and accompanying details, we were playing through the quest.

A small team at OpenAI built the game prototype in about two weeks, working with the filmmakers. For film studios, this suggests a new possibility: developing a game alongside a film, rather than adapting it only after the film is finished. The two projects can inform one another as their characters, stories, and worlds evolve.

## Building an original game in Unreal Engine

Your browser does not support the video tag.![Sunlit attic in Bite Size Town](https://images.ctfassets.net/kftzwdyauwt9/5jtohKcaFNWxpsq470aURO/d856ae8bb74fd01f93ba88be23a21e8a/bc76e4e432a6c1812b1fac0bd5d44e5f.jpg?w=3840&q=50&fm=webp)

00:00

For our second project, we wanted to see how far GPT‑Ada could take a small team building a game from scratch in Unreal Engine 5.9, real-time 3D software built by Epic Games.

To better understand the technical and creative challenges of developing AAA games, we turned to the team at Epic. Specialists across art, technical design, gameplay, lighting, physics, and rendering shared how they approach these challenges and where they’re already using AI in their work. What we learned helped us improve our models’ capabilities in game development.

### Game ideation

When we started, we didn’t have a story, a character, or even a genre in mind. We treated the first week as a game jam, sketching out ideas and creating early concept art with ChatGPT Images 2.6.

Previously, if two promising ideas emerged from a brainstorm, we might have spent weeks building a prototype of one before knowing whether it was fun to play. With GPT‑Ada in Codex, we could play early versions of both in a single afternoon.

After testing dozens of prototypes, we landed on a game called Bite Size Town. You start as a stapler, small enough to bite a chunk out of a wooden apple, and you grow until the house you’ve been exploring fits between your jaws.

Bite Size Town

# Bite Size Town

- [Download for Mac(opens in a new window)](https://cdn.openai.com/ctf-cdn/4a172efc-478c-48d4-ba3b-7f69664f7ba0/Bite-Size-Town-Mac.zip)
- [Download for Windows(opens in a new window)](https://cdn.openai.com/ctf-cdn/dec81af5-763b-489e-a0b1-2c1c7947c407/Bite-Size-Town-Windows.zip)

_Note: Bite Size Town is a research preview. Performance may vary, and the game may not run on all devices. Expected to work on Windows 11, and macOS 14 or later._

### Asset creation, scaling, and physics

The central challenge in Bite Size Town was making each bite feel convincing as the player grew. That meant creating hundreds of objects that could break apart at different scales, from a small bite out of a piece of wood to an entire house splitting in two.

Take the helmet and wooden duck in the example below. Creating an object with this level of detail might ordinarily take an artist multiple days. Working with GPT‑Ada in Codex, we created and animated it in four hours.

To simulate how a wooden object breaks apart, GPT‑Ada had to reason about its internal structure. Each fragment needs to have the right shape, texture, and material properties, including on surfaces that are invisible until the object breaks apart.

Given design references, GPT‑Ada created a 3D model of the duck, along with 16 larger chunks and 37 smaller fragments. It generated the mesh and textures for each piece, determined how to apply them to the underlying geometry, and inspected its work to correct inconsistencies.

GPT‑Ada mapped the grain of the wood across dozens of individually modeled pieces so the pattern on one fragment continued where it left off on the next. It also accounted for how light would reflect differently off two surfaces of the same fragment. As the pieces separate, you can see how the fragments appear to have come from the same block of wood.

Helmet · Chomps fracture study

GPT‑Ada assembled the pieces into a Geometry Collection, grouping smaller fragments into larger chunks so Unreal Engine’s Chaos Physics system could simulate how the object breaks apart. It also created efficient collision shapes for the pieces so they could interact realistically with other objects, and animated the duck’s chomping motion.

Creating a single asset with this level of detail might ordinarily take an artist a full week. We gave GPT‑Ada in Codex design references and worked with it to refine the fracture pattern. In four hours, it had created the geometry and textures, set up the nested geometry collection for Chaos Physics, and animated the duck. We then brought this level of detail to approximately 600 more distinct objects in the game, each with their own fracture patterns.

Destruction is a central part of many games, but creating detailed fracture patterns for every object in a world has traditionally required considerable time and effort. GPT‑Ada makes it more practical for developers to build environments where players can interact with and reshape more of the world around them.

1 of 4

> “Building a scene has long been one of the biggest challenges for AI in game development, and OpenAI’s latest models are a major leap forward in spatial reasoning. They unlock significant advancements for game development in Unity, from procedural 3D generation and scene layout to fine-tuned editing. By representing 3D scenes as intermediate code, they make it easy to iterate on quality and consistency while shaping a world to your exact vision. Creators can take a blank scene in Unity and build cohesive 3D spaces from scratch, up to a city scale, so anyone with an idea can get to the fun part sooner: playing the game, seeing what works, and making it their own.”

— **Felix Thé**, SVP, Chief AI Officer and Product & Technology, Unity

## From concept art to animated characters

Game development is an iterative process. With our latest models, artists and developers can take a character from concept art to a 3D model, experiment with how it moves, and refine its animation and visual effects. Moving through these steps faster gives creators more room to experiment with bringing their creative vision to life.

Below, we show how the quality of the game assets improves as you increase GPT‑Ada’s reasoning effort. We’ve included the prompts so you can try it yourself and include examples built in [Unity⁠(opens in a new window)](https://unity.com/) with the [Unity CLI⁠(opens in a new window)](https://docs.unity.com/en-us/unity-cli/unity-cli), [Unreal Engine⁠(opens in a new window)](https://www.unrealengine.com/), and [Blender⁠(opens in a new window)](https://www.blender.org/).

### 3D characters

To create 3D characters, the latest models receive a reference and instructions to turn the 2D reference into a 3D model.

Concept art

![Concept art for the Ferret Astronaut](https://cdn.openai.com/ctf-cdn/86171526-9d1e-4a03-b9ec-04ba2f110df8/2afb5e3b9d3505849fff86ed6cf8ee10.jpg?w=3840&q=90&fm=webp)

Video

Your browser does not support the video tag.![](https://cdn.openai.com/ctf-cdn/3639f2a8-e709-4bc0-ae6f-a9454b8983be/be35b3286cd563d0d1a19fbfa8f0775a.jpg)

Reasoning effortLightMediumHighExtra HighMaxProPersistent · 2hPersistent · 4hPersistent · 8hPersistent · 12hRun time12:00:04

```
Create a 3D model of the referenced character including materials and editable rig

## REFERENCES

- Preserve its distinctive anatomy and face
- Match the reference's identity, silhouette, anatomy, proportions, colors, and distinctive details from multiple angles
- The 3D model should be indistinguishable from the reference

## SHAPE AND MESH CONSTRUCTION

- Use connected, clean, deformation-friendly surfaces for continuous anatomy; coherent attachment for separate rigid parts . No intersecting piles of primitives
- Geometry serves silhouette and deformation; avoid excessive eyes, hidden geometry or repeated detail
  - Hair/fur/feathers must look intentional and survive export, not become arbitrary triangular spikes

## UVS, TEXTURES AND MATERIALS

- Create clean UVs with discreet seams, consistent density and padding
  - Inspect highlighted seam borders, checker distortion and textured seams across moving joints
- Match the reference's materials with editable source and exportable PBR/embedded textures
  - Preserve appearance in the production asset, not just the authoring viewport

## CRITIQUE, IMPROVEMENT AND REGRESSION CHECKS

- Compare references and before/after exports; fix the largest visual defects
- Inspect the actual production asset from multiple angles and in motion

Return the GLB and a 10 second orbit video of the unanimated created character.
```

### Animations

For animations, we provide the GLB from the 12-hour Persistent run and a simple explanation of the requested animation.

Your browser does not support the video tag.![](https://cdn.openai.com/ctf-cdn/86171526-9d1e-4a03-b9ec-04ba2f110df8/dac5c8dca2b51ec089a799b6a9fded57.jpg)

00:00

IdleWalkJumpMore

Reasoning effortLightMediumHighExtra HighMaxProPersistent · 2hPersistent · 4hPersistent · 8hPersistent · 12hRun time12:00:19

```
Start with the referenced 3D character and create idle, walk, jump and landing animations with the effects of microgravity in space. Give the character a distinctive sense of weight and movement based on its shape and proportions. Blend naturally between actions as the player changes speed and direction.

Return animated.glb containing the original Ferret Astronaut (ferret_acrobat.glb and ferret-coat.glb), its materials, an editable rig and separate named Idle, Walk, Jump and Landing clips. Return a self-contained offline playable demo (demo.html) with speed, direction and jump controls, and a 20-second MP4 (preview.mp4) showing the actions and transitions.
```

### Visual effects

Visual Effect tasks are given the animated GLBs and a simple explanation of the effect to create.

Your browser does not support the video tag.![](https://cdn.openai.com/ctf-cdn/86171526-9d1e-4a03-b9ec-04ba2f110df8/5e35bd90c8ea051bbc8ff9a194bb5268.jpg)

00:00

Reasoning effortLightMediumHighExtra HighMaxProPersistent · 2hPersistent · 4hPersistent · 8hPersistent · 12hRun time12:00:08

```
Add a magnetic-boot effect to the provided animated character.

- At Idle, keep a faint turquoise glow in the boot treads.
- During Walk, briefly light the tread pattern on the deck beneath each planted foot. As the boot lifts, a few fine strands of light stretch between the sole and the deck, then snap free.
- On Jump, let both boots release in sequence. A few luminous specks drift away from the launch point and keep drifting even if the ferret changes direction. Keep the middle of the jump quiet so the floating pose and tail carry the motion.
- On Landing, the first boot sends a thin ring of light across the deck. The second catches with a smaller pulse, and the suit’s turquoise collar lights settle back to idle. Sync a soft magnetic click to each contact.

Use @Sound to generate sound effects that enhance each visual effect. Listen back to the sound to ensure it fits the effect and make improvements as needed.

Return the GLB and a preview.mp4 of the full effect in action with audio.
```

Our latest models can help game developers and filmmakers take on more ambitious projects that would previously have been too expensive or time-consuming to pursue.

If your studio would like to try these models in Codex, [register your interest in OpenAI Voyager⁠](https://openai.com/form/voyager/).

- [2026](https://openai.com/research/index/?tags=2026)
- [Exploration & Games](https://openai.com/research/index/?tags=exploration-game)

## Author

OpenAI

## Keep reading

[View all](https://openai.com/news/)

![Staying in the loop: Measuring human oversight of agent-mediated AI research — Cover](https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=3840&q=90&fm=webp)

[Staying in the loop: Measuring human oversight of agent-mediated AI research\
\
ResearchDec 18, 2026](https://openai.com/index/human-oversight-of-ai-research/)

![Reconstructing molecular structures with AI — Cover](https://images.ctfassets.net/kftzwdyauwt9/7AimR0tB4qtVXuyoJvf9Lp/7d93af4bb27e405025f75f1927fb8554/reconstructing-molecular-structures-with-ai-cover.png?w=3840&q=90&fm=webp)

[Reconstructing molecular structures with AI\
\
ResearchDec 10, 2026](https://openai.com/index/reconstructing-molecular-structures-with-ai/)

![The GPT-6 family of models demonstrates intrinsic protein-design capabilities — Cover](https://images.ctfassets.net/kftzwdyauwt9/3R33tya2DbYjbinXosKZnX/791e05bf51a254cbf0b11f804f1d4d4f/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities-cover.png?w=3840&q=90&fm=webp)

[GPT-6 models demonstrate intrinsic protein-design capabilities\
\
ScienceNov 24, 2026](https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities/)
