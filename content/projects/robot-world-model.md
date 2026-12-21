---
title: A world model for my robot vacuum
kicker: Personal project · 2026 · in progress
tags: PyTorch, DINOv2, World models, Robotics
buttons: [Code on GitHub](https://github.com/ixsanpe/systems-lab/tree/main/04-world-models)
---

I wanted to learn how world models work by building one on real hardware: my robot vacuum.
A world model predicts what the robot will see next, given what it sees now and the action it takes.
With that, the robot can try actions in its head before doing them.

![Left: the path the robot drove during a two-minute recording, with three numbered points. Right: the robot's camera view at each of those points: a desk by a window, the same desk up close, and a white wardrobe.](../assets/robot-world-model-trajectory.jpg "One of the recorded drives: the path and three frames from the robot's camera.")

## The setup

@include robot-world-model/setup.html

## How it works

- **Control and camera.** The vacuum has no public API for driving, so I found the move command in the app's traffic and sent it with the open-source [deebot-client](https://github.com/DeebotUniverse/client.py). I also read the camera's video stream (WebRTC) in Python.
- **Data.** I recorded drives with random commands, plus a one-hour cleaning run: a camera frame, the action and the robot's position, twice per second. About 1.1 hours in total.
- **Model.** A frozen DINOv2 encoder turns each frame into features. A small transformer learns to predict the next frame's features from the last few frames and the action.
- **Planning.** To reach a goal image, the robot imagines every short sequence of actions with the model, takes the first step of the best one, and plans again half a second later.

## Why this recipe

I come from VAEs, so I read a world model as a sequential VAE with actions: encode each frame into a latent, then predict the next latent from the action. I followed [DINO-WM](https://arxiv.org/abs/2411.04983), which keeps it simple: a frozen DINOv2 encoder, so an hour of video is enough; no decoder, since planning only compares features; and a deterministic predictor, which is fast but blurs the future when it's uncertain.

@include robot-world-model/model.html

## On the robot

For the live test, the robot takes a goal photo, gets turned away, and has to find that view again using only its camera and the model.
This is the run that worked: turned 80° away, it turned back, went past the goal, came back and stopped 6° from it by itself.

![Three camera views from the live run: the goal view of a living room, the view after the robot was turned 80 degrees away facing a window, and the view where the planner stopped, nearly the same as the goal. Below, a chart of the robot's heading relative to the goal over 6.5 seconds: it turns left past the goal to about 70 degrees, then turns right and settles near zero, with the chosen actions shown as coloured bars.](../assets/robot-world-model-live.jpg "A live run on the robot. The heading comes from the robot's own position and is only used for this chart; the model never sees it.")

So far it works in 1 of 10 tries. Usually the robot doesn't move at all, because my recordings barely show it starting from standstill. Next, I'm recording drives that start and stop.

## Sources

- [World Models](https://www.youtube.com/watch?v=cTTmUZlOF2s): lecture 8 of Robot Learning at ETH Zürich, by Oier Mees
- [Probabilistic AI](https://arxiv.org/abs/2502.05244): ETH course notes by Andreas Krause and Jonas Hübotter
- [DINO-WM](https://arxiv.org/abs/2411.04983): the paper I based my model on
- [deebot-client](https://github.com/DeebotUniverse/client.py): to drive the vacuum from Python
