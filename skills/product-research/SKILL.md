---
name: product-research
description: Extract a public Shopify product or research its Meta ads and possible sellers, then compare returned product evidence. Use for a known product URL and a specific product or competitor question.
---

Start with the product URL and the user's question. For prices, variants or availability use get_shopify_product. For related ads and sellers use research_product with a bounded limit and country. The latter is a separately priced workflow. Check get_account for the current costs and agree a budget before collecting.

Keep the source product, its store's ads, other sellers and possible matches in separate groups. A possible match needs inspection before being called the same product. Keep currency, variant, shipping, availability and collection time visible. Match confidence and ad duration do not prove sales or profitability.

Use research-visualization to compare fetched results, and competitor-ad-research for returned Meta creatives. Reuse supplied results for a new view or content draft. Missing values stay unknown. Keep synthetic demo data labeled. Do not visit admin APIs, infer inventory from unavailability, buy products or publish claims on the user's behalf.

For experimental US TikTok Shop use search_tiktok_shop_products and get_tiktok_shop_product only if listed. Search returns a bounded preview and no pagination. Use a returned full product URL for details. Keep options and the selected price together and disclose partial coverage. Stop on source restrictions. These tools do not provide full catalogs or checkout.
