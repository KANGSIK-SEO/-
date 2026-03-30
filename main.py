"""
Mini NPU Simulator
MAC (Multiply-Accumulate) 연산을 사용한 패턴 판별 시뮬레이터
"""

import json
import time
from typing import List, Tuple, Dict, Optional

# 상수 정의
EPSILON = 1e-9  # 부동소수점 오차 허용값
PERFORMANCE_REPEATS = 10  # 성능 측정 반복 횟수


class Pattern:
    """2차원 패턴/필터를 관리하는 클래스"""
    
    def __init__(self, matrix: List[List[int]]):
        """
        Args:
            matrix: 2차원 정수 배열 (높이 × 너비)
        """
        self.matrix = matrix
        self.height = len(matrix) if matrix else 0
        self.width = len(matrix[0]) if matrix else 0
    
    def get_size(self) -> int:
        """패턴의 크기 N (N×N)을 반환"""
        return self.height
    
    def get_value(self, row: int, col: int) -> int:
        """특정 위치의 값을 반환"""
        if 0 <= row < self.height and 0 <= col < self.width:
            return self.matrix[row][col]
        return 0
    
    def validate(self) -> Tuple[bool, str]:
        """패턴의 유효성을 검증"""
        if not self.matrix:
            return False, "빈 패턴입니다"
        
        if self.height != self.width:
            return False, f"정사각형 패턴이 아닙니다 ({self.height}×{self.width})"
        
        for row_idx, row in enumerate(self.matrix):
            if len(row) != self.width:
                return False, f"행 {row_idx}의 열 개수가 불일치합니다"
            for cell in row:
                if not isinstance(cell, (int, float)):
                    return False, f"숫자가 아닌 값이 있습니다: {cell}"
        
        return True, "유효한 패턴입니다"


