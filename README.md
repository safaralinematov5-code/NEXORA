# NEXORA

NEXORA is a static, serverless community demo for GitHub Pages. It includes a language-first sign-in flow, profile lookup, local coin packages, auction bidding, admin controls, an activity log, and JSON import/export.

## Run locally

Open `index.html` in a browser or serve this directory with any static web server.

## Deploy

The workflow in `.github/workflows/deploy.yml` validates HTML structure and JSON syntax on every push to `main`, publishes the site to the `gh-pages` branch, and deploys it to GitHub Pages.

## Demo credentials and safety

The preloaded root admin demo account uses ID `8969194995` and phone `991162257`. Choose a language, select **Log in**, enter those details, and leave the nickname blank or use `@root`.

This is a browser-only prototype: profiles, permissions, coin balances, and audit history live in editable localStorage and are not shared across browsers. Admin controls are not secure authorization, and package claims/bids do not process payments. Card numbers are only formatted and checked in the browser; they are never saved or included in exports. Do not enter real payment or personal information.
