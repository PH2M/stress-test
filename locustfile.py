from locust import HttpUser, task, between
import os
import random
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

import requests


def load_sitemap_urls():
    sitemap_url = os.environ.get("LOCUST_SITEMAP_URL")
    if not sitemap_url:
        raise RuntimeError("LOCUST_SITEMAP_URL environment variable is required for the stress test.")

    base_url = os.environ.get("LOCUST_BASE_URL")
    parsed_base = urlparse(base_url) if base_url else None
    base_netloc = parsed_base.netloc if parsed_base else None

    try:
        response = requests.get(sitemap_url, timeout=10)
        response.raise_for_status()
        root = ET.fromstring(response.content)
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

        urls = []
        for url in root.findall("sm:url", namespace):
            loc = url.find("sm:loc", namespace)
            if loc is None or loc.text is None:
                continue

            loc_text = loc.text.strip()
            if not loc_text:
                continue

            parsed_loc = urlparse(loc_text)

            if parsed_loc.scheme in ("http", "https"):
                path = parsed_loc.path or "/"
                if parsed_loc.query:
                    path = f"{path}?{parsed_loc.query}"
                if not base_netloc:
                    path = loc_text
            else:
                path = loc_text

            urls.append(path)

        return urls or ["/"]
    except Exception:
        return ["/"]


SITEMAP_URLS = load_sitemap_urls()
HOME_URL = SITEMAP_URLS[0] if SITEMAP_URLS else "/"


class SitemapUser(HttpUser):
    wait_time = between(1, 5)

    @task(3)
    def home(self):
        self.client.get(HOME_URL)

    @task(7)
    def browse_sitemap_urls(self):
        url = random.choice(SITEMAP_URLS)
        self.client.get(url)
