# 할 일 관리 프로그램
# 할 일 목록은 todos.json 파일에 저장되어, 프로그램을 껐다 켜도 남아 있습니다.

import json  # 파이썬 기본 도구: 리스트/딕셔너리를 JSON 글자로 바꾸거나 되돌림
from pathlib import Path  # 파이썬 기본 도구: 파일 경로를 쉽게 다룸

from rich.console import Console  # rich: 터미널에 색깔/꾸밈을 넣어 출력해 주는 도구
from rich.table import Table  # rich: 칸이 맞춰진 표를 만들어 주는 도구
from rich.text import Text  # rich: 글자를 꾸밈 기호 해석 없이 그대로 보여 줄 때 사용

# 화면에 rich 꾸밈을 출력할 때 쓰는 '출력 담당' 객체
console = Console()

# 저장 파일 위치: main.py와 같은 폴더의 todos.json
# (어느 폴더에서 실행하든 항상 같은 파일을 쓰도록 __file__ 기준으로 정합니다.)
TODO_FILE = Path(__file__).parent / "todos.json"


def load_todos():
    """todos.json에서 할 일 목록을 불러옵니다. 파일이 없으면 빈 목록을 돌려줍니다."""
    if not TODO_FILE.exists():
        return []
    try:
        text = TODO_FILE.read_text(encoding="utf-8")
        return json.loads(text)  # JSON 글자 -> 파이썬 리스트
    except json.JSONDecodeError:
        # 파일 내용이 깨져 있으면, 덮어써서 날아가지 않도록 이름을 바꿔 보관합니다.
        backup = TODO_FILE.with_name("todos.broken.json")
        TODO_FILE.replace(backup)
        print(f"todos.json 내용이 올바르지 않아 {backup.name}(으)로 옮겨 두고 빈 목록으로 시작합니다.")
        return []


def save_todos(todos):
    """할 일 목록을 todos.json에 저장합니다."""
    # ensure_ascii=False: 한글을 그대로 저장 / indent=2: 사람이 읽기 좋게 줄바꿈
    text = json.dumps(todos, ensure_ascii=False, indent=2)
    TODO_FILE.write_text(text, encoding="utf-8")


def show_todos(todos, numbers=None, title="할 일 목록"):
    """할 일 목록을 번호, 상태, 할 일 3칸짜리 표로 보여 줍니다.
    numbers: 각 할 일 옆에 보여 줄 번호 목록. 안 주면 1, 2, 3...을 붙입니다.
             (검색 결과처럼 일부만 보여 줄 때, 원래 번호를 그대로 보여 주려고 씁니다.)
    title: 표 맨 위에 보여 줄 제목."""
    if not todos:
        print("할 일이 없습니다.")
        return

    # 번호를 따로 받지 않았으면 1번부터 차례대로 붙입니다.
    if numbers is None:
        numbers = range(1, len(todos) + 1)

    # 표를 만들고, 맨 위 제목과 칸(열) 이름을 정합니다.
    table = Table(title=title)
    table.add_column("번호", justify="right")  # 숫자는 오른쪽 정렬
    table.add_column("상태", justify="center")  # 상태는 가운데 정렬
    table.add_column("할 일")

    # zip(numbers, todos): 번호와 할 일을 짝지어 하나씩 꺼냅니다.
    for number, todo in zip(numbers, todos):
        if todo["done"]:
            # [green]...[/green]: 이 사이 글자를 초록색으로 칠하라는 rich 표시
            status = "[green]완료[/green]"
        else:
            status = "미완료"
        # 표에 한 줄(행)을 추가합니다. 칸에는 글자만 넣을 수 있어서 번호를 str()로 바꿉니다.
        # 할 일 제목에 [ ] 가 들어가면 색깔 표시로 잘못 읽힐 수 있어서,
        # 제목은 Text로 감싸 사용자가 쓴 글자 그대로 보여 줍니다.
        table.add_row(str(number), status, Text(todo["title"]))

    console.print(table)  # 완성된 표를 화면에 출력


