#!/usr/bin/env python3
"""
🎯 나만의 퀴즈 게임 - Python과 Git 첫 발자국
마블/영화 주제의 퀴즈 게임

작성: 2026년 3월
Python 3.10+

모듈 구조:
    - Quiz: 개별 퀴즈 데이터와 로직을 담당하는 클래스
    - QuizGame: 게임 전체 흐름과 상태를 관리하는 클래스

사용 방법:
    python main.py

데이터 파일:
    state.json: 퀴즈와 최고 점수를 JSON으로 저장

참고사항:
    - 외부 라이브러리 불필요
    - Python 3.10 이상 필수
    - UTF-8 인코딩 권장
"""

import json
import os
from typing import List, Dict, Optional


class Quiz:
    """개별 퀴즈를 표현하는 클래스"""
    
    def __init__(self, question: str, choices: List[str], answer: int):
        """
        Args:
            question: 문제
            choices: 선택지 리스트 (4개)
            answer: 정답 (1-4)
        """
        self.question = question
        self.choices = choices
        self.answer = answer
    
    def display(self, quiz_number: int) -> None:
        """퀴즈를 화면에 출력"""
        print(f"\n{'-'*60}")
        print(f"[문제 {quiz_number}]")
        print(f"{self.question}\n")
        
        for i, choice in enumerate(self.choices, 1):
            print(f"  {i}. {choice}")
    
    def check_answer(self, user_answer: int) -> bool:
        """정답 검증"""
        return user_answer == self.answer
    
    def to_dict(self) -> Dict:
        """퀴즈를 딕셔너리로 변환 (JSON 저장용)"""
        return {
            "question": self.question,
            "choices": self.choices,
            "answer": self.answer
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Quiz':
        """딕셔너리로부터 Quiz 객체 생성"""
        return cls(
            question=data["question"],
            choices=data["choices"],
            answer=data["answer"]
        )


class QuizGame:
    """게임 전체를 관리하는 클래스"""
    
    STATE_FILE = "state.json"
    
    def __init__(self):
        """게임 초기화"""
        self.quizzes: List[Quiz] = []
        self.best_score: int = 0
        self.load_data()
    
    def load_data(self) -> None:
        """state.json에서 데이터 로드"""
        if os.path.exists(self.STATE_FILE):
            try:
                with open(self.STATE_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.quizzes = [Quiz.from_dict(q) for q in data.get("quizzes", [])]
                self.best_score = data.get("best_score", 0)
                
                if self.quizzes:
                    print(f"\n✅ 저장된 데이터를 불러왔습니다.")
                    print(f"   📌 퀴즈: {len(self.quizzes)}개, 최고점수: {self.best_score}점")
                else:
                    self._load_default_data()
            
            except json.JSONDecodeError as e:
                print(f"\n⚠️  JSON 파일 해석 오류. 기본 데이터로 복구합니다.")
                print(f"   오류: {str(e)[:50]}...")
                self._load_default_data()
            except (KeyError, ValueError) as e:
                print(f"\n⚠️  데이터 구조 오류. 기본 데이터로 복구합니다.")
                self._load_default_data()
        else:
            self._load_default_data()
    
    def _load_default_data(self) -> None:
        """기본 퀴즈 데이터 로드"""
        self.quizzes = [
            Quiz(
                "마블 시네마틱 유니버스에서 타노스가 모은 인피니티 스톤의 개수는?",
                ["4개", "5개", "6개", "7개"],
                3
            ),
            Quiz(
                "영화 '인터스텔라'의 주인공 구퍼의 직업은?",
                ["엔지니어", "파일럿", "과학자", "군인"],
                2
            ),
            Quiz(
                "한국 영화 '기생충'의 감독은?",
                ["박찬욱", "봉준호", "김기덕", "이창동"],
                2
            ),
            Quiz(
                "영화 '아바타'의 개봉 연도는?",
                ["2007년", "2008년", "2009년", "2010년"],
                3
            ),
            Quiz(
                "마블 영화 'Black Panther'의 주인공 국가는?",
                ["나미비아", "와칸다", "이집트", "나이지리아"],
                2
            ),
            Quiz(
                "'스타워즈'의 원작자는?",
                ["스티븐 스필버그", "조지 루카스", "크리스토퍼 놀란", "쿠엔틴 타란티노"],
                2
            ),
        ]
        print(f"\n📂 기본 퀴즈 데이터가 로드되었습니다. (퀴즈 {len(self.quizzes)}개)")
    
    def save_data(self) -> None:
        """state.json에 데이터 저장"""
        try:
            data = {
                "quizzes": [q.to_dict() for q in self.quizzes],
                "best_score": self.best_score
            }
            
            with open(self.STATE_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        except IOError as e:
            print(f"\n⚠️  데이터 저장 오류: {e}")
    
    def display_menu(self) -> None:
        """메뉴 화면 출력"""
        print("\n" + "="*60)
        print("        🎯 나만의 퀴즈 게임 🎯")
        print("="*60)
        print("  1️⃣  퀴즈 풀기")
        print("  2️⃣  퀴즈 추가")
        print("  3️⃣  퀴즈 목록")
        print("  4️⃣  점수 확인")
        print("  5️⃣  종료")
        print("="*60)
    
    def get_valid_menu_choice(self) -> Optional[int]:
        """메뉴 선택 입력 (유효성 검증)"""
        while True:
            try:
                choice = input("선택: ").strip()
                
                if not choice:
                    print("⚠️  입력이 비어있습니다. 1-5 사이의 숫자를 입력하세요.")
                    continue
                
                choice_num = int(choice)
                
                if 1 <= choice_num <= 5:
                    return choice_num
                else:
                    print("⚠️  범위 오류: 1-5 사이의 숫자를 입력하세요.")
            
            except ValueError:
                print("⚠️  입력 오류: 숫자를 입력하세요.")
            except (KeyboardInterrupt, EOFError):
                print("\n\n프로그램을 종료합니다.")
                self.save_data()
                exit()
    
    def play_quiz(self) -> None:
        """퀴즈 풀기"""
        if not self.quizzes:
            print("\n⚠️  등록된 퀴즈가 없습니다. 퀴즈를 추가해주세요.")
            return
        
        print(f"\n📝 퀴즈를 시작합니다! (총 {len(self.quizzes)}문제)")
        
        # 정답 개수 추적
        correct_count = 0
        
        # 각 퀴즈를 순회하며 출제
        for idx, quiz in enumerate(self.quizzes, 1):
            quiz.display(idx)
            
            while True:
                try:
                    answer = input("정답 입력: ").strip()
                    
                    if not answer:
                        print("⚠️  입력이 비어있습니다. 1-4 사이의 숫자를 입력하세요.")
                        continue
                    
                    answer_num = int(answer)
                    
                    if 1 <= answer_num <= 4:
                        break
                    else:
                        print("⚠️  범위 오류: 1-4 사이의 숫자를 입력하세요.")
                
                except ValueError:
                    print("⚠️  입력 오류: 숫자를 입력하세요.")
                except (KeyboardInterrupt, EOFError):
                    print("\n\n퀴즈를 중단합니다.")
                    self.save_data()
                    return
            
            if quiz.check_answer(answer_num):
                print("✅ 정답입니다!")
                correct_count += 1
            else:
                print(f"❌ 오답입니다. 정답은 {quiz.answer}번입니다.")
        
        # 결과 계산
        total_questions = len(self.quizzes)
        score = int((correct_count / total_questions) * 100) if total_questions > 0 else 0
        
        print("\n" + "="*60)
        print(f"🏆 결과: {total_questions}문제 중 {correct_count}문제 정답! ({score}점)")
        
        # 최고 점수 업데이트
        if correct_count > self.best_score:
            self.best_score = correct_count
            print(f"🎉 새로운 최고 점수입니다! ({correct_count}/{total_questions})")
            self.save_data()
        
        print("="*60)
    
    def add_quiz(self) -> None:
        """퀴즈 추가"""
        print("\n📌 새로운 퀴즈를 추가합니다.\n")
        
        try:
            question = input("문제를 입력하세요: ").strip()
            if not question:
                print("⚠️  문제를 입력해주세요.")
                return
            
            choices = []
            for i in range(1, 5):
                choice = input(f"선택지 {i}: ").strip()
                if not choice:
                    print(f"⚠️  선택지 {i}을(를) 입력해주세요.")
                    return
                choices.append(choice)
            
            while True:
                try:
                    answer_str = input("정답 번호 (1-4): ").strip()
                    
                    if not answer_str:
                        print("⚠️  입력이 비어있습니다. 1-4 사이의 숫자를 입력하세요.")
                        continue
                    
                    answer = int(answer_str)
                    
                    if 1 <= answer <= 4:
                        break
                    else:
                        print("⚠️  범위 오류: 1-4 사이의 숫자를 입력하세요.")
                
                except ValueError:
                    print("⚠️  입력 오류: 숫자를 입력하세요.")
            
            new_quiz = Quiz(question, choices, answer)
            self.quizzes.append(new_quiz)
            self.save_data()
            print(f"\n✅ 퀴즈가 추가되었습니다! (총 {len(self.quizzes)}개)")
        
        except (KeyboardInterrupt, EOFError):
            print("\n\n퀴즈 추가를 중단합니다.")
    
    def show_quiz_list(self) -> None:
        """퀴즈 목록 표시"""
        if not self.quizzes:
            print("\n⚠️  등록된 퀴즈가 없습니다.")
            return
        
        print(f"\n📋 등록된 퀴즈 목록 (총 {len(self.quizzes)}개)\n")
        print("-"*60)
        
        for idx, quiz in enumerate(self.quizzes, 1):
            print(f"[{idx}] {quiz.question}")
            print(f"    정답: {quiz.answer}번\n")
        
        print("-"*60)
    
    def show_best_score(self) -> None:
        """최고 점수 표시"""
        if self.best_score == 0:
            print("\n🏆 아직 퀴즈를 풀지 않았습니다.")
        else:
            total = len(self.quizzes)
            percentage = int((self.best_score / total * 100)) if total > 0 else 0
            print(f"\n{'='*60}")
            print(f"🏆 최고 점수: {self.best_score}점 ({total}문제 중 {self.best_score}문제 정답)")
            print(f"   정답률: {percentage}%")
            print(f"{'='*60}\n")
    
    def run(self) -> None:
        """게임 실행"""
        try:
            while True:
                self.display_menu()
                choice = self.get_valid_menu_choice()
                
                if choice == 1:
                    self.play_quiz()
                elif choice == 2:
                    self.add_quiz()
                elif choice == 3:
                    self.show_quiz_list()
                elif choice == 4:
                    self.show_best_score()
                elif choice == 5:
                    print("\n👋 프로그램을 종료합니다.")
                    self.save_data()
                    break
        
        except (KeyboardInterrupt, EOFError):
            print("\n\n⚠️  프로그램이 중단되었습니다.")
            self.save_data()


def main():
    """메인 함수"""
    game = QuizGame()
    game.run()


if __name__ == "__main__":
    main()
