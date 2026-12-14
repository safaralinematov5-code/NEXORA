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

The bot in `bot/` answers text messages using a local Ollama model and makes a looping GIF from each Telegram photo or image document. It displays Telegram's typing status while generating an answer and keeps a short conversation history per chat. The assistant is transparent that it is a bot; it does not send messages from or claim to be the owner's personal Telegram account. In groups it only answers when mentioned or replied to. For GIF delivery to an additional channel, set the optional `TELEGRAM_TARGET_CHAT_ID` and add the bot to that chat with permission to post.

### Run the AI bot

1. Install [Ollama](https://ollama.com/) on the computer that will host the bot, then download a model: `ollama pull qwen2.5:3b`.
2. Leave Ollama running locally. Its default API endpoint is `http://127.0.0.1:11434`; do not expose it to the public internet.
3. Install Python 3.10+ and run `python -m pip install -r bot/requirements.txt`.
4. Set `TELEGRAM_BOT_TOKEN` in your shell (never paste it into source code). Optionally set `BOT_OWNER_USERNAME=@nematov_tj_001`, `OLLAMA_MODEL=qwen2.5:3b`, and `BOT_STYLE` to customize the assistant's tone.
5. Start the bot with `python -m bot.bot`. Keep both the computer and bot process running for it to respond.

The GitHub Actions workflow runs tests only. A GitHub-hosted runner cannot access Ollama on your private computer, and a short-lived Actions job is not a suitable always-on bot host.
