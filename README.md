# NEXORA

NEXORA is a static, serverless community demo for GitHub Pages. It includes a language-first sign-in flow, profile lookup, local coin packages, auction bidding, admin controls, an activity log, and JSON import/export.

## Run locally

Open `index.html` in a browser or serve this directory with any static web server.

## Deploy

The workflow in `.github/workflows/deploy.yml` validates HTML structure and JSON syntax on every push to `main`, publishes the site to the `gh-pages` branch, and deploys it to GitHub Pages.

## Demo credentials and safety

The preloaded root admin demo account uses ID `8969194995` and phone `991162257`. Choose a language, select **Log in**, enter those details, and leave the nickname blank or use `@root`.

This is a browser-only prototype: profiles, permissions, coin balances, and audit history live in editable localStorage and are not shared across browsers. Admin controls are not secure authorization, and package claims/bids do not process payments. Card numbers are only formatted and checked in the browser; they are never saved or included in exports. Do not enter real payment or personal information.

## Telegram AI + GIF bot

The bot in `bot/` answers text messages using Gemini when `GEMINI_API_KEY` is configured, or falls back to a local Ollama model. It also makes a looping GIF from each Telegram photo or image document. It displays Telegram's typing status while generating an answer and keeps a short conversation history per chat. The assistant is transparent that it is a bot; it does not send messages from or claim to be the owner's personal Telegram account. In groups it only answers when mentioned or replied to. Text sent to Gemini is processed by Google's AI service; do not send passwords or sensitive information. For GIF delivery to an additional channel, set the optional `TELEGRAM_TARGET_CHAT_ID` and add the bot to that chat with permission to post.

### Run the AI bot

### Run from GitHub Actions

Add repository secrets named `TELEGRAM_BOT_TOKEN` and `GEMINI_API_KEY` under **Settings → Secrets and variables → Actions**. In **Actions → Test NEXORA Telegram GIF bot → Run workflow**, select a run time and start it. The bot will poll Telegram while that Actions job is active, for up to 60 minutes.

### Try free Render hosting

1. Sign in to Render and choose **New → Blueprint**; connect the NEXORA GitHub repository and select `render.yaml`.
2. When prompted, enter `TELEGRAM_BOT_TOKEN` and `GEMINI_API_KEY` as secret environment values, then deploy the `nexora-telegram-bot` service.
3. Wait for the service health check to pass, then open `@Smocoinebot` and send `/start`.

The Render free web service uses Telegram webhooks and may sleep when idle. Messages can be delayed or missed while it wakes, so this is a trial rather than guaranteed 24/7 hosting. For reliable always-on replies, use a paid always-on service. Do not start the GitHub Actions polling workflow at the same time as Render; Telegram cannot use polling and a webhook simultaneously for the same bot.

### Run locally without a Gemini key

Install [Ollama](https://ollama.com/), run `ollama pull qwen2.5:3b`, then install dependencies with `python -m pip install -r bot/requirements.txt`. Set `TELEGRAM_BOT_TOKEN` in your shell and run `python -m bot.bot`; leave Ollama and the bot process running. The GitHub Actions runner is temporary and does not provide an always-on bot service.
