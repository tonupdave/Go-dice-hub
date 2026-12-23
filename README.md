# GO Dice Hub for GitHub Pages

Static iPhone web dashboard plus scheduled Python collection. **No Cloudflare, server, database, tokens, or Node.js needed.** Source parsing is best-effort and links are not verified in-game.

## Publish
1. Create a **public** GitHub repository named `go-dice-hub` (GitHub Free Pages supports public repositories).
2. Upload **all contents** of this ZIP to the repository root, keeping `.github/workflows/update-and-deploy.yml` in place. GitHub's web uploader may hide dotfiles depending on your operating system; verify the workflow appears in the repository.
3. In **Settings > Pages > Build and deployment**, choose **GitHub Actions** as the source.
4. Open **Actions > Collect rewards and deploy Pages > Run workflow**. Wait for the green check.
5. In **Settings > Pages**, open the published URL, normally `https://USERNAME.github.io/go-dice-hub/`.
6. On iPhone Safari, open that URL and choose Share > Add to Home Screen.

## How it works
- `.github/workflows/update-and-deploy.yml` runs on pushes, manual dispatch, and every 3 hours at minute 17 UTC.
- `scripts/collect.py` fetches five public reward-list pages, extracts direct `https://mply.io/` URLs, merges duplicates, and writes `site/data/rewards.json`.
- Pages publishes the `site/` folder directly from the workflow artifact. **No commits are made to the repository** during scheduled updates.
- Each run starts with the checked-in JSON file, so previous runs are not retained unless you add persistent storage. A failed source won't stop the other sources. Claim tracking is saved only in the browser.

## Limitations
- Scheduled GitHub Actions jobs may be delayed or disabled after prolonged repository inactivity.
- Sites may change HTML, block bots, or publish links via scripts; zero links is possible. This project does not bypass anti-bot measures.
- Reward amounts are heuristic, not verified. Links are labeled unverified; they may be expired or already claimed.
- A scheduled run redeploys the site; it does not push JSON back to GitHub. For persistent cross-run deduplication/history, add a GitHub artifact cache or committed state later.
- Use a public repo for free GitHub Pages. Do not store private information or secrets in `site/`.

## Test locally
Run `python -m unittest discover -s tests -v`, then `python scripts/collect.py` and open `site/index.html` using a local HTTP server (`python -m http.server 8000 -d site`).
