"""주제를 잠근다: 페이지·사진·영상을 main에서 내리고 미리보기 사진만 남긴다.
사용: python3 tools/lock_pages.py 019 045   (시작 번호, 끝 번호 — 저장소 맨 위 폴더, main 가지에서 실행)
먼저 지금 상태 전체를 vault 가지에 보관해 둔 뒤 내리므로, 나중에 tools/open_page.py 로 다시 열 수 있다.
실행 뒤: main 커밋 → vault 와 main 을 차례로 올린다."""
import glob, json, os, subprocess, sys
a, b = int(sys.argv[1]), int(sys.argv[2])
assert subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True).stdout.strip() == '', '커밋 안 된 변경이 있음'
subprocess.run(['git', 'branch', '-f', 'vault', 'HEAD'], check=True)
pages = json.load(open('pages.json', encoding='utf-8'))
done = []
for p in pages:
    if a <= int(p['no']) <= b and not p.get('locked'):
        assert os.path.exists('p/%s/thumb.jpg' % p['no']), p['no']
        for f in glob.glob('p/%s/*' % p['no']):
            if os.path.basename(f) != 'thumb.jpg':
                subprocess.run(['git', 'rm', '-q', f], check=True)
        p['locked'] = True
        done.append(p['no'])
json.dump(pages, open('pages.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
subprocess.run([sys.executable, 'tools/build_index.py'], check=True)
print('잠금:', done[0] if done else '-', '~', done[-1] if done else '-', len(done), '개')
