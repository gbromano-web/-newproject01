"""Publish the next queued article on manookan.com.

Run from the repository root:  python3 _drafts/publish_next.py
It takes the first slug in _drafts/queue.txt, moves its page into blog/<slug>/,
fills in today's date (Asia/Manila), adds its card to the top of the blog index,
adds it to sitemap.xml and removes it from the queue. Prints the slug, or
"QUEUE EMPTY". It changes nothing else. Jekyll does not publish folders whose
names start with "_", so drafts stay private until this runs.
"""
import datetime, os, re, shutil, sys
from zoneinfo import ZoneInfo

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
q = os.path.join(root, "_drafts", "queue.txt")
slugs = [s.strip() for s in open(q, encoding="utf-8") if s.strip()]
if not slugs:
    print("QUEUE EMPTY"); sys.exit(0)
slug = slugs[0]
src = os.path.join(root, "_drafts", slug)
dst = os.path.join(root, "blog", slug)
if os.path.exists(dst):
    sys.exit(f"blog/{slug} already exists; not overwriting")

today = datetime.datetime.now(ZoneInfo("Asia/Manila")).date()
iso, human = today.isoformat(), f"{today:%B} {today.day}, {today.year}"

page = open(os.path.join(src, "index.html"), encoding="utf-8").read()
page = page.replace("{{DATE_ISO}}", iso).replace("{{DATE_HUMAN}}", human)
card = open(os.path.join(src, "card.html"), encoding="utf-8").read()

idx_path = os.path.join(root, "blog", "index.html")
idx = open(idx_path, encoding="utf-8").read()
marker = '<div class="postlist">\n'
if marker not in idx:
    sys.exit("blog index marker not found")
idx = idx.replace(marker, marker + card, 1)

sm_path = os.path.join(root, "sitemap.xml")
sm = open(sm_path, encoding="utf-8").read()
entry = f"  <url><loc>https://manookan.com/blog/{slug}/</loc><lastmod>{iso}</lastmod></url>\n"
if f"/blog/{slug}/" not in sm:
    sm = sm.replace("</urlset>", entry + "</urlset>", 1)
sm = re.sub(r"(<loc>https://manookan.com/blog/</loc>\s*<lastmod>)[^<]*", lambda m: m.group(1) + iso, sm)

os.makedirs(dst)
open(os.path.join(dst, "index.html"), "w", encoding="utf-8").write(page)
open(idx_path, "w", encoding="utf-8").write(idx)
open(sm_path, "w", encoding="utf-8").write(sm)
shutil.rmtree(src)
open(q, "w", encoding="utf-8").write("".join(s + "\n" for s in slugs[1:]))
print(slug)
