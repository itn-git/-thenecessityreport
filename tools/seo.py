#!/usr/bin/env python3
"""Adds AI-search and SEO plumbing to the static site. Safe to re-run.
Run from the repo root:  python3 tools/seo.py
It does NOT change the noindex setting; tools/launch.py does that at launch."""
import re, json, html, pathlib

BASE = "https://thenecessityreport.com.au"
DATE = "2026-11-27"
PUB = pathlib.Path("public")
ITN = "https://itsinthenumbers.net"
ORG = {"@type": "ProfessionalService", "@id": ITN + "/#organization", "name": "It's in the Numbers", "url": ITN + "/"}
PERSON_REF = {"@type": "Person", "@id": ITN + "/about/#david-bay", "name": "David Bay", "url": ITN + "/about/"}
SITE_ID = BASE + "/#website"
SERVICE_ID = BASE + "/#service"
IMG = BASE + "/share.png"
TALLY = "https://tally.so/r/1AdrrQ"

RELATED = {
 'do-i-need-a-business-valuation': ['how-is-a-business-valued-in-a-divorce','business-valuation-cost','agreed-business-value','sole-trader-business-valuation'],
 'business-valuation-cost': ['how-long-does-a-business-valuation-take','can-our-accountant-value-the-business','do-i-need-a-business-valuation'],
 'business-worth-nothing': ['ex-wont-share-business-accounts','business-records-for-property-settlement','do-i-need-a-business-valuation'],
 'can-our-accountant-value-the-business': ['agreed-business-value','business-valuation-cost','do-i-need-a-business-valuation'],
 'agreed-business-value': ['can-our-accountant-value-the-business','business-worth-nothing','do-i-need-a-business-valuation'],
 'sole-trader-business-valuation': ['do-i-need-a-business-valuation','business-valuation-cost','business-records-for-property-settlement'],
 'business-records-for-property-settlement': ['ex-wont-share-business-accounts','how-long-does-a-business-valuation-take','do-i-need-a-business-valuation'],
 'ex-wont-share-business-accounts': ['business-records-for-property-settlement','business-worth-nothing','is-my-ex-entitled-to-my-business'],
 'how-long-does-a-business-valuation-take': ['business-valuation-cost','business-records-for-property-settlement','do-i-need-a-business-valuation'],
 'is-my-ex-entitled-to-my-business': ['do-i-need-a-business-valuation','business-worth-nothing','agreed-business-value'],
 'business-held-in-a-family-trust': ['business-records-for-property-settlement','is-my-ex-entitled-to-my-business','business-worth-nothing'],
 'mediation-or-court-valuation': ['agreed-business-value','business-valuation-cost','can-our-accountant-value-the-business'],
 'business-making-a-loss': ['business-worth-nothing','what-is-business-goodwill','business-records-for-property-settlement'],
 'what-is-business-goodwill': ['personal-goodwill-documents','sole-trader-business-valuation','business-worth-nothing','business-making-a-loss'],
 'personal-goodwill-documents': ['what-is-business-goodwill','business-worth-nothing','sole-trader-business-valuation'],
 'director-loan-accounts': ['business-records-for-property-settlement', 'business-worth-nothing', 'business-making-a-loss'],
 'business-started-before-relationship': ['is-my-ex-entitled-to-my-business', 'business-records-for-property-settlement', 'do-i-need-a-business-valuation'],
 'company-shares-in-one-name': ['is-my-ex-entitled-to-my-business', 'director-loan-accounts', 'business-held-in-a-family-trust'],
 'how-is-a-business-valued-in-a-divorce': ['do-i-need-a-business-valuation', 'business-valuation-cost', 'what-is-business-goodwill'],
 'selling-business-during-separation': ['is-my-ex-entitled-to-my-business', 'do-i-need-a-business-valuation', 'mediation-or-court-valuation'],
}

