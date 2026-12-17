"""이전 최종 목록 CSV 와 이번 결과 합치기."""
import unittest

import pandas as pd

import merge_csv as M


def frame(rows):
    return pd.DataFrame(rows)


PREV = frame([{'집기명': '의자', '제조사': '톤', '개수': 4, '모델명': '체어 14', '연식(년)': '3',
               '개당 예상 중고가 (원)': 84000, '수량별 참고 가치 (원)': 336000},
              {'집기명': '재고·소모품 묶음 (컵 3)', '개수': 1, '근거': '총액 제외'}])
CUR = frame([{'집기명': '의자', '제조사': '톤', '개수': 2, '모델명': '체어 14', '연식(년)': '3',
              '개당 예상 중고가 (원)': 84000, '수량별 참고 가치 (원)': 168000},
             {'집기명': '제빙기', '제조사': '카이저', '개수': 1, '모델명': 'IMK-3051', '연식(년)': '',
              '개당 예상 중고가 (원)': 400000, '수량별 참고 가치 (원)': 400000}])


class MergeTest(unittest.TestCase):
    def roundtrip(self, df):
        return M.read_previous(df.to_csv(index=False).encode('utf-8-sig'))

    def test_keep_rows_with_source(self):
        m = M.merge(self.roundtrip(PREV), CUR)
        self.assertEqual(list(m['출처'][:3]), ['이전 CSV', '이번 분석', '이번 분석'])
        self.assertEqual(M.total(m), 336000 + 168000 + 400000)  # 재고 묶음 제외

    def test_combine_same(self):
        m = M.merge(self.roundtrip(PREV), CUR, combine_same=True)
        chair = m[m['집기명'] == '의자'].iloc[0]
        self.assertEqual((chair['개수'], chair['수량별 참고 가치 (원)']), (6, 504000))
        self.assertEqual(chair['출처'], '이전 CSV + 이번 분석')

    def test_chain_keeps_old_source(self):
        once = M.merge(self.roundtrip(PREV), CUR)
        twice = M.merge(self.roundtrip(once), CUR.iloc[:1])
        self.assertIn('이번 분석', set(twice['출처'][:3]))  # 이전 합본의 출처 유지
        self.assertEqual(len(twice), len(once) + 1)

    def test_reject_other_csv(self):
        with self.assertRaises(ValueError):
            M.read_previous('a,b\n1,2\n'.encode('utf-8'))


if __name__ == '__main__':
    unittest.main()
