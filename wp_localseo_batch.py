#!/usr/bin/env python3
"""
wp_localseo_batch.py - WordPress Local SEO Batch Page & Schema Generator
Outputs standard WXR XML (draft mode) and Google Rich Results-valid JSON-LD.
Zero plugins required. Zero hosting lock-in. Single-file CLI strictly <= 300 lines.
"""
import argparse, json, os, re, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path
import xml.sax.saxutils as saxutils

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from shared_infra.llm_client import LLMClient
except Exception:
    LLMClient = None

NICHE_MAP = {
    "plumb": {"type": "Plumber", "slug": "emergency-plumbing"},
    "roof": {"type": "RoofingContractor", "slug": "roof-repair"},
    "dentist": {"type": "Dentist", "slug": "cosmetic-dentist"},
    "electric": {"type": "Electrician", "slug": "electrician"},
    "hvac": {"type": "HVACBusiness", "slug": "hvac-repair"},
}

def detect_schema_type(niche: str) -> str:
    n = niche.lower()
    for k, v in NICHE_MAP.items():
        if k in n: return v["type"]
    return "LocalBusiness"

def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def build_schema(niche: str, city: str, state: str, brand: str, phone: str, domain: str, slug: str) -> dict:
    stype = detect_schema_type(niche)
    page_url = f"{domain.rstrip('/')}/{slug}/"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": stype, "@id": f"{page_url}#{stype.lower()}",
                "name": f"{brand} - {niche} in {city}, {state}", "url": page_url,
                "telephone": phone, "priceRange": "$$",
                "areaServed": {"@type": "City", "name": city, "containedInPlace": {"@type": "State", "name": state}},
                "address": {"@type": "PostalAddress", "addressLocality": city, "addressRegion": state, "addressCountry": "US"},
                "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59"}]
            },
            {
                "@type": "FAQPage", "@id": f"{page_url}#faq",
                "mainEntity": [
                    {"@type": "Question", "name": f"How quickly can a {niche} technician arrive in {city}?", "acceptedAnswer": {"@type": "Answer", "text": f"Our local {city} response team is dispatched immediately, typically arriving within 45 to 60 minutes for urgent calls."}},
                    {"@type": "Question", "name": f"Are {brand} technicians licensed and insured in {state}?", "acceptedAnswer": {"@type": "Answer", "text": f"Yes. All technicians serving {city} are fully certified, bonded, and carry full liability coverage in {state}."}},
                    {"@type": "Question", "name": f"Do you provide upfront pricing for {niche} in {city}?", "acceptedAnswer": {"@type": "Answer", "text": f"Yes, we provide transparent written estimates before any work begins in {city}. No surprise trip fees or hidden surcharges."}}
                ]
            }
        ]
    }

def generate_local_copy(niche: str, city: str, state: str, brand: str, desc: str, llm_client: any) -> str:
    if llm_client and not getattr(llm_client, "is_mock", True):
        prompt = f"Write a 2-sentence localized introduction for {brand} providing {niche} in {city}, {state}. High trust, no hype."
        try:
            import asyncio
            return asyncio.run(llm_client.generate_text(prompt)).strip()
        except Exception:
            pass
    return f"{desc} Dedicated local dispatch for homeowners and commercial facilities across {city}, {state}."

