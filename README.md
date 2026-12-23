# 교착상태(Deadlock) 탐지

현재 시스템이 교착상태인지 graph reduction으로 판단하는 프로그램을 Python으로 구현했습니다.
자원 종류가 여러 개이고, 종류마다 개수도 여러 개인 경우를 다룹니다.

대학 운영체제 수업(2022-2학기)의 개인 과제입니다. 제출한 보고서는 [report/](report/)에 있습니다.

## 탐지 방법

프로세스 N개와 자원 종류 M개에 대해 두 행렬을 입력받습니다.

- **Allocation**: 각 프로세스가 지금 갖고 있는 자원 수
- **Request**: 각 프로세스가 추가로 요청한 자원 수

1. 전체 자원에서 할당된 자원을 빼서 남은 자원(Available)을 구합니다.
2. 남은 자원으로 요청을 모두 들어줄 수 있는 프로세스를 찾습니다.
3. 그 프로세스가 끝까지 실행됐다고 보고, 갖고 있던 자원을 돌려받습니다. 이것이 그래프 축소입니다.
4. 더 축소할 프로세스가 없을 때까지 2~3을 반복합니다.
5. 모두 축소되면 교착상태가 아닙니다. 남은 프로세스가 있으면 그 프로세스들이 교착상태입니다.

축소하는 순서가 달라도 마지막에 남는 프로세스는 같습니다. 자원은 돌려받기만 하므로, 한 번 축소할 수 있던 프로세스는 나중에도 축소할 수 있기 때문입니다.

한 번 축소할 때마다 최대 N개 프로세스의 자원 M종을 비교하므로 시간 복잡도는 O(N²M)입니다.

## 실행 방법

Python 3.9 이상이면 되고, 외부 라이브러리는 필요 없습니다.

```bash
python3 deadlock_detection.py inputs/input3.txt
python3 deadlock_detection.py inputs/*.txt
python3 -m unittest
```

### 입력 형식

```
3 3 3 2 2      N M t1 t2 t3   프로세스 수, 자원 종류 수, 자원별 총 개수
2 1 0          Allocation (N줄)
1 0 0
0 1 1
1 1 0          Request (N줄)
0 2 1
0 0 1
```

오른쪽 설명은 이해를 돕기 위한 것으로, 실제 파일에는 숫자만 적습니다.

### 출력 예시 (input3)

```
             R1   R2   R3
Total         3    2    2
Available     0    0    1

Allocation
  P1          2    1    0
  P2          1    0    0
  P3          0    1    1
Request
  P1          1    1    0
  P2          0    2    1
  P3          0    0    1

Graph reduction
  P3 축소 -> Available [0, 1, 2]

결과: Deadlock 발생 - P1, P2
```

P3이 끝나도 R1이 남지 않아 P1은 실행할 수 없습니다. P2는 R2가 2개 필요한데 1개만 남아 있습니다. 두 프로세스가 서로 가진 자원을 기다리므로 교착상태입니다.

## 실행 결과

| 입력 | N×M | 축소 순서 | 결과 |
|---|---|---|---|
| input1 | 5×3 | P1 | Deadlock: P2, P3, P4, P5 |
| input2 | 5×3 | P1 → P3 → P2 → P4 → P5 | 없음 |
| input3 | 3×3 | P3 | Deadlock: P1, P2 |
| input4 | 8×3 | P6 → P3 → P4 → P1 → P2 → P5 → P7 → P8 | 없음 |
| input5 | 5×3 | P2 → P4 → P1 → P3 → P5 | 없음 |
| input6 | 5×3 | P4 → P2 | Deadlock: P1, P3, P5 |

input1과 input2는 P3의 요청만 다릅니다. P3이 R3을 1개 더 요청하는 것만으로 교착상태가 됩니다.

## 구현

| 함수 | 하는 일 |
|---|---|
| `read_state` | 입력 파일을 읽고 행렬 크기와 할당량을 검사 |
| `detect` | 그래프를 축소하고 축소 과정과 교착상태인 프로세스를 반환 |
| `format_result` | 현재 상태와 결과를 문자열로 정리 |



## 파일 구조

```
deadlock_detection.py        탐지 프로그램
test_deadlock_detection.py   테스트
inputs/                      입력 예시
report/                      제출한 보고서 (PDF)
original/                    제출 당시 Jupyter Notebook
```
