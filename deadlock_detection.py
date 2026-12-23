"""Graph reduction 기반 교착상태(deadlock) 탐지

사용법: python3 deadlock_detection.py inputs/input1.txt [파일 ...]
"""
import sys


def read_state(path):
    """입력 파일을 읽어 (자원별 총 개수, allocation 행렬, request 행렬)을 돌려줍니다."""
    with open(path, encoding="utf-8") as f:
        rows = [list(map(int, line.split())) for line in f if line.strip()]
    if not rows or len(rows[0]) < 3:
        raise ValueError(f"{path}: 첫 줄은 'N M t1 ... tM' 형식이어야 합니다")
    (n, m), total = rows[0][:2], rows[0][2:]
    matrix = rows[1:]
    if len(total) != m:
        raise ValueError(f"{path}: 자원 종류는 {m}개인데 총 개수는 {len(total)}개입니다")
    if len(matrix) != 2 * n or any(len(row) != m for row in matrix):
        raise ValueError(f"{path}: allocation과 request는 각각 {n}x{m} 행렬이어야 합니다")
    if any(value < 0 for row in rows for value in row):
        raise ValueError(f"{path}: 음수는 쓸 수 없습니다")

    allocation, request = matrix[:n], matrix[n:]
    for j in range(m):
        used = sum(row[j] for row in allocation)
        if used > total[j]:
            raise ValueError(f"{path}: R{j + 1}은 {total[j]}개인데 {used}개가 할당되어 있습니다")
    return total, allocation, request


def available_units(total, allocation):
    return [total[j] - sum(row[j] for row in allocation) for j in range(len(total))]


def detect(total, allocation, request):
    """그래프를 축소하고 (축소 과정, 교착상태인 프로세스 번호)를 돌려줍니다.

    축소 과정은 (프로세스 번호, 자원을 돌려받은 뒤의 가용 자원) 목록입니다.
    """
    available = available_units(total, allocation)
    remaining = list(range(len(allocation)))
    steps = []

    while True:
        # 지금 남은 자원으로 요청을 모두 들어줄 수 있는 프로세스를 찾습니다.
        unblocked = next(
            (i for i in remaining if all(need <= have for need, have in zip(request[i], available))),
            None)
        if unblocked is None:
            break
        # 요청을 받아 끝까지 실행됐다고 보고, 갖고 있던 자원을 모두 돌려받습니다.
        available = [have + held for have, held in zip(available, allocation[unblocked])]
        remaining.remove(unblocked)
        steps.append((unblocked + 1, available))

    # 끝까지 축소되지 않은 프로세스가 교착상태입니다.
    return steps, [i + 1 for i in remaining]


def format_result(total, allocation, request):
    names = [f"R{j + 1}" for j in range(len(total))]

    def row(label, values):
        return f"{label:<10}" + "".join(f"{value:>5}" for value in values)

    lines = [row("", names), row("Total", total), row("Available", available_units(total, allocation)), ""]
    lines.append("Allocation")
    lines += [row(f"  P{i + 1}", values) for i, values in enumerate(allocation)]
    lines.append("Request")
    lines += [row(f"  P{i + 1}", values) for i, values in enumerate(request)]

    steps, deadlocked = detect(total, allocation, request)
    lines += ["", "Graph reduction"]
    if not steps:
        lines.append("  축소할 수 있는 프로세스가 없습니다")
    for pid, available in steps:
        lines.append(f"  P{pid} 축소 -> Available {available}")

    lines.append("")
    if deadlocked:
        lines.append("결과: Deadlock 발생 - " + ", ".join(f"P{pid}" for pid in deadlocked))
    else:
        lines.append("결과: Deadlock 없음")
    return "\n".join(lines)


def main(paths):
    if not paths:
        print(__doc__.strip())
        return 1
    for path in paths:
        try:
            state = read_state(path)
        except (OSError, ValueError) as e:
            print(f"입력 오류: {e}", file=sys.stderr)
            return 1
        print(f"=== {path} ===")
        print(format_result(*state))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
