#!/usr/bin/env python3
"""Render immutable PDFs and make page-labelled atlases for visual inspection."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw
from pypdf import PdfReader

parser = argparse.ArgumentParser()
parser.add_argument('--pdf', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--dpi', type=int, default=60)
args = parser.parse_args()
pdf = args.pdf.resolve(strict=True)
out = args.output.resolve()
if out.exists():
    raise SystemExit('Use a new output directory to preserve prior inspection evidence.')
out.mkdir(parents=True)
pages_dir = out / 'pages'
pages_dir.mkdir()
reader = PdfReader(pdf)
count = len(reader.pages)
manifest = {
    'input': str(pdf), 'sha256': hashlib.sha256(pdf.read_bytes()).hexdigest(),
    'page_count': count, 'dpi': args.dpi, 'cropbox': True,
    'metadata': {str(k): str(v) for k, v in (reader.metadata or {}).items()},
    'page_geometry': [{'page': i+1, 'media': list(map(float, p.mediabox)),
                       'crop': list(map(float, p.cropbox))} for i,p in enumerate(reader.pages)],
    'rendered_pages': [], 'atlases': [], 'outside_page_words': [],
    'status': 'renders only; human visual review still required',
}
with (out/'render.log').open('wb') as log:
    for start in range(1, count+1, 16):
        stop = min(start+15, count)
        subprocess.run(['pdftoppm','-f',str(start),'-l',str(stop),'-r',str(args.dpi),
                        '-cropbox','-png',str(pdf),str(pages_dir/'page')],
                       check=True, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        print(f'Rendered pages {start}–{stop} of {count}', flush=True)
files = sorted(pages_dir.glob('page-*.png'), key=lambda p: int(re.search(r'-(\d+)\.png$',p.name).group(1)))
numbers = [int(re.search(r'-(\d+)\.png$',p.name).group(1)) for p in files]
if numbers != list(range(1,count+1)):
    raise SystemExit(f'Actual rendered page set is incomplete: {numbers}')
for p,n in zip(files,numbers):
    manifest['rendered_pages'].append({'page':n,'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for first in range(0,count,16):
    sheet = Image.new('RGB',(1424,1920),'#c7ccd0')
    draw = ImageDraw.Draw(sheet)
    group = files[first:first+16]
    for index,p in enumerate(group):
        x = (index%4)*356+12
        y = (index//4)*480+26
        with Image.open(p) as original:
            im = original.convert('RGB')
        im.thumbnail((332,442),Image.Resampling.LANCZOS)
        sheet.paste(im,(x+(332-im.width)//2,y))
        draw.text((x,y-19),f'Page {first+index+1}',fill='black')
    atlas = out/f'atlas-{first//16+1:03d}-pages-{first+1:04d}-{first+len(group):04d}.png'
    sheet.save(atlas)
    manifest['atlases'].append({'path':str(atlas),'pages':list(range(first+1,first+len(group)+1))})
with (out/'pdffonts.txt').open('wb') as stream:
    subprocess.run(['pdffonts',str(pdf)],check=True,stdout=stream,stderr=subprocess.STDOUT)
with (out/'word-boxes.log').open('wb') as stream:
    box_run = subprocess.run(['pdftotext','-bbox-layout',str(pdf),str(out/'word-boxes.xhtml')],
                             stdout=stream,stderr=subprocess.STDOUT)
manifest['word_box_diagnostics'] = {'exit_code':box_run.returncode,
    'status':'available' if box_run.returncode == 0 else 'unavailable; see retained tool error',
    'log':str(out/'word-boxes.log')}
if box_run.returncode == 0:
    xml = ET.parse(out/'word-boxes.xhtml')
    for n,page in enumerate(xml.findall('.//{*}page'),start=1):
        width,height = float(page.attrib['width']),float(page.attrib['height'])
        for word in page.findall('.//{*}word'):
            box = [float(word.attrib[k]) for k in ['xMin','yMin','xMax','yMax']]
            if box[0] < -0.05 or box[1] < -0.05 or box[2] > width+0.05 or box[3] > height+0.05:
                manifest['outside_page_words'].append({'page':n,'text':''.join(word.itertext()),'box':box})
else:
    manifest['outside_page_words'] = None  # No false zero-error result from a failed extractor.
(out/'layout-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'pages':count,'atlases':len(manifest['atlases']),
                  'outside_page_words':None if manifest['outside_page_words'] is None else len(manifest['outside_page_words']),
                  'manifest':str(out/'layout-manifest.json')}),flush=True)