class NPUSimulator:
    """Mini NPU 시뮬레이터"""
    
    def __init__(self):
        self.filters: Dict[str, Dict[str, Pattern]] = {}
        self.performance_data: Dict[int, List[float]] = {}  # 크기별 연산 시간
    
    def compute_mac(self, pattern: Pattern, filter_pattern: Pattern) -> Tuple[float, float]:
        """
        MAC 연산 수행
        
        Args:
            pattern: 입력 패턴
            filter_pattern: 필터 패턴
        
        Returns:
            (점수, 연산 시간(ms))
        """
        # 크기 확인
        if pattern.height != filter_pattern.height or pattern.width != filter_pattern.width:
            return 0.0, 0.0
        
        # 시간 측정 시작
        start_time = time.time()
        
        # MAC 연산: 각 위치의 값을 곱하고 모두 더하기
        score = 0.0
        for row in range(pattern.height):
            for col in range(pattern.width):
                score += pattern.get_value(row, col) * filter_pattern.get_value(row, col)
        
        # 시간 측정 종료
        elapsed_ms = (time.time() - start_time) * 1000
        
        return score, elapsed_ms
    
    def normalize_label(self, label: str) -> str:
        """
        라벨을 표준 형식으로 정규화
        '+' → 'Cross', 'x' → 'X'
        """
        label = label.strip().lower()
        if label in ['+', 'cross']:
            return 'Cross'
        elif label in ['x']:
            return 'X'
        else:
            return label.capitalize()
    
    def judge_pattern(self, score_a: float, score_b: float) -> str:
        """
        두 필터의 점수를 비교하여 판정
        
        Returns:
            'Cross' (A > B), 'X' (B > A), 'UNDECIDED' (동점)
        """
        diff = abs(score_a - score_b)
        
        if diff < EPSILON:
            return "UNDECIDED"
        elif score_a > score_b:
            return "Cross"
        else:
            return "X"
    
    def load_filters_from_json(self, filepath: str) -> Tuple[bool, str]:
        """
        JSON 파일에서 필터 로드
        
        Returns:
            (성공 여부, 메시지)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if 'filters' not in data:
                return False, "filters 키가 없습니다"
            
            self.filters = {}
            for size_key, size_filters in data['filters'].items():
                self.filters[size_key] = {}
                for label, matrix in size_filters.items():
                    pattern = Pattern(matrix)
                    valid, msg = pattern.validate()
                    if not valid:
                        return False, f"{size_key}/{label}: {msg}"
                    self.filters[size_key][label] = pattern
            
            return True, "필터 로드 완료"
        
        except FileNotFoundError:
            return False, f"파일을 찾을 수 없습니다: {filepath}"
        except json.JSONDecodeError as e:
            return False, f"JSON 파싱 오류: {str(e)}"
        except Exception as e:
            return False, f"오류 발생: {str(e)}"
    
    def mode_1_user_input(self):
        """모드 1: 사용자 입력 (3×3)"""
        print("\n" + "="*50)
        print("=== Mini NPU Simulator ===")
        print("="*50 + "\n")
        
        # 필터 A 입력
        print("[1] 필터 A 입력 (3줄, 공백으로 구분)")
        filter_a = self._input_pattern(3)
        if not filter_a:
            return
        
        # 필터 B 입력
        print("\n[2] 필터 B 입력 (3줄, 공백으로 구분)")
        filter_b = self._input_pattern(3)
        if not filter_b:
            return
        
        # 패턴 입력
        print("\n[3] 패턴 입력 (3줄, 공백으로 구분)")
        pattern = self._input_pattern(3)
        if not pattern:
            return
        
        # MAC 연산
        print("\n" + "-"*50)
        print("[4] MAC 연산 결과")
        print("-"*50)
        
        # 성능 측정 (반복 실행)
        scores_a = []
        scores_b = []
        times = []
        
        for _ in range(PERFORMANCE_REPEATS):
            score_a, elapsed_a = self.compute_mac(pattern, filter_a)
            score_b, elapsed_b = self.compute_mac(pattern, filter_b)
            scores_a.append(score_a)
            scores_b.append(score_b)
            times.append(elapsed_a + elapsed_b)
        
        avg_score_a = sum(scores_a) / len(scores_a)
        avg_score_b = sum(scores_b) / len(scores_b)
        avg_time = sum(times) / len(times)
        
        print(f"필터 A 점수: {avg_score_a}")
        print(f"필터 B 점수: {avg_score_b}")
        print(f"연산 시간(평균/{PERFORMANCE_REPEATS}회): {avg_time:.4f} ms")
        
        # 판정
        judgment = self.judge_pattern(avg_score_a, avg_score_b)
        print(f"판정: {judgment}")
        
        # 성능 분석표 출력
        print("\n" + "-"*50)
        print("[5] 성능 분석 (3×3)")
        print("-"*50)
        self._print_performance_table({3: avg_time})
    
    def mode_2_json_analysis(self, filepath: str = "data.json"):
        """모드 2: JSON 데이터 분석"""
        print("\n" + "="*50)
        print("=== Mini NPU Simulator ===")
        print("="*50 + "\n")
        
        # 필터 로드
        print("[1] 필터 로드")
        print("-"*50)
        success, msg = self.load_filters_from_json(filepath)
        if not success:
            print(f"❌ 오류: {msg}")
            return
        
        for size_key in self.filters:
            labels = ", ".join(self.filters[size_key].keys())
            print(f"✓ {size_key} 필터 로드 완료 ({labels})")
        
        # JSON에서 패턴 로드
        print("\n[2] 패턴 분석")
        print("-"*50)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            patterns_data = data.get('patterns', {})
        except Exception as e:
            print(f"❌ JSON 읽기 오류: {str(e)}")
            return
        
        results = {
            'total': 0,
            'pass': 0,
            'fail': 0,
            'failed_cases': []
        }
        
        performance_by_size = {}
        
        for pattern_key, pattern_info in patterns_data.items():
            results['total'] += 1
            
            # 크기 추출 (size_{N}_{idx} 형태)
            parts = pattern_key.split('_')
            if len(parts) < 2:
                print(f"- {pattern_key}: FAIL (형식 오류)")
                results['fail'] += 1
                results['failed_cases'].append((pattern_key, "패턴 키 형식 오류"))
                continue
            
            try:
                size_n = int(parts[1])
                size_key = f"size_{size_n}"
            except ValueError:
                print(f"- {pattern_key}: FAIL (크기 파싱 오류)")
                results['fail'] += 1
                results['failed_cases'].append((pattern_key, "크기 파싱 오류"))
                continue
            
            # 필터 확인
            if size_key not in self.filters:
                print(f"- {pattern_key}: FAIL (필터 '{size_key}' 없음)")
                results['fail'] += 1
                results['failed_cases'].append((pattern_key, f"필터 '{size_key}' 없음"))
                continue
            
            # 패턴 로드
            try:
                input_matrix = pattern_info['input']
                expected = self.normalize_label(pattern_info['expected'])
                pattern = Pattern(input_matrix)
            except Exception as e:
                print(f"- {pattern_key}: FAIL (패턴 로드 오류: {str(e)})")
                results['fail'] += 1
                results['failed_cases'].append((pattern_key, f"패턴 로드 오류: {str(e)}"))
                continue
            
            # 패턴 유효성 검증
            valid, msg = pattern.validate()
            if not valid:
                print(f"- {pattern_key}: FAIL ({msg})")
                results['fail'] += 1
                results['failed_cases'].append((pattern_key, msg))
                continue
            
            # 필터와 패턴 크기 확인
            if pattern.get_size() != size_n:
                print(f"- {pattern_key}: FAIL (크기 불일치: {pattern.get_size()}×{pattern.get_size()} vs {size_n}×{size_n})")
                results['fail'] += 1
                results['failed_cases'].append((pattern_key, "크기 불일치"))
                continue
            
            # MAC 연산
            filter_cross = self.filters[size_key]['Cross']
            filter_x = self.filters[size_key]['X']
            
            scores_cross = []
            scores_x = []
            times = []
            
            for _ in range(PERFORMANCE_REPEATS):
                score_cross, time_cross = self.compute_mac(pattern, filter_cross)
                score_x, time_x = self.compute_mac(pattern, filter_x)
                scores_cross.append(score_cross)
                scores_x.append(score_x)
                times.append(time_cross + time_x)
            
            avg_score_cross = sum(scores_cross) / len(scores_cross)
            avg_score_x = sum(scores_x) / len(scores_x)
            avg_time = sum(times) / len(times)
            
            # 성능 데이터 저장
            if size_n not in performance_by_size:
                performance_by_size[size_n] = []
            performance_by_size[size_n].append(avg_time)
            
            # 판정
            judgment = self.judge_pattern(avg_score_cross, avg_score_x)
            
            # 결과 출력
            print(f"- {pattern_key}")
            print(f"  Cross 점수: {avg_score_cross}")
            print(f"  X 점수: {avg_score_x}")
            print(f"  판정: {judgment} | expected: {expected} | ", end="")
            
            if judgment == expected:
                print("PASS ✓")
                results['pass'] += 1
            else:
                print("FAIL ✗")
                results['fail'] += 1
                if judgment == "UNDECIDED":
                    reason = f"동점 규칙 우위로 UNDECIDED 판정"
                else:
                    reason = f"판정 오류: {judgment} != {expected}"
                results['failed_cases'].append((pattern_key, reason))
        
        # 성능 분석 출력
        print("\n[3] 성능 분석 (평균/{회}회)".format(회=PERFORMANCE_REPEATS))
        print("-"*50)
        
        avg_times_by_size = {}
        for size_n, times in performance_by_size.items():
            avg_times_by_size[size_n] = sum(times) / len(times)
        
        self._print_performance_table(avg_times_by_size)
        
        # 결과 요약
        print("\n[4] 결과 요약")
        print("-"*50)
        print(f"총 테스트: {results['total']}개")
        print(f"통과: {results['pass']}개")
        print(f"실패: {results['fail']}개")
        
        if results['fail'] > 0:
            print("\n실패 케이스:")
            for case_name, reason in results['failed_cases']:
                print(f"  - {case_name}: {reason}")
    
    def _input_pattern(self, expected_size: int) -> Optional[Pattern]:
        """
        사용자로부터 패턴 입력받기
        
        Args:
            expected_size: 예상되는 패턴 크기 (N×N)
        
        Returns:
            Pattern 객체 또는 None (입력 오류)
        """
        matrix = []
        
        for row_idx in range(expected_size):
            while True:
                try:
                    line = input(f"행 {row_idx + 1}: ").strip()
                    if not line:
                        print(f"입력 오류: 공백이 아닌 값을 입력하세요")
                        continue
                    
                    values = [int(x) for x in line.split()]
                    if len(values) != expected_size:
                        print(f"입력 오류: {expected_size}개의 숫자를 입력하세요 (현재: {len(values)}개)")
                        continue
                    
                    matrix.append(values)
                    break
                except ValueError:
                    print(f"입력 오류: 각 줄에 정수를 공백으로 구분해 입력하세요")
        
        return Pattern(matrix)
    
    def _print_performance_table(self, avg_times_by_size: Dict[int, float]):
        """성능 분석 테이블 출력"""
        print(f"{'크기':<10} {'평균 시간(ms)':<15} {'연산 횟수(N²)':<15}")
        print("-"*40)
        
        for size in sorted(avg_times_by_size.keys()):
            avg_time = avg_times_by_size[size]
            operations = size * size
            print(f"{size}×{size:<6} {avg_time:.4f}{' '*9} {operations:<15}")


def main():
    """메인 함수"""
    simulator = NPUSimulator()
    
    while True:
        try:
            print("\n[모드 선택]")
            print("1. 사용자 입력 (3×3)")
            print("2. data.json 분석")
            print("3. 종료")
            
            choice = input("\n선택 (1-3): ").strip()
            
            if choice == '1':
                simulator.mode_1_user_input()
            elif choice == '2':
                simulator.mode_2_json_analysis()
            elif choice == '3':
                print("\n프로그램을 종료합니다.")
                break
            else:
                print("잘못된 선택입니다. 다시 시도하세요.")
        except EOFError:
            print("\n프로그램을 종료합니다.")
            break
        except KeyboardInterrupt:
            print("\n프로그램이 중단되었습니다.")
            break


if __name__ == "__main__":
    main()
