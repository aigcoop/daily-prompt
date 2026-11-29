"""제품 프롬프트북(promptbook_young) 1권의 페이지를 오늘의 프롬프트 낱개 페이지로 옮긴다.
사용: python3 tools/import_young.py 원본폴더 시작번호 끝번호 새시작번호
예: python3 tools/import_young.py /home/claude/aigcoop/promptbook_young 2 22 28
틀은 p/009(수달 택배)를 쓴다. 사진·영상에는 이미 교육용 글씨가 새겨져 있어 그대로 복사한다."""
import json, os, re, shutil, sys

src_root, a, b, start = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
tpl = open('p/009/index.html', encoding='utf-8').read()
pages = json.load(open('pages.json', encoding='utf-8'))
marked = json.load(open('tools/watermarked.json'))

def esc_attr(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')

for i, n in enumerate(range(a, b + 1)):
    no = '%03d' % (start + i)
    sdir = '%s/p/1-%03d' % (src_root, n)
    s = open(sdir + '/index.html', encoding='utf-8').read()
    assert not any(p['no'] == no for p in pages), no
    h1 = re.search(r'<h1>(.*?)</h1>', s, flags=re.S).group(1).strip()
    plain = re.sub(r'<[^>]+>', '', h1)
    hows = re.findall(r'<p class="how">.*?</p>', s, flags=re.S)
    boxes = re.findall(r'<div class="box" id="(p\d)">(.*?)</div>', s, flags=re.S)
    h2s = re.findall(r'<h2>.*?</h2>', s, flags=re.S)
    img = re.search(r'<img src="photo\.jpg(?:\?v=\d+)?" width="(\d+)" height="(\d+)" alt="([^"]*)"', s)
    vid = re.search(r'<video [^>]*width="(\d+)" height="(\d+)"', s)
    assert len(hows) == 3 and len(boxes) == 2 and len(h2s) == 2 and img and vid, (n, len(hows), len(boxes), len(h2s))
    out = tpl
    # 제목: 쉼표가 있으면 뒷부분을 강조
    if ', ' in plain:
        x, y = plain.split(', ', 1)
        h1_new = '%s, <em>%s</em>' % (x, y)
    else:
        h1_new = plain
    out = re.sub(r'<h1>.*?</h1>', lambda m: '<h1>%s</h1>' % h1_new, out, count=1, flags=re.S)
    it = iter(hows)
    out = re.sub(r'<p class="how">.*?</p>', lambda m: next(it), out, flags=re.S)
    it2 = iter(h2s)
    out = re.sub(r'<h2>.*?</h2>', lambda m: next(it2), out, flags=re.S)
    for pid, text in boxes:
        out = re.sub(r'<div class="box" id="%s">.*?</div>' % pid, lambda m: '<div class="box" id="%s">%s</div>' % (pid, text), out, count=1, flags=re.S)
    out = re.sub(r'<img src="photo\.jpg" width="\d+" height="\d+" alt="[^"]*"',
                 lambda m: '<img src="photo.jpg" width="%s" height="%s" alt="%s"' % (img.group(1), img.group(2), esc_attr(plain + ' 예시 이미지')), out, count=1)
    out = re.sub(r'(<video [^>]*?)width="\d+" height="\d+"', lambda m: '%swidth="%s" height="%s"' % (m.group(1), vid.group(1), vid.group(2)), out, count=1)
    out = out.replace('AI로사쌤 · 9번', 'AI로사쌤 · %d번' % int(no))
    out = out.replace('p/009/photo.jpg', 'p/%s/photo.jpg' % no)
    out = re.sub(r'<title>.*?</title>', lambda m: '<title>%s | AI로사쌤</title>' % esc_attr(plain), out, count=1)
    out = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc_attr(plain) + ' | AI로사쌤 오늘의 프롬프트', out, count=1)
    out = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + '제품 사진 한 장으로 광고 이미지와 10초 영상을 만드는 프롬프트 2개를 복사하세요.', out, count=1)
    assert '수달' not in re.sub(r'<div class="box".*?</div>', '', out, flags=re.S), (n, '틀의 글이 남음')
    os.makedirs('p/' + no, exist_ok=True)
    open('p/%s/index.html' % no, 'w', encoding='utf-8').write(out)
    shutil.copy(sdir + '/photo.jpg', 'p/%s/photo.jpg' % no)
    shutil.copy(sdir + '/video.mp4', 'p/%s/video.mp4' % no)
    pages.append({"no": no, "title": plain, "kind": "사진 + 영상", "photo": "photo.jpg", "locked": False})
    marked += ['p/%s/photo.jpg' % no, 'p/%s/video.mp4' % no]
    print(no, '←', '1권 %d번' % n, plain)

json.dump(pages, open('pages.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
json.dump(sorted(set(marked)), open('tools/watermarked.json', 'w'), indent=0)
