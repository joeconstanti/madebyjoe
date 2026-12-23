#!/usr/bin/env python3
"""Validate homepage references, fragments, IDs and JSON-LD without dependencies."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
CANONICAL = 'https://madebyjoe.co/'


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []
        self.canonicals = []
        self.share_metadata = {'og:url': [], 'og:image': []}
        self.in_head = False
        self.errors = []
        self.json_parts = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'head':
            self.in_head = True
        if tag == 'link' and 'canonical' in (attrs.get('rel') or '').lower().split():
            self.canonicals.append(attrs.get('href') if self.in_head else None)
        if tag == 'meta' and attrs.get('property') in self.share_metadata:
            self.share_metadata[attrs['property']].append(attrs.get('content') if self.in_head else None)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                self.errors.append(f"Duplicate id: {attrs['id']}")
            self.ids.add(attrs['id'])
        for name in ('src', 'href', 'poster', 'data-src', 'data-poster', 'data-motion-src'):
            if attrs.get(name):
                self.references.append((attrs[name], name != 'href'))
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.json_parts = []

    def handle_data(self, data):
        if self.json_parts is not None:
            self.json_parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'head':
            self.in_head = False
        if tag == 'script' and self.json_parts is not None:
            try:
                json.loads(''.join(self.json_parts))
            except json.JSONDecodeError as error:
                self.errors.append(f'Invalid JSON-LD: {error}')
            self.json_parts = None


def check_local_path(root, path, errors, missing, *, require_file=True):
    try:
        path = path.resolve()
        if not path.is_relative_to(root):
            errors.append(f'{missing} (resolves outside site root {root})')
            return None
        exists = path.is_file() if require_file else path.exists()
    except (OSError, RuntimeError, ValueError) as error:
        errors.append(f'{missing} ({error})')
        return None
    if not exists:
        errors.append(missing)
        return None
    return path


def validate_share_metadata(page, root):
    if page.share_metadata['og:url'] != [CANONICAL]:
        page.errors.append('Expected one og:url in the head matching the homepage canonical')
    images = page.share_metadata['og:image']
    if len(images) != 1 or not images[0] or not images[0].startswith(CANONICAL):
        page.errors.append('Expected one absolute og:image in the head on the canonical HTTPS origin')
        return
    url = urlsplit(images[0])
    missing = f'Missing public og:image asset: {images[0]}'
    path = check_local_path(root, root / unquote(url.path).lstrip('/'), page.errors, missing)
    if path is not None and not path.is_relative_to(root / 'img'):
        page.errors.append(missing)


def validate(root=ROOT):
    root = root.resolve()
    if not root.is_dir():
        raise SystemExit(f'Site root is not a directory: {root}')
    page = Page()
    sources = {}
    for name in ('index.html', 'archive.html', 'css/main.css', 'css/archive.css', 'sitemap.xml', 'robots.txt'):
        sources[name] = check_local_path(
            root, root / name, page.errors, f'Missing site source: {name} in {root}'
        )
    if page.errors:
        raise SystemExit('\n'.join(page.errors))

    homepage = sources['index.html']
    page.feed(homepage.read_text(encoding='utf-8'))
    for reference, resource in page.references:
        url = urlsplit(reference)
        if url.scheme or url.netloc:
            continue
        target = root / unquote(url.path).lstrip('/') if url.path else homepage
        if url.path == '/archive':
            target = sources['archive.html']
        elif url.path == '/reel':
            target = root / 'reel.html'
        path = check_local_path(
            root, target, page.errors, f'Missing local asset: {reference}', require_file=resource
        )
        is_home = path == root or path == homepage
        if url.fragment and is_home and unquote(url.fragment) not in page.ids:
            page.errors.append(f'Missing fragment: {reference}')
    for css in (sources['css/main.css'], sources['css/archive.css']):
        for reference in re.findall(r'url\([\'"]?([^\)\'"\s]+)', css.read_text(encoding='utf-8')):
            url = urlsplit(reference)
            if url.scheme or url.netloc or not url.path:
                continue
            decoded = unquote(url.path)
            target = root / decoded.lstrip('/') if decoded.startswith('/') else root / 'css' / decoded
            check_local_path(root, target, page.errors, f'Missing CSS asset: {reference}')
    tree = ET.parse(sources['sitemap.xml'])
    locations = [node.text for node in tree.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    hub = Page()
    hub_path = check_local_path(root, root / 'resources/index.html', page.errors,
                                'Missing resource hub: /resources/')
    if hub_path:
        hub.feed(hub_path.read_text(encoding='utf-8'))
    # Each relative directory link in the hub points to a public resource landing page.
    resource_routes = {
        'resources/' + reference for reference, is_asset in hub.references
        if not is_asset and re.fullmatch(r'[a-z0-9-]+/', reference)
    }
    directories = {'resources/', 'projects/samsung-space-selfie/',
                   'projects/audi-red-blue/', 'projects/portfolio-dither/'} | resource_routes
    expected = {CANONICAL, CANONICAL + 'archive', CANONICAL + 'neon-grind',
                *(CANONICAL + route for route in directories)}
    if set(locations) != expected or len(locations) != len(expected):
        page.errors.append('Sitemap must list each canonical page and resource hub landing page once')
    if page.canonicals != [CANONICAL]:
        page.errors.append('Expected exactly one homepage canonical matching the sitemap URL in the head')
    archive = Page()
    archive.feed(sources['archive.html'].read_text(encoding='utf-8'))
    if archive.canonicals != [CANONICAL + 'archive']:
        archive.errors.append('Expected one archive canonical matching the sitemap URL in the head')
    for reference, resource in archive.references:
        url = urlsplit(reference)
        if url.scheme or url.netloc:
            continue
        if url.path:
            aliases = {'/archive': sources['archive.html'], '/neon-grind': root / 'neon-grind.html'}
            target = aliases.get(url.path, root / unquote(url.path).lstrip('/'))
            check_local_path(root, target, archive.errors,
                             f'Missing local asset: {reference}', require_file=resource)
        elif url.fragment and unquote(url.fragment) not in archive.ids:
            archive.errors.append(f'Missing archive fragment: {reference}')
    page.errors.extend(archive.errors)
    # The reel is linked from the homepage but is noindex, so it stays out of the sitemap.
    landing_pages = {route: root / route / 'index.html' for route in sorted(directories)}
    landing_pages['neon-grind'] = root / 'neon-grind.html'
    landing_pages['reel'] = root / 'reel.html'
    for route, source in landing_pages.items():
        target = check_local_path(root, source, page.errors, f'Missing landing page: /{route}')
        if not target:
            continue
        linked = Page()
        linked.feed(target.read_text(encoding='utf-8'))
        if linked.canonicals != [CANONICAL + route]:
            linked.errors.append(f'Expected one canonical for /{route}')
        for reference, resource in linked.references:
            url = urlsplit(reference)
            if url.scheme or url.netloc or not url.path:
                continue
            if url.path == '/archive':
                asset = sources['archive.html']
            elif url.path.startswith('/'):
                asset = root / unquote(url.path).lstrip('/')
            else:
                asset = target.parent / unquote(url.path)
            check_local_path(root, asset, linked.errors, f'Missing local asset on /{route}: {reference}',
                             require_file=resource)
        page.errors.extend(linked.errors)
    validate_share_metadata(page, root)
    if 'Sitemap: https://madebyjoe.co/sitemap.xml' not in sources['robots.txt'].read_text(encoding='utf-8'):
        page.errors.append('Missing sitemap discovery')
    if page.errors:
        raise SystemExit('\n'.join(page.errors))
    print(f'Validated {len(page.references)} HTML references, {len(page.ids)} IDs, CSS assets, JSON-LD and sitemap')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, metavar='DIR',
                        help='site directory to validate (default: this checkout)')
    validate(parser.parse_args().root)
