# 운영체제-deadlock_detection 기법 in python
operating-system-deadlock_detection_method

목표
– Deadlock detection 기법 구현

• 세부 목표
– N개의 process와 M개의 resource type을 갖는 시스템에서
주어진 request matrix와 allocation matrix를 기준으로
deadlock detection을 수행하는 기법 구현
• N과 M 값은 입력으로 주어지며
request matrix와 allocation matrix도 입력으로 주어짐

세부 내용
– Graph reduction 기법으로 deadlock detection
– Multiple resource types & multiple resource units
가정
– Deadlock detection 결과로
현재 시스템에 deadlock이 존재하는지 여부 및
deadlocked process list를 출력

구현
– 입력 (입력 파일명 input.txt로 작성)
• 프로세스 개수 (N) 및 resource type 개수 (M),
각 resource type 별 resource unit 개수 (t1, t2, …, tM)
• Allocation matrix (N×M matrix)
– Aij = # of resource units of type Rj allocated to Pi
• Request matrix (N×M matrix)
– Rij = # of resource units of type Rj requested by Pi
– 출력
• Deadlock 상태 여부
• Deadlock 상태인 경우 deadlocked process list