def build_gutenberg_content(niche: str, city: str, state: str, brand: str, phone: str,
                            desc: str, all_cities: list[str], current_idx: int, domain: str, llm_client: any) -> str:
    siblings = [c for i, c in enumerate(all_cities) if i != current_idx]
    slug = f"{slugify(niche)}-{slugify(city)}"
    schema_data = build_schema(niche, city, state, brand, phone, domain, slug)
    json_ld_str = json.dumps(schema_data, indent=2)
    intro_copy = generate_local_copy(niche, city, state, brand, desc, llm_client)

    links_html = "".join(f'<li><a href="{domain.rstrip("/")}/{slugify(niche)}-{slugify(c)}/">{niche} in {c}, {state}</a></li>\n' for c in siblings)

    return f"""<!-- wp:group {{"style":{{"spacing":{{"padding":{{"top":"48px","bottom":"48px"}}}}}},"layout":{{"type":"constrained"}}}} -->
<div class="wp-block-group" style="padding-top:48px;padding-bottom:48px">
<!-- wp:heading {{"level":1,"textAlign":"center"}} -->
<h1 class="wp-block-heading has-text-align-center">{niche} in {city}, {state}</h1>
<!-- /wp:heading -->
<!-- wp:paragraph {{"align":"center","fontSize":"medium"}} -->
<p class="has-text-align-center has-medium-font-size">{intro_copy}</p>
<!-- /wp:paragraph -->
<!-- wp:buttons {{"layout":{{"type":"flex","justifyContent":"center"}}}} -->
<div class="wp-block-buttons"><!-- wp:button {{"backgroundColor":"primary"}} -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button has-primary-background-color has-background" href="tel:{phone}">Direct Line: {phone}</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->

<!-- wp:columns -->
<div class="wp-block-columns">
<!-- wp:column -->
<div class="wp-block-column"><!-- wp:heading {{"level":3}} --><h3 class="wp-block-heading">24/7 Rapid Response</h3><!-- /wp:heading --><p>Fast local arrival times throughout {city} and adjacent neighborhoods.</p></div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column"><!-- wp:heading {{"level":3}} --><h3 class="wp-block-heading">Certified &amp; Insured</h3><!-- /wp:heading --><p>Fully licensed {state} specialists with rigorous background screening.</p></div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column"><!-- wp:heading {{"level":3}} --><h3 class="wp-block-heading">Transparent Pricing</h3><!-- /wp:heading --><p>Upfront itemized quotes before any work begins. No hidden overtime fees.</p></div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->

<!-- wp:heading {{"level":2}} -->
<h2 class="wp-block-heading">Comprehensive {niche} Solutions in {city}</h2>
<!-- /wp:heading -->
<!-- wp:list -->
<ul class="wp-block-list">
<li>Emergency diagnosis, immediate repairs, and preventative maintenance in {city}.</li>
<li>High-efficiency hardware replacements backed by manufacturer warranty.</li>
<li>Code compliance inspections and safety audits for {city} properties.</li>
</ul>
<!-- /wp:list -->

<!-- wp:heading {{"level":2}} -->
<h2 class="wp-block-heading">Frequently Asked Questions</h2>
<!-- /wp:heading -->
<!-- wp:heading {{"level":3}} --><h3 class="wp-block-heading">How fast can technicians reach my address in {city}?</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Our {city} field technicians typically reach service calls in 45-60 minutes.</p><!-- /wp:paragraph -->
<!-- wp:heading {{"level":3}} --><h3 class="wp-block-heading">Do you handle commercial and residential properties?</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Yes, {brand} serves residential homes, rental complexes, and commercial facilities in {city}, {state}.</p><!-- /wp:paragraph -->

<!-- wp:group {{"style":{{"spacing":{{"padding":{{"top":"32px","bottom":"32px"}}}}}},"backgroundColor":"light","layout":{{"type":"constrained"}}}} -->
<div class="wp-block-group has-light-background-color has-background" style="padding-top:32px;padding-bottom:32px">
<!-- wp:heading {{"level":2}} -->
<h2 class="wp-block-heading">Other Areas We Serve in {state}</h2>
<!-- /wp:heading -->
<!-- wp:list -->
<ul class="wp-block-list">
{links_html}</ul>
<!-- /wp:list -->
</div>
<!-- /wp:group -->

<!-- wp:html -->
<script type="application/ld+json">
{json_ld_str}
</script>
<!-- /wp:html -->
"""

def generate_wxr(pages: list[dict], domain: str) -> str:
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    pub_date = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    items_xml = []

    for i, p in enumerate(pages, start=101):
        clean_content = p["content"].replace("]]>", "]]]]><![CDATA[>")
        items_xml.append(f"""    <item>
        <title>{saxutils.escape(p['title'])}</title>
        <link>{domain.rstrip('/')}/{p['slug']}/</link>
        <pubDate>{pub_date}</pubDate>
        <dc:creator><![CDATA[admin]]></dc:creator>
        <guid isPermaLink="false">{domain.rstrip('/')}/?page_id={i}</guid>
        <description></description>
        <content:encoded><![CDATA[{clean_content}]]></content:encoded>
        <excerpt:encoded><![CDATA[]]></excerpt:encoded>
        <wp:post_id>{i}</wp:post_id>
        <wp:post_date>{now_utc}</wp:post_date>
        <wp:post_date_gmt>{now_utc}</wp:post_date_gmt>
        <wp:comment_status>closed</wp:comment_status>
        <wp:ping_status>closed</wp:ping_status>
        <wp:post_name>{p['slug']}</wp:post_name>
        <wp:status>draft</wp:status>
        <wp:post_parent>0</wp:post_parent>
        <wp:menu_order>0</wp:menu_order>
        <wp:post_type>page</wp:post_type>
        <wp:post_password></wp:post_password>
        <wp:is_sticky>0</wp:is_sticky>
    </item>""")

    joined_items = "\n".join(items_xml)
    return f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0"
    xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
    xmlns:content="http://purl.org/rss/1.0/modules/content/"
    xmlns:wfw="http://wellformedweb.org/CommentAPI/"
    xmlns:dc="http://purl.org/dc/elements/1.1/"
    xmlns:wp="http://wordpress.org/export/1.2/"
