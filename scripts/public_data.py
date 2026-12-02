"""Write a shareable copy of src/data.json: the same data, without the review texts.

People are already anonymous in data.json (build_data.py turns every tag except "cinema" into p1, p2, ...), so the
only private thing left is what I wrote in my reviews. The source zip ships this copy as src/data.json, so the
project builds as-is; the review letters then just say "No review".

    python3 scripts/public_data.py src/data.json path/to/public/data.json
"""
import json, sys

src, dst = sys.argv[1], sys.argv[2]
data = json.load(open(src, encoding='utf-8'))
for f in data['films']:
    f['rev'] = ''
json.dump(data, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f"{len(data['films'])} entries, reviews removed -> {dst}")
