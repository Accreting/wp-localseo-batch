# WP LocalSEO: WordPress Batch Local Landing Page & Schema Generator

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://python.org)
[![WordPress WXR 1.2](https://img.shields.io/badge/WordPress-WXR%201.2-21759b.svg)](https://wordpress.org)
[![Schema.org Valid](https://img.shields.io/badge/Schema.org-Google%20Rich%20Results%20Valid-green.svg)](https://schema.org)

> **BYOK Alternative to 1clickwebsite.ai & 10Web**  
> Generate 20–50 localized service landing pages with Google-validated LocalBusiness and FAQPage Schema.  
> **Zero hosting lock-in. Zero plugin bloat. Pure standard WordPress WXR XML.**

---

## 🎬 15-Second Quick Demo

![WP LocalSEO 15-second batch generation and WordPress import demo](demo.gif)

---

## 💡 The Problem with Existing AI Builders

If you run local SEO campaigns or build websites for service contractors (plumbers, roofers, dentists, electricians):

1. **The Hosting Trap**: Platforms like 1clickwebsite.ai (~$14K MRR) and 10Web offer automated city page generation, but force you onto their proprietary cloud hosting with recurring monthly per-site fees ($19–$49/mo). If your client is already on Hostinger, Cloudways, SiteGround, or a custom VPS, migrating their site is a non-starter.
2. **The Plugin Overhead**: Traditional WordPress page generator plugins often cost $70–$199/year, clutter MySQL with proprietary shortcodes, and break during major WordPress updates.
3. **The Doorway Penalty**: Generating thin duplicate pages with no internal navigation triggers Google doorway page and thin content filters.

### The WP LocalSEO Architecture

- **Zero Hosting Lock-in**: Decouples generation from hosting. Outputs standard WordPress eXtended RSS (WXR 1.2) XML (`local_seo_pages.xml`).
- **Zero Plugin Overhead**: Generates 100% native WordPress core Gutenberg blocks (`wp:group`, `wp:heading`, `wp:columns`, `wp:buttons`, `wp:list`, `wp:html`).
- **Production Safety**: All pages are flagged with `<wp:status>draft</wp:status>`. They sit safely in Draft mode and never touch or overwrite live pages.
- **Anti-Doorway Mesh Interlinking**: Automatically links sibling service areas together to build an authoritative regional cluster.
- **Google Rich Results Validated**: Injects dual-graph Schema.org JSON-LD (`LocalBusiness` subtype + `FAQPage`) passing official Google Structured Data validation with 0 errors and 0 warnings.
- **Lightweight Single-File CLI**: Standard Python under 300 lines with zero mandatory pip dependencies.

---

## 🚀 Quick Start

### 1. Requirements
- Python 3.10+ (Standard library only; zero external pip packages needed for core generation).

### 2. Generate Standard WXR XML & LocalBusiness Schema

```bash
python wp_localseo_batch.py \
  --niche "Emergency Plumbing" \
  --cities "Austin,Round Rock,Cedar Park,Pflugerville,Georgetown" \
  --brand "Austin Rapid Rooter & Plumbing" \
  --phone "(512) 890-2341" \
  --state "TX" \
  --desc "24/7 licensed emergency plumbing, drain cleaning, and water heater repair." \
  --domain "https://austinrapidplumbing.com" \
  --output-xml "local_seo_pages.xml"
```

### 3. Import Into WordPress (30 Seconds)

1. Open WordPress Admin: `Tools -> Import -> WordPress` (install the official one-click importer if prompted).
2. Upload the generated `local_seo_pages.xml`.
3. Assign the author to your admin user and submit.
4. Go to `Pages -> All Pages`: Your city pages are safely sitting in **Draft** mode, complete with typography, direct call button, value props, inter-city mesh links, and embedded JSON-LD schema!

---

## 🛠️ CLI Options Reference

| Flag | Required | Default | Description |
| :--- | :---: | :--- | :--- |
| `--niche` | **Yes** | - | Primary trade/service (e.g., `Emergency Plumbing`, `Roof Repair`, `Cosmetic Dentist`) |
| `--cities` | **Yes** | - | Comma-separated list of target cities |
| `--brand` | No | `Local Service Pros` | Business brand name |
| `--phone` | No | `(555) 019-2834` | Contact telephone number formatted for `tel:` links |
| `--state` | No | `TX` | 2-letter state code for geographical context |
| `--desc` | No | `Fast, professional...` | Core service description line |
| `--domain` | No | `https://example.com` | Base site domain for internal canonical links and IDs |
| `--output-xml`| No | `local_seo_pages.xml`| Direct WXR XML output path |
| `--output-zip`| No | - | Optional ZIP bundle containing XML, schemas, and instructions |
| `--api-key` | No | - | Optional OpenAI API key for dynamic localized AI copy |

---

## 💎 Pro License & Web Portal

For digital agencies and developers scaling multi-location campaigns, the Pro License provides:
- Unlimited batch generation (5 to 100+ cities per run)
- Pre-built multi-niche templates (Roofing, Plumbing, Dental, HVAC, Electrician)
- BYOK OpenAI / Claude integration for dynamic local hooks
- Standalone Schema.org JSON directory export
- 14-day money-back guarantee

👉 **Get Pro License ($9.90 One-time purchase — Pro License v1.x)**: [wp.tiangoutong.com](https://wp.tiangoutong.com)

---

## 📄 License
MIT License. Created by [Tiangoutong Studio](https://wp.tiangoutong.com).
