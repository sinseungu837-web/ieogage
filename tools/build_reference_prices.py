"""팀 시세 CSV(cafe_ultimate_verified_db.csv 형식) → data/reference_prices.csv.

사용: python tools/build_reference_prices.py <팀 CSV> data/reference_prices.csv
- '공식/참고 URL 패턴' 열은 실제 주소가 아니어서(95개 중 86개가 열리지 않음) 저장하지 않는다.
- '중고거래 불가'·'1만원 이하' 처럼 범위가 아닌 행은 제외한다. 실거래 단일값('120만원')은 하한=상한.
"""
import csv
import re
import sys

SRC, DST = sys.argv[1], sys.argv[2]
ITEM = {'에스프레소 머신': '에스프레소 머신', '커피 그라인더': '커피 그라인더', '상업용 블렌더': '블렌더', '제빙기': '제빙기',
        '테이블 냉장고': '업소용 냉장고', '수직형 냉장고': '업소용 냉장고', '쇼케이스': '쇼케이스 냉장고',
        '상업용 오븐': '오븐', '콤비 오븐': '오븐', '디스펜서': '온수기', '식기세척기': '식기세척기',
        '포스기': '포스기', '키오스크': '키오스크', '메뉴보드': '디지털 메뉴보드', '에어컨': '에어컨',
        '스피커': '스피커', '카페 의자': '의자', '카페 테이블': '테이블', '작업대': '작업대', '싱크대': '싱크대',
        '조명': '조명', '수직형 냉동고': '업소용 냉장고', '스탠드 믹서': '스탠드 믹서', '영수증 프린터': '영수증 프린터',
        '태블릿/메뉴판': '태블릿', '진동벨': '진동벨', '전자레인지': '전자레인지', '와플/크로플 메이커': '와플 메이커'}
KO_ALIAS = {'라마르조꼬': 'La Marzocco', '빅토리아 아두이노': 'Victoria Arduino', '누오바 시모넬리': 'Nuova Simonelli',
            '키스반더웨스턴': 'Kees van der Westen', '말코닉': 'Mahlkonig', '안핌': 'ANFIM', '메저': 'Mazzer', '피오렌자토': 'Fiorenzato',
            '바이타믹스': 'Vitamix', '블렌텍': 'Blendtec', '해밀턴비치': 'Hamilton Beach', '호시자키': 'Hoshizaki', '브레마': 'Brema',
            '카이저': 'Kaiser', '스타리온': 'Starion', '우성': 'Woosung', '터보에어': 'Turbo Air', '세경': 'Sekyung', '나이스': 'Nice',
            '마르코': 'Marco', '그랜드우성': 'Grand Woosung', '오케이포스': 'OKPOS', '삼성전자': 'Samsung', 'LG전자': 'LG',
            '이케아': 'IKEA', '프리츠한센': 'Fritz Hansen', '루이스폴센': 'Louis Poulsen'}
SKIP = {'정수필터'}  # 중고거래 불가
SOURCE = '팀 조사 (전문 커뮤니티 장터·B2B 중고주방·개인 직거래 시세 종합)'

out, skipped = [], []
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')):
    cat = r['물품명'].strip()
    if cat in SKIP:
        skipped.append((cat, r['모델명'], '중고거래 불가'))
        continue
    if cat not in ITEM:
        raise SystemExit(f'알 수 없는 품목: {cat}')
    used = r['중고 시세 및 상태 기준']
    m = re.search(r'([\d.]+)(?:\s*~\s*([\d.]+))?\s*만원', used)
    if not m or '이하' in used:  # '1만원 이하' 같은 상한 표기는 범위가 아니어서 제외
        skipped.append((cat, r['모델명'], used))
        continue
    lo = int(float(m.group(1)) * 10000)
    hi = int(float(m.group(2) or m.group(1)) * 10000)  # 단일값(실거래 1건)은 하한=상한
    grade = (re.search(r'\((.*?)\)', used) or [None, ''])[1]
    raw = r['제조사'].strip()
    mm = re.match(r'^(.*?)\s*\((.*?)\)\s*$', raw)
    maker, alias = (mm.group(1), mm.group(2)) if mm and mm.group(2).isascii() else (raw, KO_ALIAS.get(raw, ''))
    out.append({'item': ITEM[cat], 'manufacturer': maker, 'maker_alias': alias, 'model': r['모델명'].strip(),
                'spec': r['규격(그룹 수·용량·사이즈)'].strip(), 'new_price': int(r['신품가 추정(원)']),
                'used_low': lo, 'used_high': hi, 'survey_sources': SOURCE,
                'note': f'상태 기준: {grade}' if grade else ''})

with open(DST, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
print(len(out), '행 저장 · 제외', skipped)
