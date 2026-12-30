#!/usr/bin/env python3
"""Convert theme ZIP images into a neutral, browser-preview-only collection."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

MAX_IMAGE = 16 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024
MAX_ENTRIES = 20000
IMAGE_SUFFIXES = {'.png', '.jpeg', '.jpg', '.webp'}


def classify(path):
    p = PurePosixPath(path)
    parts = p.parts
    lower = [s.lower() for s in parts]
    if p.is_absolute() or '..' in parts or '\\' in path or '__macosx' in lower or p.name.startswith('.'):
        return None
    if p.suffix.lower() not in IMAGE_SUFFIXES:
        return None
    if len(parts) >= 3 and lower[-2] == 'icon':
        packs = {'plampyuipro': ('plampy-pro', 'Pro'), 'plampy': ('plampy-og', 'Plampy'), 'pulsar': ('plampy-og', 'Pulsar')}
        if lower[-3] in packs:
            return packs[lower[-3]]
    if 'iconbundles' in lower[:-1]:
        theme = next((s[:-6] for s in reversed(parts[:-1]) if s.lower().endswith('.theme')), 'SnowBoard')
        return 'snowboard', theme
    return None


def safe_name(name):
    return re.sub(r'[^a-zA-Z0-9._@~ -]', '_', name).strip(' .')[:180] or 'unnamed'


def image_signature(data, suffix):
    return ((suffix == '.png' and data.startswith(b'\x89PNG\r\n\x1a\n')) or
            (suffix in ('.jpg', '.jpeg') and data.startswith(b'\xff\xd8\xff')) or
            (suffix == '.webp' and data[:4] == b'RIFF' and data[8:12] == b'WEBP'))


def prepare(archives, output):
    # New output directory only; never modify an existing collection or system file.
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    records, seen, summaries = [], set(), []
    total = 0
    for archive in archives:
        summary = {'archive': Path(archive).name, 'imported': 0, 'duplicates': 0, 'ignored': 0}
        with zipfile.ZipFile(archive) as z:
            if len(z.infolist()) > MAX_ENTRIES:
                raise ValueError('Archive has too many entries')
            for info in z.infolist():
                if info.is_dir():
                    continue
                category = classify(info.filename)
                if not category or info.file_size > MAX_IMAGE or info.flag_bits & 1:
                    summary['ignored'] += 1
                    continue
                fmt, variant = category
                suffix = PurePosixPath(info.filename).suffix.lower()
                if total + info.file_size > MAX_TOTAL:
                    raise ValueError('Preview size limit exceeded')
                with z.open(info) as source:
                    data = source.read(MAX_IMAGE + 1)
                if len(data) <= MAX_IMAGE and suffix == '.png' and data.startswith(b'8BPS'):
                    # Some PlampyOG images are PSD composites with a .png suffix.
                    # Convert the flattened preview only; never execute archive content.
                    from PIL import Image
                    with Image.open(io.BytesIO(data)) as image:
                        if image.width * image.height > 4_000_000:
                            raise ValueError('PSD dimensions exceed preview limits')
                        buffer = io.BytesIO()
                        image.convert('RGBA').save(buffer, format='PNG')
                        data = buffer.getvalue()
                if len(data) > MAX_IMAGE or not image_signature(data, suffix):
                    summary['ignored'] += 1
                    continue
                if total + len(data) > MAX_TOTAL:
                    raise ValueError('Preview size limit exceeded')
                digest = hashlib.sha256(data).hexdigest()
                name = safe_name(PurePosixPath(info.filename).name)
                key = (fmt, variant, name, digest)
                if key in seen:
                    summary['duplicates'] += 1
                    continue
                seen.add(key)
                folder = output / fmt / safe_name(variant) / ('IconBundles' if fmt == 'snowboard' else 'Icons')
                folder.mkdir(parents=True, exist_ok=True)
                dest = folder / name
                if dest.exists():
                    dest = folder / (digest[:12] + '-' + name)
                with dest.open('xb') as target:
                    target.write(data)
                total += len(data)
                records.append({'format': fmt, 'variant': variant, 'filename': name, 'preview_path': dest.relative_to(output).as_posix(), 'sha256': digest})
                summary['imported'] += 1
        summaries.append(summary)
    index = {'version': 2, 'scope': 'preview-only', 'archives': summaries, 'assets': records}
    (output / 'preview-index.json').write_text(json.dumps(index, indent=2) + '\n', encoding='utf-8')
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', nargs='+', type=Path)
    parser.add_argument('--output', type=Path, required=True, help='New local preview directory')
    args = parser.parse_args()
    index = prepare(args.archives, args.output)
    print(json.dumps(index['archives'], indent=2))


if __name__ == '__main__':
    main()
