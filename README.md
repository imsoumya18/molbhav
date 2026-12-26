# MolBhav

A voice agent that asks local shops for quotes and bargains for you, in Telugu, Hindi, Bengali and English.

Built for the Sarvam Year-End Hackathon, in the **Stop Procrastinating** track.

> Work in progress. The build started on 26 December 2026.

## The problem

Many local services in India still run on phone calls. If you have moved to a city whose language you don't speak, getting a fair price for an AC repair is hard, so you keep putting it off.

## The plan

1. You say what you need, when, and the most you'll pay.
2. Each shopkeeper opens a link and talks to the agent in their own language.
3. You watch the conversation with an English translation, then compare the quotes.

The agent says it is an AI at the start of every call. The spending limit is enforced in code, not only in the prompt.

## Setup

Needs Python 3.10 or newer.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your Sarvam API key
```
