"""Contrôles éditoriaux hors ligne. Exécuter avec python3 tests/editorial.py."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from datetime import date
from email.utils import parsedate_to_datetime
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from urllib.robotparser import RobotFileParser


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://sessio.fr"
BLOG = ORIGIN + "/blog/"
ARTICLES = ROOT / "blog/articles"
SITEMAP = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
# Fichiers de la branche de publication parfois absents de la copie de travail.
ICONS = {
    "/apple-touch-icon.png", "/favicon.ico", "/favicon.svg", "/favicon-96x96.png",
    "/web-app-manifest-192x192.png", "/web-app-manifest-512x512.png",
}


def clean(text):
    return " ".join(text.split())


def headline(text):
    # Le numéro d'un chapitre peut être présenté au-dessus du titre.
    return re.sub(r"^Chapitre \d+\s*[—–-]\s*", "", clean(text))


def page_url(path):
    name = path.relative_to(ROOT).as_posix()
    if path.name == "index.html":
        name = name[:-len("index.html")]
    return ORIGIN + "/" + name


def local_file(path):
    target = ROOT / unquote(path).lstrip("/")
    if target.is_dir():
        target = target / "index.html"
    # Ne jamais suivre un chemin ou un lien symbolique hors du site.
    target.resolve().relative_to(ROOT)
    return target


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titles = []
        self.h1 = []
        self.canonicals = []
        self.descriptions = []
        self.jsonld = []
        self.ids = set()
        self.references = []
        self.noindex = False
        self._active = None

    def handle_starttag(self, tag, attrs):
        attr = {name: value or "" for name, value in attrs}
        if attr.get("id"):
            self.ids.add(attr["id"])
        if tag == "a" and attr.get("name"):
            self.ids.add(attr["name"])
        if tag in ("title", "h1"):
            items = self.titles if tag == "title" else self.h1
            items.append("")
            self._active = tag, items
        if tag == "br":
            self.handle_data(" ")
        if tag == "script" and attr.get("type", "").split(";")[0].strip().lower() == "application/ld+json":
            self.jsonld.append("")
            self._active = tag, self.jsonld
        if tag == "link" and "canonical" in attr.get("rel", "").lower().split():
            self.canonicals.append(attr.get("href"))
        if tag == "meta":
            key = (attr.get("name") or attr.get("property", "")).lower()
            value = attr.get("content", "").strip()
            if key == "description":
                self.descriptions.append(value)
            if key in ("robots", "googlebot", "bingbot"):
                self.noindex |= bool({"noindex", "none"} & set(re.split(r"[,\s]+", value.lower())))
            if key in ("og:image", "twitter:image", "og:image:secure_url"):
                self.references.append(value)
        for key in ("href", "src", "poster", "action"):
            if key in attr:
                self.references.append(attr[key])
        if "srcset" in attr and "data:" not in attr["srcset"]:
            self.references.extend(entry.split()[0] for entry in attr["srcset"].split(",") if entry.strip())

    def handle_data(self, data):
        if self._active:
            self._active[1][-1] += data

    def handle_endtag(self, tag):
        if self._active and self._active[0] == tag:
            self._active = None


@lru_cache(maxsize=None)
def parse(path):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    page.close()
    return page


class Editorial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tree = ET.parse(ROOT / "sitemap.xml")
        cls.urls = [node.findtext(SITEMAP + "loc", "").strip()
                    for node in tree.findall(SITEMAP + "url")]
        cls.entries = json.loads((ARTICLES / "manifest.json").read_text(encoding="utf-8"))["articles"]

    def test_sitemap(self):
        self.assertIn(ORIGIN + "/", self.urls)
        self.assertIn(BLOG, self.urls)
        self.assertCountEqual(self.urls, set(self.urls), "Adresse dupliquée dans sitemap.xml")
        robots = ROOT / "robots.txt"
        if robots.is_file():
            policy = RobotFileParser()
            policy.parse(robots.read_text(encoding="utf-8").splitlines())
        for url in self.urls:
            with self.subTest(url=url):
                path = local_file(urlsplit(url).path)
                self.assertEqual(page_url(path), url, "Adresse non canonique dans le sitemap")
                self.assertTrue(path.is_file() and path.suffix == ".html", path)
                self.assertFalse(parse(path).noindex, "Page noindex incluse dans le sitemap")
                if robots.is_file():
                    self.assertTrue(policy.can_fetch("Googlebot", url), "Page bloquée par robots.txt")
        for path in ROOT.rglob("*.html"):
            if path.name == "index.html" and not parse(path).noindex:
                with self.subTest(page=page_url(path)):
                    self.assertIn(page_url(path), self.urls, "Page indexable oubliée du sitemap")

    def test_pages(self):
        titles = {}
        for url in self.urls:
            with self.subTest(url=url):
                page = parse(local_file(urlsplit(url).path))
                self.assertEqual(page.canonicals, [url])
                self.assertEqual(len(page.titles), 1, "Une seule balise title attendue")
                title = clean(page.titles[0]).casefold()
                self.assertTrue(title, "Titre vide")
                self.assertNotIn(title, titles, f"Même titre que {titles.get(title)}")
                titles[title] = url
                self.assertEqual(len(page.h1), 1, "Un seul H1 attendu")
                self.assertTrue(clean(page.h1[0]), "H1 vide")
                self.assertEqual(len(page.descriptions), 1, "Une seule meta description attendue")
                self.assertTrue(page.descriptions[0], "Description vide")
                for raw in page.jsonld:
                    data = json.loads(raw)
                    self.assertIsInstance(data, (dict, list))
                    self.assertTrue(data, "JSON-LD vide")

    def test_internal_links(self):
        for url in self.urls:
            page = parse(local_file(urlsplit(url).path))
            for ref in sorted(set(page.references)):
                with self.subTest(page=url, lien=ref):
                    self.assertTrue(ref.strip(), "Référence vide")
                    target = urlsplit(urljoin(url, ref))
                    if target.hostname not in ("sessio.fr", "www.sessio.fr"):
                        continue
                    path = local_file(target.path)
                    if target.path in ICONS and not path.exists():
                        continue
                    self.assertTrue(path.is_file(), f"Fichier absent {path}")
                    self.assertGreater(path.stat().st_size, 0, f"Fichier vide {path}")
                    if path.suffix == ".html" and target.fragment:
                        self.assertIn(unquote(target.fragment), parse(path).ids, "Ancre introuvable")

    def test_articles(self):
        self.assertTrue(self.entries, "Manifeste vide")
        slugs = [entry["slug"] for entry in self.entries]
        self.assertCountEqual(slugs, set(slugs), "Slug dupliqué")
        self.assertCountEqual((e["file"] for e in self.entries),
                              (path.name for path in ARTICLES.glob("*.md")))
        for entry in self.entries:
            slug = entry["slug"]
            with self.subTest(article=slug):
                self.assertRegex(slug, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertEqual(entry["file"], slug + ".md")
                self.assertTrue(entry["excerpt"].strip())
                self.assertTrue(entry["category"].strip())
                published = date.fromisoformat(entry["date"])
                self.assertGreaterEqual(date.fromisoformat(entry.get("updated", entry["date"])), published)
                url = BLOG + slug + "/"
                self.assertIn(url, self.urls)
                page = parse(local_file(urlsplit(url).path))
                self.assertEqual([headline(h) for h in page.h1], [headline(entry["title"])])
                source = (ARTICLES / entry["file"]).read_text(encoding="utf-8")
                headings = re.findall(r"^# (.+)$", source, re.MULTILINE)
                self.assertEqual([clean(h) for h in headings], [clean(entry["title"])])
                asset = "/assets/v2/" + entry["image"] + ".webp"
                image = local_file(asset)
                self.assertTrue(image.is_file() and image.stat().st_size, image)
                self.assertIn(asset, page.references, "Illustration absente de l’article")
                self.assertEqual(page.descriptions, [entry["excerpt"]])
                posts = []
                for raw in page.jsonld:
                    data = json.loads(raw)
                    nodes = data if isinstance(data, list) else data.get("@graph", [data])
                    posts.extend(node for node in nodes if node.get("@type") == "BlogPosting")
                self.assertEqual(len(posts), 1, "Un seul BlogPosting attendu")
                post = posts[0]
                self.assertEqual(post["headline"], entry["title"])
                self.assertEqual(post["datePublished"], entry["date"])
                self.assertEqual(post["dateModified"], entry.get("updated", entry["date"]))
                self.assertEqual(post["articleSection"], entry["category"])
                self.assertEqual(post["url"], url)
                self.assertIn(ORIGIN + asset, post["image"])

    def test_rss(self):
        rss = ET.parse(ROOT / "blog/feed.xml").getroot()
        self.assertEqual((rss.tag, rss.get("version")), ("rss", "2.0"))
        channel = rss.find("channel")
        self.assertIsNotNone(channel)
        for key in ("title", "description", "link"):
            self.assertTrue(channel.findtext(key, "").strip(), "Champ RSS absent " + key)
        expected = {BLOG + e["slug"] + "/": e for e in self.entries}
        items = channel.findall("item")
        self.assertCountEqual([item.findtext("link", "").strip() for item in items], expected.keys())
        guids = set()
        for item in items:
            link = item.findtext("link").strip()
            with self.subTest(rss=link):
                self.assertEqual(clean(item.findtext("title", "")), clean(expected[link]["title"]))
                guid = item.findtext("guid", link).strip()
                self.assertTrue(guid)
                self.assertNotIn(guid, guids, "GUID RSS dupliqué")
                guids.add(guid)
                if item.find("pubDate") is not None:
                    parsedate_to_datetime(item.findtext("pubDate"))


if __name__ == "__main__":
    unittest.main()
