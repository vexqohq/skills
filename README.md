# Vexqo skills

Research a product niche, find creator outliers and turn the evidence into original demos and Reels. Eleven skills include the supporting scripts, writing checks and visual references.

## Install

```sh
npx skills add vexqohq/skills
```

Choose the skills and agent in the installer. To install every skill for Codex in the current project:

```sh
npx skills add vexqohq/skills --agent codex --skill '*' --copy -y
```

Installing skills adds instructions and local helpers. Connect Vexqo separately for live research; it does not provision an API key or a paid account.

For Claude Code, the repository is also a plugin marketplace:

```text
/plugin install vexqo-research --marketplace vexqohq/skills
```

This loads the skills and the remote MCP declaration. Connect the server through Claude's normal sign-in flow. The repository is directly installable; it is not an approved listing in the Claude or OpenAI directories.

## Choose a workflow

| Skill | What it does |
| --- | --- |
| get-started | Connect, select an account and choose a scope and credit budget. |
| go-viral | Research a niche and turn observed patterns into original product demos. |
| instagram-outlier-finder | Rank a chosen creator sample, reuse saved research and find unusual engagement. |
| vexqo-reels | Develop scripts, recording cues, animation, thumbnails, captions and a practical viewer resource. |
| dna-extractor | Measure selected writing samples and build a reusable voice profile. |
| anti-slop | Review a draft against that profile and run the supplied lint loop. |
| product-research | Extract a Shopify product or compare bounded product and seller evidence. |
| research-visualization | Display saved evidence in cards, tables, charts or a Meta creative gallery. |
| competitor-ad-research | Compare public Meta ad creatives and offers. |
| ebay-listing-comparison | Compare current listings, prices, condition and known shipping. |
| social-post-research | Inspect known public posts and profiles while preserving coverage limits. |

Start with: “Use go-viral to research my product niche. Ask for the audience, creator references and budget before collecting.” For saved evidence: “Use vexqo-reels to turn this finding into a script, demo, thumbnail and caption.”

The skills ask for the product, audience, niche or creator handles, useful creative references and chosen writing samples when missing. They preserve sample limits, source links, dates, units and unknown values. No personal voice profile or writing corpus is bundled.

## Connect and run

The remote MCP server is `https://api.vexqo.dev/mcp`. Follow the [connection guide](https://docs.vexqo.dev/ai-agents). Sign in through the host's connector flow; never paste credentials into chat. Choose an account and a collection budget. Source tools consume existing credits. Account reads and rendering are free. The plugin cannot buy products or credits, manage billing or publish social content.

Python 3 is required for measurement, lint and offline ranking helpers. Run helpers from their skill directory so their relative references resolve. Video rendering requires production tools in the host; a script or plan is not a finished video. Image references are examples from saved research, not a fresh API lookup or a promise of virality.

Check the connected server's actual tool inventory. `render_research`, `get_shopify_product` and `research_product` require the 1.2.0 API deployment; the skill bundle can be installed before that rollout finishes. If a tool is absent, use saved evidence or report the missing capability. MCP Apps need a compatible graphical host; otherwise use a table or saved HTML.

For Duskbot, add the MCP URL under Plugins → MCP servers. Its current GitHub skill importer skips nested scripts and references. Keep the complete repository in the bot's project and ask it to read the chosen `skills/<name>/SKILL.md` and relative files when using these helpers. Full-folder import and inline widgets need host verification.

## License and support

MIT for Vexqo-authored material. The dna-extractor and anti-slop folders retain Machina's MIT licenses; see THIRD_PARTY_NOTICES.md. This license covers the bundle, not rights to collected third-party content or access to the hosted service.

[Website](https://vexqo.dev) · [Documentation](https://docs.vexqo.dev) · [Privacy](https://vexqo.dev/privacy/) · [Terms](https://vexqo.dev/terms/) · Support: hello@vexqo.dev