def add_todo(todos):
    """새 할 일을 추가합니다."""
    title = input("추가할 할 일: ").strip()  # strip(): 앞뒤 공백 제거
    if not title:
        print("제목이 비어 있어서 추가하지 않았습니다.")
        return
    # 할 일 하나는 '제목'과 '완료 여부'를 가진 딕셔너리로 저장합니다.
    todos.append({"title": title, "done": False})
    save_todos(todos)  # 바뀐 내용을 바로 파일에 저장
    print(f"'{title}'을(를) 추가했습니다.")


def ask_number(todos, message):
    """사용자에게 할 일 번호를 물어보고, 올바르면 목록의 위치(0부터 시작)를 돌려줍니다.
    잘못된 입력이면 None을 돌려줍니다."""
    if not todos:
        print("할 일이 없습니다.")
        return None
    show_todos(todos)
    text = input(message).strip()
    # 숫자가 아니면 안내 후 종료
    if not text.isdigit():
        print("숫자를 입력해 주세요.")
        return None
    number = int(text)
    # 목록에 없는 번호면 안내 후 종료
    if number < 1 or number > len(todos):
        print("없는 번호입니다.")
        return None
    # 화면의 번호는 1부터, 파이썬 리스트의 위치는 0부터 시작하므로 1을 뺍니다.
    return number - 1


def complete_todo(todos):
    """할 일을 완료 상태로 바꿉니다."""
    index = ask_number(todos, "완료할 번호: ")
    if index is None:
        return
    todos[index]["done"] = True
    save_todos(todos)  # 바뀐 내용을 바로 파일에 저장
    print(f"'{todos[index]['title']}'을(를) 완료했습니다.")


def delete_todo(todos):
    """할 일을 목록에서 지웁니다."""
    index = ask_number(todos, "삭제할 번호: ")
    if index is None:
        return
    removed = todos.pop(index)  # pop(): 해당 위치의 항목을 꺼내면서 목록에서 지움
    save_todos(todos)  # 바뀐 내용을 바로 파일에 저장
    print(f"'{removed['title']}'을(를) 삭제했습니다.")


def search_todos(todos):
    """검색어가 제목에 들어간 할 일만 골라서 보여 줍니다."""
    keyword = input("검색어: ").strip()
    if not keyword:
        print("검색어가 비어 있습니다.")
        return

    # 검색 결과에 들어갈 할 일과, 그 할 일의 원래 번호를 따로 모읍니다.
    # 원래 번호를 보여 줘야 그 번호로 바로 완료/삭제할 수 있습니다.
    found_todos = []
    found_numbers = []
    for number, todo in enumerate(todos, start=1):
        # casefold(): 영어 대소문자를 구분하지 않고 비교하려고 모두 소문자처럼 맞춥니다.
        # (예: "milk"로 검색해도 "Milk 사기"가 찾아집니다.)
        if keyword.casefold() in todo["title"].casefold():
            found_todos.append(todo)
            found_numbers.append(number)

    if not found_todos:
        print(f"'{keyword}'이(가) 들어간 할 일이 없습니다.")
        return

    show_todos(found_todos, numbers=found_numbers, title=f"'{keyword}' 검색 결과")


def main():
    todos = load_todos()  # 시작할 때 파일에서 할 일 목록을 불러옴 (없으면 빈 목록)

    # 5번(종료)을 고를 때까지 계속 반복합니다.
    while True:
        print()
        print("===== 할 일 관리 =====")
        print("1. 목록 보기  2. 추가  3. 완료  4. 삭제  5. 종료  6. 검색")
        choice = input("메뉴 번호를 고르세요: ").strip()

        if choice == "1":
            show_todos(todos)
        elif choice == "2":
            add_todo(todos)
        elif choice == "3":
            complete_todo(todos)
        elif choice == "4":
            delete_todo(todos)
        elif choice == "5":
            print("프로그램을 종료합니다.")
            break  # 반복문을 빠져나가면 프로그램이 끝납니다.
        elif choice == "6":
            search_todos(todos)
        else:
            print("1~6 중에서 골라 주세요.")


if __name__ == "__main__":
    main()
