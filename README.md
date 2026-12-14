# NEXORA

NEXORA is a static, serverless community demo for GitHub Pages. It includes a language-first sign-in flow, profile lookup, local coin packages, auction bidding, admin controls, an activity log, and JSON import/export.

## Run locally

Open `index.html` in a browser or serve this directory with any static web server.

## Deploy

The workflow in `.github/workflows/deploy.yml` validates HTML structure and JSON syntax on every push to `main`, publishes the site to the `gh-pages` branch, and deploys it to GitHub Pages.

## Demo credentials and safety

The preloaded root admin demo account uses ID `8969194995` and phone `991162257`. Choose a language, select **Log in**, enter those details, and leave the nickname blank or use `@root`.

This is a browser-only prototype: profiles, permissions, coin balances, and audit history live in editable localStorage and are not shared across browsers. Admin controls are not secure authorization, and package claims/bids do not process payments. Card numbers are only formatted and checked in the browser; they are never saved or included in exports. Do not enter real payment or personal information.

## Telegram GIF bot

The optional bot in `bot/` makes a looping GIF from each Telegram photo or image document. It reads the sender's Telegram ID, first name, and username automatically, then sends the GIF back with that information in the caption. To also send GIFs to a channel or group, set the optional `TELEGRAM_TARGET_CHAT_ID` and add the bot to that chat with permission to post.

### Run locally

1. Create a Telegram bot with BotFather and copy its token.
2. Install Python 3.10+ and run `python -m pip install -r bot/requirements.txt`.
3. Set `TELEGRAM_BOT_TOKEN` in your shell (never paste it into source code), then run `python -m bot.bot`.

### Run from GitHub Actions

Add the repository secret `TELEGRAM_BOT_TOKEN`; optionally add `TELEGRAM_TARGET_CHAT_ID`. In **Actions → Run NEXORA Telegram GIF bot → Run workflow**, select a run time. The workflow polls Telegram only while that job is active (up to 60 minutes), so use a continuously running host for a production bot. The workflow does not place the bot token in logs or source files.