def esc(s): return html.escape(s, quote=True)
def strip_tags(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
def script(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'
def clean(t):
    t = re.sub(r'<!--seo:start-->.*?<!--seo:end-->\n?', '', t, flags=re.S)
    return t

PERSON_FULL = dict(PERSON_REF, **{
 "jobTitle": "Forensic accountant and business valuer",
 "description": "Forensic accountant and business valuer based in Perth, working Australia-wide, with more than 30 years in finance and business.",
 "worksFor": {"@id": ITN + "/#organization"},
 "alumniOf": {"@type": "CollegeOrUniversity", "name": "The University of Western Australia"},
 "memberOf": {"@type": "Organization", "name": "Institute of Public Accountants"},
 "knowsAbout": ["Business valuation", "Forensic accounting", "Family law property settlements", "Financial neutral role in collaborative practice"],
 "sameAs": ["https://www.linkedin.com/in/davidbay/"],
})

pages = {}
for f in sorted(PUB.rglob('index.html')):
    rel = f.relative_to(PUB).parent.as_posix()
    slug = '' if rel == '.' else rel
    url = BASE + '/' + (slug + '/' if slug else '')
    t = clean(f.read_text(encoding='utf-8'))
    h1 = strip_tags(re.search(r'<h1>(.*?)</h1>', t, re.S).group(1))
    desc_m = re.search(r'<meta name="description" content="(.*?)">', t)
    desc = html.unescape(desc_m.group(1)) if desc_m else ''
    title = html.unescape(re.search(r'<title>(.*?)</title>', t, re.S).group(1))
    dm = re.search(r'<!--date:(\d{4}-\d{2}-\d{2})-->', t)
    pdate = dm.group(1) if dm else DATE
    pages[slug] = dict(file=f, text=t, slug=slug, url=url, h1=h1, desc=desc, title=title, date=pdate,
                       is_q=bool(re.search(r'"@type": "FAQPage"', t)))

for slug, p in pages.items():
    t = p['text']; url = p['url']
    title = p['title']
    if p['is_q'] and len(title) > 65:
        title = p['h1']           # question alone; brand carried by og:site_name and markup
    t = re.sub(r'<title>.*?</title>', '<title>' + esc(title) + '</title>', t, flags=re.S, count=1)
    head = ['<!--seo:start-->',
            '<link rel="canonical" href="%s">' % url,
            '<meta property="og:type" content="%s">' % ('article' if p['is_q'] else 'website'),
            '<meta property="og:site_name" content="The Necessity Report™">',
            '<meta property="og:locale" content="en_AU">',
            '<meta property="og:title" content="%s">' % esc(title),
            '<meta property="og:description" content="%s">' % esc(p['desc']),
            '<meta property="og:url" content="%s">' % url,
            '<meta property="og:image" content="%s">' % IMG,
            '<meta property="og:image:alt" content="The Necessity Report™ by It\'s in the Numbers">',
            '<meta name="twitter:card" content="summary_large_image">',
            '<meta name="twitter:title" content="%s">' % esc(title),
            '<meta name="twitter:description" content="%s">' % esc(p['desc']),
            '<meta name="twitter:image" content="%s">' % IMG]
    crumbs = [("Home", BASE + "/")]
    if slug and slug != 'questions':
        if p['is_q']: crumbs.append(("Common questions", BASE + "/questions/"))
        crumbs.append((p['h1'], url))
    elif slug == 'questions':
        crumbs.append(("Common questions", url))
    breadcrumb = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}
    graph = []
    if slug == '':
        graph = [
         {"@type": "WebSite", "@id": SITE_ID, "url": BASE + "/", "name": "The Necessity Report™", "inLanguage": "en-AU", "publisher": {"@id": ITN + "/#organization"}},
         ORG,
         {"@type": "Service", "@id": SERVICE_ID, "name": "The Necessity Report™", "url": BASE + "/",
          "serviceType": "Business valuation triage report for separation and family law matters",
          "description": "A fixed-fee written answer on whether the business in a separation needs a formal valuation: necessary, not necessary, or cannot be decided on the records supplied. It is not a valuation, does not state a value, and is not expert evidence for court.",
          "provider": {"@id": ITN + "/#organization"}, "areaServed": {"@type": "Country", "name": "Australia"},
          "audience": {"@type": "Audience", "audienceType": "Separating couples with a business, and their lawyers and mediators"},
          "offers": {"@type": "Offer", "price": "997", "priceCurrency": "AUD", "url": TALLY,
                     "description": "Fixed fee including GST. Typically three to five business days from receipt of payment and documents."}},
         PERSON_FULL]
    elif slug == 'about':
        graph = [{"@type": "ProfilePage", "@id": url + "#profilepage", "url": url, "name": p['h1'], "dateModified": DATE,
                  "inLanguage": "en-AU", "isPartOf": {"@id": SITE_ID}, "mainEntity": PERSON_FULL}, ORG]
    elif p['is_q']:
        graph = [{"@type": "Article", "@id": url + "#article", "headline": p['h1'], "description": p['desc'],
                  "author": PERSON_REF, "publisher": {"@id": ITN + "/#organization"}, "inLanguage": "en-AU",
                  "datePublished": p['date'], "dateModified": p['date'], "image": IMG, "mainEntityOfPage": url,
                  "isPartOf": {"@id": SITE_ID}}]
    else:
        graph = [{"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": p['h1'], "description": p['desc'],
                  "inLanguage": "en-AU", "dateModified": p['date'], "isPartOf": {"@id": SITE_ID}}]
        if slug == 'how-it-works':
            steps = []
            for m in re.finditer(r'<li><strong>(.*?)</strong>(.*?)</li>', t, re.S):
                steps.append({"@type": "HowToStep", "name": strip_tags(m.group(1)).rstrip('.'), "text": strip_tags(m.group(1) + ' ' + m.group(2))})
            if steps:
                graph.append({"@type": "HowTo", "@id": url + "#howto", "name": "How The Necessity Report™ works", "step": steps})
    head.append(script({"@context": "https://schema.org", "@graph": graph + ([breadcrumb] if slug else [])}))
    head.append('<!--seo:end-->')
    t = t.replace('</head>', '\n'.join(head) + '\n</head>', 1)

    if p['is_q']:
        # visible byline under the heading, credentials and review date at the foot
        import datetime
        _d = datetime.date.fromisoformat(p['date']); ds = '%d %s %d' % (_d.day, _d.strftime('%B'), _d.year)
        byline = '<!--seo:start--><p class="byline">By David Bay, forensic accountant and business valuer. Last reviewed %s.</p><!--seo:end-->' % ds
        t = re.sub(r'(</h1>)', r'\1' + byline.replace('\\', '\\\\'), t, count=1)
        t = t.replace('Written by David Bay, forensic accountant and business valuer, Perth, working Australia-wide.',
                      'Written by David Bay, forensic accountant and business valuer (MBA, MIPA AFA), Perth, working Australia-wide. Last reviewed %s.' % ds)
        rel = RELATED.get(slug, [])
        if rel:
            items = ''.join('<li><a href="/%s/">%s</a></li>' % (r, esc(pages[r]['h1'])) for r in rel)
            block = '<!--seo:start--><h2>Related questions</h2><ul class="qs">%s</ul><!--seo:end-->\n' % items
            if '<div class="cta">' in t:
                t = t.replace('<div class="cta">', block + '<div class="cta">', 1)
            else:
                t = t.replace('<p class="author">', block + '<p class="author">', 1)
    p['file'].write_text(t, encoding='utf-8')

# styles
css = (PUB / 'style.css').read_text(encoding='utf-8')
if '.byline{' not in css:
    css += '\n.byline{font-size:15px;color:var(--stone);margin:-8px 0 18px}\n'
    (PUB / 'style.css').write_text(css, encoding='utf-8')

# sitemap
urls = [p['url'] for s, p in sorted(pages.items())]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += ['<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (p['url'], p['date']) for s_, p in sorted(pages.items())]
sm.append('</urlset>')
(PUB / 'sitemap.xml').write_text('\n'.join(sm) + '\n', encoding='utf-8')

# llms.txt (plain summary for AI tools)
L = ["# The Necessity Report™", "",
     "> A fixed-fee written answer, prepared and signed by forensic accountant and business valuer David Bay (Perth, working Australia-wide), on whether the business in a separation needs a formal valuation: necessary, not necessary, or cannot be decided on the records supplied. $997 including GST (AUD), typically three to five business days from receipt of payment and documents. It is not a valuation, does not state a value, and is not expert evidence for court.", "",
     "Published by It's in the Numbers (https://itsinthenumbers.net/), a forensic accounting and business valuation practice. Written for separating people in Australia; lawyers and mediators have a separate page.", "",
     "## Key pages"]
for s in ['', 'how-it-works', 'how-i-decide', 'about', 'for-lawyers-and-mediators']:
    p = pages[s]; L.append('- [%s](%s): %s' % (p['h1'], p['url'], p['desc']))
L += ["", "## Common questions"]
for s, p in sorted(pages.items()):
    if p['is_q']: L.append('- [%s](%s): %s' % (p['h1'], p['url'], p['desc']))
L += ["", "## Optional", "- [Sample Reports](%s/#samples): three made-up examples, one for each answer." % BASE,
      "- [Privacy](%s/privacy/)" % BASE, "- [Disclaimer](%s/disclaimer/)" % BASE]
(PUB / 'llms.txt').write_text('\n'.join(L) + '\n', encoding='utf-8')
print("done:", len(pages), "pages")
