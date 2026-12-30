#!/usr/bin/env python3
"""쉬운말 책의 숫자를 장부(data/worldview.json)와 대조한다.

  python3 easy-report/check.py          검사만 (문제가 있으면 종료 코드 1)
  python3 easy-report/check.py --write  9장의 '숫자 전체 보기' 표를 장부에서 다시 만든다

보는 것: 숫자, 없앤 값, 안전 안내, 개수, 원문과 어긋난 적이 있는 문구.
보지 못하는 것: 뜻이 제대로 옮겨졌는지. 그건 사람이 원문과 나란히 읽어야 한다.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = json.load(open(os.path.join(ROOT, 'data/worldview.json'), encoding='utf-8'))
LEDGER = {**D['credences'], **D['extension_credences']}
AX = {a['n']: a for a in D['axioms']}
START, END = '<!-- 숫자표 시작 (check.py --write 로 생성) -->', '<!-- 숫자표 끝 -->'

# 장부 키의 앞부분 → 쉬운말, 틀 평가 여부. 순서는 책의 장 순서.
NAMES = [
 ('주파수 = 조건부', '나를 확률 목록으로 본다', 1),
 ('생성적 존재론 — 기술의', '확률은 서술의 도구다', 1),
 ('생성적 존재론 — 형이상학적', '세상의 밑바탕이 확률로 되어 있다', 0),
 ('이야기 = 분포의', '이야기는 확률 목록을 한꺼번에 고치는 손잡이다', 0),
 ('서사 개입의 효능', '글쓰기·이야기 고치기가 실제로 효과가 있다', 0),
 ('매캐덤스 3층', '기질·규칙·이야기의 세 층은 매캐덤스 이론과 닮았다', 1),
 ('알로스타시스', '몸은 필요를 미리 예측해 조절한다', 0),
 ('몸↔분포', '몸과 확률 목록은 서로 영향을 준다', 0),
 ('0층 우선', '고칠 때는 몸부터 챙긴다', 0),
 ('단어 = 분포', '단어는 여럿이 나눠 쓰는 압축 코드다', 0),
 ('압축 계층', '확률 목록 → 단어 → 이야기 → 제도로 압축이 이어진다', 0),
 ('시간 2단계', '근본에서는 안 흘러도 행동하는 사람에게는 시간이 흐른다', 1),
 ('성장 블록', '과거는 굳었고 지금의 가장자리만 자란다', 0),
 ('시뮬레이션', '시뮬레이션 우주·반복되는 우주·양자 기제', 0),
 ('분포 편집 기제', 'if-then 규칙으로 확률 목록을 고칠 수 있다', 0),
 ('양립가능론적', '정해진 세상에서도 자유롭다고 말할 수 있다', 1),
 ('발산/수렴', '넓히기와 고르기는 온도의 높고 낮음이다', 0),
 ('부화 효과', '문제를 잠시 내려놓으면 풀리기도 한다', 0),
 ('창의성 = 온도', '창의성은 온도를 스스로 조절하는 일이다', 0),
 ('편집 능력의 사회적', '교육의 목적은 편집 능력을 물려주는 것이다', 0),
 ('비계·자기결정성', '알맞게 돕고 물러나면 능력이 자란다', 0),
 ('부트스트랩', '스스로를 고치는 능력은 사람에게서 건네받는다 (M2)', 0),
 ('유한성의 재해석', '죽음은 편집의 끝이자 가치의 조건이다', 0),
 ('운명애 루프', '회복 가능한 실패까지 긍정하면 자기방해가 준다 (M1)', 0),
 ('운명애의 관할', '되돌릴 수 없는 실패는 긍정이 아니라 회피의 대상이다', 0),
 ('펜듈럼의', '펜듈럼은 사회과학으로 설명할 수 있다', 0),
 ('2차 경유', '남을 바꿀 때는 상대의 편집 능력을 거쳐야 한다', 0),
 ('주권+연민', '편집 능력 존중과 연민, 두 기둥의 실천 지침', 0),
 ('단일 윤리', '윤리는 하나의 원칙에서 논리적으로 나온다', 0),
 ('LLM = 생성적', '대화하는 AI는 확률 목록의 실제 사례다', 1),
 ('현 LLM의', '지금의 AI는 스스로를 고치지 못한다', 0),
 ('미켈란젤로', '연인은 서로를 이상적인 모습 쪽으로 조각한다', 0),
 ('사랑의 규범적', '사랑은 서로의 편집을 돕는 약속이다', 0),
 ('제도 경로', '제도에는 관성이 있다', 0),
 ('임계 전환', '사회는 어느 지점을 넘으면 급히 바뀐다', 0),
 ('스케일 불변성', '개인과 문명에 같은 무늬가 반복된다', 0),
 ('신점의 초자연적', '무당에게 초자연적 감지 능력이 있다', 0),
 ('신점 = 숙련된', '신점은 사람을 읽는 기술과 말의 개입이다', 0),
 ('무속 의례', '굿 같은 의례에는 심리적 효과가 있다', 0),
 ('경로 > 기대값', '평균보다 내가 걷는 한 길이 중요하다', 0),
 ('마태 효과', '가진 사람이 더 받는다', 0),
 ('도파민', '도파민은 예상이 빗나간 정도를 알린다', 0),
 ('중독 = 편집', '중독은 편집의 납치다', 1),
 ('회복 = 편집', '회복은 편집 기반을 다시 세우는 일이다', 0),
 ('놀이 = 안전한', '놀이는 안전하게 하는 뜨거운 탐색이다', 0),
 ('의례 = 정밀도', '의례는 무엇이 중요한지를 함께 맞춘다', 0),
 ('안전한 고온', '탐색은 놀이터에서, 실행은 현실에서', 0),
 ('트라우마 = 단일', '트라우마는 한 번의 지나친 각인이다', 1),
 ('학습률 축', '강하게 깨어 있을수록 빨리 새겨진다', 0),
 ('외상 후 성장', '상처 뒤에 성장하는 사람도 있다', 0),
 ('꿈 = 오프라인', '꿈은 잠든 채 하는 뜨거운 탐색이다', 0),
 ('편집 4상태', '편집에는 네 가지 상태가 있다', 0),
 ('명상 = 사전분포', '명상은 "나"라는 예측을 느슨하게 한다', 0),
 ('정밀도 전 범위', '확신의 정도는 "나"까지 조절할 수 있다', 0),
 ('미 = 최적', '아름다움은 알맞은 만큼의 놀람이다', 0),
 ('놀람 축', '트라우마와 아름다움은 한 축의 양끝이다', 1),
 ('감정 = 예측오차', '감정은 기대에서 벗어난 정도를 알린다', 0),
 ('정서 조절', '감정 조절은 확신의 정도를 다시 맞추는 일이다', 0),
 ('계기판 원리', '감정은 계기판이다', 0),
 ('의미 = 상위', '의미는 스스로 정한 방향이다', 0),
 ('자기 초월', '나를 넘어선 목표가 더 튼튼하다', 0),
 ('형식만 제공', '이 책은 의미의 내용을 정해 주지 않는다', 0),
 ('주파수의 독립적', '확률 목록은 기존 성격 점수보다 조금 더 잘 맞힌다', 0),
 ('개입 프레임', '확률 목록은 바꾸기에 더 좋은 손잡이다', 1),
 ('Ω₇-내부', '이 책의 전제에서는 "마땅히 벌받을 책임"을 세울 수 없다', 0),
 ('Ω₇-일반', '그런 책임은 누구에게도 성립하지 않는다', 0),
]

def key(prefix):
    hit = [k for k in LEDGER if k.startswith(prefix)]
    assert len(hit) == 1, (prefix, hit)
    return hit[0]

def val(prefix):
    return LEDGER[key(prefix)]['value']

def table():
    rows = ['| 주장 | 지금 값 | 지나온 값 |', '|---|---|---|']
    for p, plain, frame in NAMES:
        e = LEDGER[key(p)]
        path = []
        for h in e.get('history', []):
            v = h.get('value')
            if v is not None and (not path or path[-1] != v):
                path.append(v)
        now = e['value']
        shown = '값 없음' if now is None else f'틀 평가 {now}' if frame else f'{now}%'
        trail = ' → '.join(map(str, path)) if len(path) > 1 or now is None else '변동 없음'
        if now is None:
            trail += ' → 없앰'
        rows.append(f'| {plain} | {shown} | {trail} |')
    return '\n'.join(rows)

def read(f):
    return open(os.path.join(ROOT, f), encoding='utf-8').read()

def main():
    trial = os.path.join(HERE, '10-TRIAL.md')
    txt = read('easy-report/10-TRIAL.md')
    if '--write' in sys.argv:
        a, b = txt.index(START) + len(START), txt.index(END)
        open(trial, 'w', encoding='utf-8').write(txt[:a] + '\n\n' + table() + '\n\n' + txt[b:])
        txt = read('easy-report/10-TRIAL.md')

    bad = []
    need = lambda ok, msg: None if ok else bad.append(msg)
    files = sorted(f for f in os.listdir(HERE) if re.match(r'\d\d-.*\.md$', f) and f != '00-INDEX.md')
    ch = {f: re.sub(r'<!--.*?-->', '', read('easy-report/' + f), flags=re.S) for f in files}
    book = '\n'.join(ch.values())

    # 1. 표가 장부와 같고, 장부의 모든 항목이 표에 있는가
    used = {key(p) for p, _, _ in NAMES}
    need(used == set(LEDGER), f'표에 없는 장부 항목: {set(LEDGER) - used}')
    need(START in txt and table() in txt, '9장 숫자표가 장부와 다름 → check.py --write 실행')

    # 2. 본문에 박힌 값이 장부의 지금 값과 같은가
    anchors = [
     ('02-CLOUD.md', '틀 평가 {}**입니다. 처음에는 85', '생성적 존재론 — 기술의'),
     ('02-CLOUD.md', '나를 확률 분포로 본다, 틀 평가 {}', '주파수 = 조건부'),
     ('02-CLOUD.md', '확률을 바꿀 수 있다, {}%', '분포 편집 기제'),
     ('03-LAYERS.md', '65%로 낮췄습니다'.replace('65', '{}'), '서사 개입의 효능'),
     ('04-TIME.md', '이 책이 택한 답 (틀 평가 {})', '시간 2단계'),
     ('05-FREEDOM.md', '현재 확신도 {}%', '분포 편집 기제'),
     ('05-FREEDOM.md', '틀 평가 {}만', '양립가능론적'),
     ('06-AMORFATI.md', '확신도 {}%, 아직 시험하지 않은 가설(M1)', '운명애 루프'),
     ('06-AMORFATI.md', '가치가 발생하는 조건입니다.** (확신도 {}%)', '유한성의 재해석'),
     ('07-RELATIONS.md', '실천 지침으로서의 확신도는 {}%', '주권+연민'),
     ('08-APPENDIX.md', '틀 평가 {}이고', '중독 = 편집'),
     ('08-APPENDIX.md', '과도한 각인이다"는 틀 평가 {}', '트라우마 = 단일'),
     ('08-APPENDIX.md', '보는 틀입니다(틀 평가 {})', '놀람 축'),
     ('09-EMOTION.md', '요약해서 알려주는 신호입니다.** (확신도 {}%)', '감정 = 예측오차'),
     ('09-EMOTION.md', '최상위 설정입니다.** (확신도 {}%)', '의미 = 상위'),
     ('10-TRIAL.md', '크지 않았습니다(확신도 {}%)', '주파수의 독립적'),
     ('11-OPEN.md', '조건에서의 확신도는 {}%', 'Ω₇-내부'),
     ('11-OPEN.md', '일반적으로 말하는 것은 {}%', 'Ω₇-일반'),
     ('12-PROTOCOL.md', '근거 확신도 {}%', '분포 편집 기제'),
    ]
    for f, pat, p in anchors:
        need(pat.format(val(p)) in ch[f], f'{f}: "{pat.format(val(p))}" 없음 (장부 값 {val(p)})')
    for n in ('I', 'II', 'III', 'V', 'VIII'):
        roman = {'I': 'Ⅰ', 'II': 'Ⅱ', 'III': 'Ⅲ', 'V': 'Ⅴ', 'VIII': 'Ⅷ'}[n]
        need(re.search(rf'\| {roman} .*\| 틀 평가 {AX[n]["credence"]} \|', ch['10-TRIAL.md']), f'공리 {n} 값 불일치')
    need(re.search(rf'\| Ⅳ .*\| 확신도 {AX["IV"]["credence"]}% \|', ch['10-TRIAL.md']), '공리 IV 값 불일치')

    # 3. 틀 평가에는 %를 붙이지 않는다
    for f, t in ch.items():
        for m in re.finditer(r'틀 평가\s*\d+\s*%', t):
            bad.append(f'{f}: 틀 평가에 %가 붙음 "{m.group()}"')

    # 4. 안전 안내
    p = ch['12-PROTOCOL.md']
    for s in ('2주 이상', '전문가', '1577-0199', '109'):
        need(s in p, f'12-PROTOCOL.md: 안전 안내 "{s}" 없음')
    first_step = p.find('0단계')
    need(0 < p.find('2주 이상') < first_step, '12-PROTOCOL.md: 안전 안내가 0단계보다 뒤에 있음')

    # 5. 개수
    appendix = read('SYNTHESIS.md')
    need(len(D['connections']) == 44 == len(re.findall(r'^\| #\d+ \|', ch['10-TRIAL.md'], re.M)), '연결 44개 불일치')
    need(all(f'| {x["id"]} ' in ch['10-TRIAL.md'] for x in D['registered_predictions']), '예측 표 누락')
    need('열려 있는 문제 17개' in ch['10-TRIAL.md'] and '모두 17개' in ch['11-OPEN.md'], '열린 문제 개수 불일치')
    need('열린 17' in read('README.md') and '| 32 |' in appendix, '원본 등재부의 열린 문제 개수가 바뀜')
    need(f'총 {D["meta"]["last_cycle"]}회차' in ch['10-TRIAL.md'], '회차 수 불일치')

    # 6. 한 번 틀렸던 문구가 돌아오지 않았는가
    for s in ('셋 다, 각자, 독립적으로', '무손실·무변형', '서로 다른 학문이 각자 따로 도달'):
        need(s not in book, f'되돌아온 문구: "{s}"')

    print('\n'.join('✗ ' + b for b in bad) or f'통과 — 장부 항목 {len(NAMES)}개, 본문 값 {len(anchors) + 6}곳, 안전 안내, 개수, 금지 문구')
    return 1 if bad else 0

sys.exit(main())
