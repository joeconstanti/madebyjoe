#!/usr/bin/env python3
"""Build a public-only upload directory. Never copy the repository wholesale."""
import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
AUDIT = 'clients/audits'
SPORTED_ASSETS = f'{AUDIT}/sported-assets'
FILES = (
    '.htaccess', 'index.html', 'archive.html', 'neon-grind.html', 'reel.html', '404.html', 'robots.txt', 'sitemap.xml',
    'projects/samsung-space-selfie/index.html', 'projects/audi-red-blue/index.html',
    'projects/portfolio-dither/index.html',
    'resources/index.html',
    'resources/resources.css',
    *(f'resources/{slug}/{name}'
      for slug, files in (
          ('take-anything-apart', ('watch.html', 'camera.html', 'prompt-watch.txt',
                                   'prompt-camera.txt', 'prompt-template.txt')),
          ('mmorpg-cost', ('opus-5.5/index.html', 'gpt-6.2-sol/index.html', 'prompt.txt')),
          ('drive-any-town', ('anyroad.html', 'prompt.txt')),
          ('tiny-heathrow', ('tiny-heathrow.zip', 'prompt.txt')),
          ('muse-uk', ('muse-uk-starter-sheet.html', 'muse-uk-starter-sheet.pdf', 'prompts.txt')),
          ('1808-sketchbook', ('sketchbook-clue-viewer.zip',)),
          ('edit-first', ('edit-first.zip', 'prompt.txt')),
          ('code-anime', ('claude-opus-5-5/scene.html', 'gpt-6-2-sol/scene.html', 'PROMPT.txt')),
          ('riemann-home', ('explainer/index.html', 'prompt.txt')),
          ('star-catch', ('star-catch-starter-kit.zip',)),
          ('hydrogen-3d', ('opus/index.html', 'sol/index.html', 'prompt.txt')),
          ('pottery-council', ('pottery-council-kit.zip', 'pottery-studio-brief.md',
                              'council-result.md', 'worksheet.md', 'headline-test.csv')),
          ('ffmpeg-speaker-crop', ('crop-path.json', 'run-recipe.txt')),
          ('nano-banana-3', ('library.css', 'nano-banana-3-prompts.json', 'nano-banana-3-prompts.md')),
      )
      for name in ('index.html', *files)),
    f'{AUDIT}/sported.html',
    f'{SPORTED_ASSETS}/sported-live-homepage-hero.png',
    f'{SPORTED_ASSETS}/sported-logo.png',
    *(f'{SPORTED_ASSETS}/{environment}/{page}-{device}.json'
      for environment in ('live', 'local')
      for page in ('home', 'programmes', 'support')
      for device in ('desktop', 'mobile')),
)
DIRECTORIES = ('css', 'fonts', 'img', 'js', 'media')


def ignore_working_files(folder, names=()):
    return {'reel'} if Path(folder) == ROOT / 'media' else set()


def stage(destination):
    destination = Path(destination).resolve()
    if destination == ROOT or ROOT in destination.parents or destination in ROOT.parents:
        raise ValueError('Staging directory must be outside the checkout')
    if destination.exists():
        raise ValueError('Use a new, empty staging directory')
    # Inspect the complete source tree before creating any upload artifact. Links
    # are never public inputs, even when their current target is inside the repo.
    for name in FILES:
        source = ROOT / name
        for path in (Path(name), *Path(name).parents):
            if (ROOT / path).is_symlink():
                raise ValueError(f'Symbolic links are not public assets: {path}')
        if not source.is_file():
            raise ValueError(f'Public asset is not a regular file: {name}')
    for name in DIRECTORIES:
        source = ROOT / name
        paths = [source]
        if source.is_dir() and not source.is_symlink():
            for child in source.iterdir():
                if child.name in ignore_working_files(source):
                    continue
                paths.append(child)
                if child.is_dir() and not child.is_symlink():
                    paths.extend(child.rglob('*'))
        for path in paths:
            if path.is_symlink():
                raise ValueError(f'Symbolic links are not public assets: {path.relative_to(ROOT)}')
            if not path.is_file() and not path.is_dir():
                raise ValueError(f'Public asset is not a regular file or directory: {path.relative_to(ROOT)}')
    destination.mkdir(parents=True)
    for name in FILES:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
    for name in DIRECTORIES:
        shutil.copytree(ROOT / name, destination / name,
                        ignore=ignore_working_files)
    print(f'Staged public files in {destination}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination')
    stage(parser.parse_args().destination)
