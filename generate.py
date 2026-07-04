#!/usr/bin/env python3
import os
import re
import json
import shutil
import datetime
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

import yaml
import markdown
from jinja2 import Environment, FileSystemLoader

SRC_DIR = "posts"
TEMPLATE_DIR = "templates"
OUTPUT_DIR = "output"
CONFIG_FILE = "blog.json"

MD = markdown.Markdown(
    extensions=[
        "extra",
        "codehilite",
        "fenced_code",
        "tables",
        "nl2br",
    ]
)


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text.strip("-")


def parse_post(filepath):
    with open(filepath, encoding="utf-8") as f:
        content = f.read()

    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            frontmatter = yaml.safe_load(parts[1]) or {}
            body = parts[2].strip()
        else:
            frontmatter = {}
            body = content
    else:
        frontmatter = {}
        body = content

    title = frontmatter.get("title", os.path.splitext(os.path.basename(filepath))[0])
    slug = frontmatter.get("slug") or slugify(title)

    raw_date = frontmatter.get("date", "")
    if hasattr(raw_date, "strftime"):
        date_str = raw_date.strftime("%Y-%m-%d")
    else:
        date_str = str(raw_date) if raw_date else ""

    categories = frontmatter.get("categories", [])
    if isinstance(categories, str):
        categories = [categories]

    html_body = MD.reset().convert(body)

    return {
        "title": title,
        "slug": slug,
        "date": date_str,
        "categories": categories,
        "content": html_body,
        "raw_content": body,
    }


def build_rss(posts, site_title, site_url):
    rss = ET.Element(
        "rss", version="2.0",
        attrib={"xmlns:atom": "http://www.w3.org/2005/Atom"},
    )
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = site_title
    ET.SubElement(channel, "link").text = site_url
    ET.SubElement(channel, "description").text = f"{site_title} - RSS Feed"
    ET.SubElement(channel, "language").text = "zh-CN"

    atom_link = ET.SubElement(channel, "atom:link")
    atom_link.set("href", f"{site_url}/feed.xml")
    atom_link.set("rel", "self")
    atom_link.set("type", "application/rss+xml")

    for post in posts:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = post["title"]
        ET.SubElement(item, "link").text = f"{site_url}/posts/{post['slug']}.html"
        ET.SubElement(item, "guid").text = f"{site_url}/posts/{post['slug']}.html"
        ET.SubElement(item, "description").text = escape(post["content"])
        if post.get("date"):
            try:
                dt = datetime.datetime.strptime(post["date"], "%Y-%m-%d")
                ET.SubElement(item, "pubDate").text = dt.strftime(
                    "%a, %d %b %Y 00:00:00 +0000"
                )
            except (ValueError, TypeError):
                pass

    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(
        rss, encoding="unicode"
    )


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    config = {}
    if os.path.isfile(CONFIG_FILE):
        with open(CONFIG_FILE, encoding="utf-8") as f:
            config = json.load(f)

    site_title = config.get("title", "博客")
    site_intro = config.get("intro", "")
    site_url = config.get("url", "")

    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))

    posts = []
    if os.path.isdir(SRC_DIR):
        for fname in sorted(os.listdir(SRC_DIR)):
            if fname.endswith(".md"):
                filepath = os.path.join(SRC_DIR, fname)
                post = parse_post(filepath)
                posts.append(post)

    posts.sort(key=lambda p: p.get("date") or "", reverse=True)

    all_categories = set()
    for p in posts:
        for cat in p["categories"]:
            all_categories.add(cat)
    all_categories = sorted(all_categories)

    def render(tpl_name, **kwargs):
        tpl = env.get_template(tpl_name)
        return tpl.render(all_categories=all_categories, **kwargs)

    os.makedirs(os.path.join(OUTPUT_DIR, "posts"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "categories"), exist_ok=True)

    if os.path.isdir(SRC_DIR):
        for fname in os.listdir(SRC_DIR):
            src_path = os.path.join(SRC_DIR, fname)
            if os.path.isfile(src_path) and not fname.endswith(".md"):
                shutil.copy2(src_path, os.path.join(OUTPUT_DIR, "posts", fname))
                print(f"  [ok] copied asset: {fname}")

    index_html = render(
        "index.html", posts=posts, intro=site_intro, base_path=""
    )
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)
    print(f"  [ok] index.html")

    for post in posts:
        html = render("post.html", post=post, base_path="../")
        outpath = os.path.join(OUTPUT_DIR, "posts", f"{post['slug']}.html")
        with open(outpath, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"  [ok] posts/{post['slug']}.html")

    for cat in all_categories:
        cat_posts = [p for p in posts if cat in p["categories"]]
        html = render("category.html", category=cat, posts=cat_posts, base_path="../")
        outpath = os.path.join(OUTPUT_DIR, "categories", f"{cat}.html")
        with open(outpath, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"  [ok] categories/{cat}.html")

    if posts:
        rss_xml = build_rss(posts, site_title, site_url)
        with open(os.path.join(OUTPUT_DIR, "feed.xml"), "w", encoding="utf-8") as f:
            f.write(rss_xml)
        print(f"  [ok] feed.xml")

    print(f"\nDone! {len(posts)} posts generated in {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
