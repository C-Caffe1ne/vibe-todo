# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 작업 규칙

- 사용자는 코딩 초보자입니다. 설명은 쉬운 한국어로 해 주세요.
- 코드에는 한국어 주석을 달아 주세요.
- 새 패키지를 설치하기 전에 왜 필요한지 먼저 설명해 주세요.
- 파이썬 실행은 `uv run`, 패키지 설치는 `uv add`를 사용하세요.
- 사용자 입력을 받는 프로그램(예: `input()` 사용)은 직접 실행하지 말고, 사용자가 실행할 명령어만 알려 주세요.
- 커밋 메시지는 한국어로, 무엇을 했는지 한 줄로 써 주세요.
- 기능이 완성되고 동작을 확인하면 커밋할지 사용자에게 물어봐 주세요.

## 프로젝트 현황

터미널에서 메뉴로 조작하는 할 일 관리 프로그램입니다. 런타임 의존성은 `rich`(목록을 표·색깔로 출력)뿐입니다. 테스트, 린터, 포매터는 아직 설정되지 않았습니다. `README.md`에는 프로그램 소개, 기능, uv 설치·실행 방법이 있으니 기능이 바뀌면 함께 고쳐 주세요. 구조가 바뀌면 이 파일을 업데이트하세요.

### 기능

`uv run main.py`로 실행하면 메뉴가 반복해서 나옵니다.

1. 목록 보기: `rich` 표(번호 / 상태 / 할 일)로 출력합니다. 완료된 항목은 상태가 초록색 "완료"로 표시됩니다.
2. 추가: 제목을 입력받아 추가합니다. 빈 제목은 무시합니다.
3. 완료: 번호를 입력받아 해당 항목을 완료 처리합니다.
4. 삭제: 번호를 입력받아 해당 항목을 지웁니다.
5. 종료
6. 검색: 검색어를 입력받아 제목에 그 글자가 들어간 할 일만 표로 보여 줍니다. 영어 대소문자는 구분하지 않고, 번호는 원래 목록의 번호를 그대로 보여 줍니다(그 번호로 바로 완료·삭제 가능).

화면의 번호는 1부터 시작하고, 내부 리스트 위치는 0부터 시작합니다(`ask_number`에서 1을 빼서 변환). 잘못된 번호나 숫자가 아닌 입력은 안내 문구만 출력합니다.

### 파일 구조

- `main.py`: 프로그램 전체. 함수 구성은 `load_todos` / `save_todos`(파일 읽기·쓰기), `show_todos`(표 출력, 보여 줄 번호와 표 제목을 따로 받을 수 있음), `add_todo` / `complete_todo` / `delete_todo` / `search_todos`(메뉴 동작), `ask_number`(번호 입력 검사), `main`(메뉴 반복)입니다.
- `todos.json`: 할 일 데이터. 개인 데이터라 `.gitignore`로 Git에서 제외합니다(`todos.broken.json`도 마찬가지).
- `pyproject.toml`, `uv.lock`: 프로젝트 설정과 의존성 고정 파일.

### 데이터 저장 방식 (`todos.json`)

- 위치는 `main.py`와 같은 폴더입니다(`Path(__file__).parent` 기준이라 어디서 실행해도 같은 파일을 씁니다).
- 형식은 할 일 객체의 리스트이며, 각 객체는 `title`(문자열)과 `done`(true/false)을 가집니다.

  ```json
  [
    {"title": "장보기", "done": false}
  ]
  ```

- 추가·완료·삭제를 할 때마다 바로 저장합니다(UTF-8, 한글 그대로, 들여쓰기 2칸).
- 파일이 없으면 빈 목록으로 시작합니다. 내용이 깨져 있으면 `todos.broken.json`으로 이름을 바꿔 보관한 뒤 빈 목록으로 시작합니다.
- 할 일 제목은 `rich` 꾸밈 기호로 해석되지 않도록 `Text`로 감싸 출력합니다.

## 도구

- Python 버전은 **3.15**로 고정되어 있습니다 (`.python-version`, `pyproject.toml`의 `requires-python = ">=3.15"`).
- 의존성은 **uv**로 관리합니다 (`uv.lock`은 커밋 대상이고, `.venv/`는 로컬 전용이며 gitignore 처리되어 있습니다).

## 명령어

```sh
uv run main.py          # 앱 실행
uv add <package>        # 런타임 의존성 추가
uv add --dev <package>  # 개발용 의존성 추가 (예: pytest, ruff)
uv sync                 # uv.lock 기준으로 가상환경 설치/갱신
```

아직 테스트나 린트 명령어는 없습니다. pytest를 추가하면 `uv run pytest`로 실행하고, 단일 테스트는 `uv run pytest path/to/test_file.py::test_name`으로 실행합니다.
