"""이전에 내려받은 최종 목록 CSV + 이번 분석 결과 → 합친 최종 CSV (서버 저장·로그인 없이 여러 번 분석한 결과 누적)."""
from __future__ import annotations

import io

import pandas as pd

KEY_COLS = ['집기명', '제조사', '모델명', '연식(년)']
VALUE_COL = '수량별 참고 가치 (원)'
UNIT_COL = '개당 예상 중고가 (원)'
BUNDLE_MARK = '총액 제외'


def read_previous(data: bytes) -> pd.DataFrame:
    """이어가게 최종 목록 CSV 읽기. 집기명·개수가 없으면 이어가게 파일이 아님."""
    frame = pd.read_csv(io.BytesIO(data), encoding='utf-8-sig', dtype=str, keep_default_na=False)
    if not {'집기명', '개수'} <= set(frame.columns):
        raise ValueError('이어가게에서 내려받은 최종 목록 CSV가 아닙니다 (집기명·개수 열 없음).')
    return frame


def _numeric(frame):
    out = frame.copy()
    for col in ('개수', UNIT_COL, VALUE_COL):
        if col in out:
            out[col] = pd.to_numeric(out[col].astype(str).str.replace(',', ''), errors='coerce')
    return out


def merge(previous: pd.DataFrame, current: pd.DataFrame, combine_same=False) -> pd.DataFrame:
    """이전 행은 출처 유지(없으면 '이전 CSV'), 이번 행은 '이번 분석'. combine_same 이면 같은 물품끼리 개수를 더한다."""
    prev = _numeric(previous)
    if '출처' not in prev:
        prev['출처'] = '이전 CSV'
    cur = _numeric(current).assign(출처='이번 분석')
    merged = pd.concat([prev, cur], ignore_index=True)
    is_bundle = merged.get('근거', pd.Series([''] * len(merged))).astype(str).eq(BUNDLE_MARK)
    items, bundles = merged[~is_bundle].copy(), merged[is_bundle].copy()
    if combine_same:
        keys = [c for c in KEY_COLS if c in items]
        items[keys] = items[keys].fillna('').astype(str)
        agg = {'개수': 'sum', UNIT_COL: 'first', '출처': lambda s: ' + '.join(dict.fromkeys(map(str, s)))}
        agg.update({c: 'first' for c in items.columns if c not in keys and c not in agg})
        items = items.groupby(keys, as_index=False, sort=False).agg(agg)
    if UNIT_COL in items:
        items[VALUE_COL] = items[UNIT_COL] * items['개수']
    return pd.concat([items, bundles], ignore_index=True)


def total(frame: pd.DataFrame) -> int:
    rows = frame[~frame.get('근거', pd.Series([''] * len(frame))).astype(str).eq(BUNDLE_MARK)]
    return int(pd.to_numeric(rows.get(VALUE_COL), errors='coerce').fillna(0).sum()) if VALUE_COL in rows else 0


def section(current: pd.DataFrame):
    """최종 견적 화면: 이전 CSV 를 올리면 이번 결과와 합친 표·합계·CSV 를 보여 준다."""
    import streamlit as st
    with st.expander('이전에 내려받은 목록과 합치기'):
        st.caption('예전에 분석해서 내려받은 \'이어가게_최종목록.csv\'를 올리면 이번 결과와 합쳐 하나의 최종 목록으로 만듭니다. '
                   '같은 매장을 여러 사진으로 나눠 분석할 때 쓰세요. 여러 번 반복해서 합칠 수 있습니다.')
        file = st.file_uploader('이전 최종 목록 CSV', type=['csv'], key='merge_prev_csv')
        if file is None:
            return
        try:
            previous = read_previous(file.getvalue())
        except Exception as exc:
            st.error(str(exc) if isinstance(exc, ValueError) else 'CSV를 읽을 수 없습니다. 이어가게에서 내려받은 파일인지 확인해 주세요.')
            return
        combine = st.checkbox('같은 물품(집기명·제조사·모델명·연식이 같음)은 개수를 합치기', value=False,
                              help='같은 물건이 두 사진에 모두 찍혔다면 합치지 말고 아래 표에서 중복을 확인하세요.')
        merged = merge(previous, current, combine)
        st.markdown(f"**합친 목록 참고 가치 합계: {total(merged):,}원** (이전 {len(previous)}행 + 이번 {len(current)}행)")
        st.dataframe(merged, hide_index=True, use_container_width=True,
                     column_config={UNIT_COL: st.column_config.NumberColumn(format='localized'),
                                    VALUE_COL: st.column_config.NumberColumn(format='localized')})
        st.caption('같은 물건이 여러 사진에 함께 찍혔으면 두 번 세어졌을 수 있습니다. \'출처\' 열을 보고 확인해 주세요.')
        st.download_button('합친 최종 목록 CSV 내려받기', merged.to_csv(index=False).encode('utf-8-sig'),
                           file_name='이어가게_최종목록_합본.csv', mime='text/csv', key='merge_download')
