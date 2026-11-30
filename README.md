# Vall de Sequer

A demo Shopify storefront I built from scratch for a fictional family winery in Utiel-Requena (Valencia). It exists to show how I build on Shopify: custom sections and blocks on Online Store 2.0, native JavaScript with Web Components, metafield-driven content, a multi-language setup, and a small migration toolkit.

The base is Shopify's Horizon theme. Everything listed under "What I built" below is my own work on top of it. I am not claiming the stock Horizon code as mine.

## Live preview

- Store: https://vall-de-sequer-aktbgvf8.myshopify.com (development store, password protected)
- Storefront password: available on request

This is an unpublished development store, so it is not public. Message me for the preview password.

## Stack

- Shopify Online Store 2.0, Horizon base theme
- Liquid, HTML, CSS, native JavaScript
- Web Components for behaviour, no frameworks, no jQuery
- Metafields and metaobjects for structured content
- Multi-language theme (50+ locales shipped by the base, content authored in Spanish)

## What I built

### Custom sections

- `sections/caja-a-medida.liquid` — build-your-own-box flow for mixed wine cases.
- `sections/product-hotspots.liquid` — interactive hotspots over an image, each opening product detail.
- `sections/layered-slideshow.liquid` — parallax layered slideshow with a matching `assets/layered-slideshow.js` Web Component.
- `sections/media-with-content.liquid` — flexible media and copy layout used across pages.
- `sections/hero.liquid`, `sections/marquee.liquid` — brand hero and ticker.

### Custom blocks

- `blocks/ficha-vino.liquid` — wine spec sheet read from the `vino` metafield namespace. Rows render only when their metafield is present, so the same block adapts per product with no template changes.
- `blocks/review.liquid`, `blocks/disclosures.liquid` — review and disclosure blocks.

### Custom JavaScript (native, no framework)

- `assets/comparison-slider.js`, `assets/fly-to-cart.js`, `assets/drag-zoom-wrapper.js`, `assets/layered-slideshow.js`.

All behaviour is built as Web Components with `customElements.define`. Colours, type, spacing and motion come from CSS custom properties rather than hard-coded values.

## Migration toolkit

`migration/` holds the kind of tooling I use when moving a store to Shopify from another platform. It is self-contained and carries no credentials.

- `migration/redirects/` — generates a Shopify-ready 301 redirect import CSV from a source URL export, with normalization, dedup and same-target filtering. Run it against the included sample and see the output format.
- `migration/catalog/` — a documented GraphQL Admin API flow (`stagedUploadsCreate` plus `bulkOperationRunMutation` with `productSet`) for importing a catalogue in bulk, with a runner that reads the token from the environment and never from the code.

See `migration/README.md` for how to run each part.

## How I work with AI

I use an AI coding agent every day, but the architecture is mine and the agent executes. The context lives in the repository, not in my head: a rules file per project, a spec before code on anything non-trivial, and reusable skills. I never ship what the agent generates without checking it. QA runs on a copy of the theme, I verify files by checksum before and after, review in the browser with Playwright on mobile and desktop, and check accessibility and performance with Lighthouse against the acceptance criteria. Nothing reaches a published theme without review.

## Notes

- Built as a personal demo. The winery is fictional and the content is placeholder.
- The base Horizon theme is Shopify's. My contribution is the custom sections, blocks, behaviour and the migration toolkit.