>
<channel>
    <title>WP LocalSEO Generated Batch</title>
    <link>{domain}</link>
    <description>Clean Native Gutenberg Pages with LocalBusiness Schema</description>
    <pubDate>{pub_date}</pubDate>
    <language>en-US</language>
    <wp:wxr_version>1.2</wp:wxr_version>
    <wp:base_site_url>{domain}</wp:base_site_url>
    <wp:base_blog_url>{domain}</wp:base_blog_url>
{joined_items}
</channel>
</rss>
"""

def generate_batch(niche: str, cities: list[str], brand: str, phone: str, state: str,
                   desc: str, domain: str, out_xml: Path = None, out_zip: Path = None, api_key: str = None) -> dict:
    llm_client = LLMClient(api_key=api_key) if LLMClient and api_key else None
    pages, schemas = [], {}

    for idx, city in enumerate(cities):
        slug = f"{slugify(niche)}-{slugify(city)}"
        title = f"{niche} in {city}, {state}"
        content = build_gutenberg_content(niche, city, state, brand, phone, desc, cities, idx, domain, llm_client)
        pages.append({"title": title, "slug": slug, "content": content, "city": city})
        schemas[city] = build_schema(niche, city, state, brand, phone, domain, slug)

    wxr_content = generate_wxr(pages, domain)
    if out_xml:
        out_xml.parent.mkdir(parents=True, exist_ok=True)
        out_xml.write_text(wxr_content, encoding="utf-8")

    if out_zip:
        out_zip.parent.mkdir(parents=True, exist_ok=True)
        instr = f"Import into WP via Tools -> Import -> WordPress. Upload 'local_seo_pages.xml'. All pages imported as Draft."
        with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("local_seo_pages.xml", wxr_content.encode("utf-8"))
            z.writestr("IMPORT_INSTRUCTIONS.txt", instr.encode("utf-8"))
            for city, sch in schemas.items():
                z.writestr(f"schemas/{slugify(niche)}_{slugify(city)}_schema.json", json.dumps(sch, indent=2).encode("utf-8"))

    return {"pages": len(pages), "xml_path": str(out_xml) if out_xml else None,
            "zip_path": str(out_zip) if out_zip else None, "wxr_bytes": len(wxr_content.encode("utf-8"))}

def main():
    parser = argparse.ArgumentParser(description="WP LocalSEO Batch Generator (BYOK 1clickwebsite.ai Alternative)")
    parser.add_argument("--niche", required=True, help="Service niche (e.g. 'Emergency Plumbing')")
    parser.add_argument("--cities", required=True, help="Comma-separated city list (e.g. 'Austin,Round Rock')")
    parser.add_argument("--brand", default="Local Service Pros", help="Business Brand Name")
    parser.add_argument("--phone", default="(555) 019-2834", help="Contact Phone Number")
    parser.add_argument("--state", default="TX", help="2-letter State code")
    parser.add_argument("--desc", default="Fast, professional, licensed local contractor services.", help="Description")
    parser.add_argument("--domain", default="https://example.com", help="Target WordPress Domain URL")
    parser.add_argument("--output-xml", default="local_seo_pages.xml", help="Output WXR XML file path")
    parser.add_argument("--output-zip", help="Optional output ZIP file path containing XML + Schemas")
    parser.add_argument("--api-key", help="Optional OpenAI/BYOK API key for dynamic AI de-templatization")
    args = parser.parse_args()

    city_list = [c.strip() for c in args.cities.split(",") if c.strip()]
    if not city_list:
        print("[!] Error: At least one city must be provided.")
        sys.exit(1)

    out_xml = Path(args.output_xml) if args.output_xml else None
    out_zip = Path(args.output_zip) if args.output_zip else None

    res = generate_batch(args.niche, city_list, args.brand, args.phone, args.state,
                         args.desc, args.domain, out_xml=out_xml, out_zip=out_zip, api_key=args.api_key)
    print(f"[✓] Generated {res['pages']} pages in WXR draft XML ({res['wxr_bytes']} bytes).")
    if res['xml_path']: print(f"[✓] Saved WXR XML to: {res['xml_path']}")
    if res['zip_path']: print(f"[✓] Saved ZIP package to: {res['zip_path']}")

if __name__ == "__main__":
    main()
