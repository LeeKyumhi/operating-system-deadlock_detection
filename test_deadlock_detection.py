import random
import tempfile
import unittest
from pathlib import Path

from deadlock_detection import detect, read_state

INPUTS = Path(__file__).parent / "inputs"


class DetectTest(unittest.TestCase):

    def test_입력_파일별_결과(self):
        expected = {
            "input1.txt": ([1], [2, 3, 4, 5]),
            "input2.txt": ([1, 3, 2, 4, 5], []),
            "input3.txt": ([3], [1, 2]),
            "input4.txt": ([6, 3, 4, 1, 2, 5, 7, 8], []),
            "input5.txt": ([2, 4, 1, 3, 5], []),
            "input6.txt": ([4, 2], [1, 3, 5]),
        }
        for name, (order, deadlocked) in expected.items():
            with self.subTest(name):
                steps, result = detect(*read_state(INPUTS / name))
                self.assertEqual([pid for pid, _ in steps], order)
                self.assertEqual(result, deadlocked)

    def test_서로의_자원을_기다리면_교착상태다(self):
        steps, deadlocked = detect([1, 1], [[1, 0], [0, 1]], [[0, 1], [1, 0]])
        self.assertEqual(steps, [])
        self.assertEqual(deadlocked, [1, 2])

    def test_모두_축소되면_자원이_전부_돌아온다(self):
        total, allocation, request = read_state(INPUTS / "input2.txt")
        steps, _ = detect(total, allocation, request)
        self.assertEqual(steps[-1][1], total)

    def test_프로세스_순서를_바꿔도_결과는_같다(self):
        rng = random.Random(0)
        found = {True: 0, False: 0}
        for _ in range(500):
            n, m = rng.randint(2, 6), rng.randint(1, 3)
            allocation = [[rng.randint(0, 2) for _ in range(m)] for _ in range(n)]
            request = [[rng.randint(0, 3) for _ in range(m)] for _ in range(n)]
            total = [sum(row[j] for row in allocation) + rng.randint(0, 1) for j in range(m)]
            _, deadlocked = detect(total, allocation, request)

            order = rng.sample(range(n), n)
            _, shuffled = detect(total, [allocation[i] for i in order], [request[i] for i in order])
            self.assertEqual(sorted(order[pid - 1] + 1 for pid in shuffled), deadlocked)
            found[bool(deadlocked)] += 1
        # 두 경우가 모두 나와야 의미 있는 테스트입니다.
        self.assertGreater(min(found.values()), 50)


class ReadStateTest(unittest.TestCase):

    def read(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.txt"
            path.write_text(text)
            return read_state(path)

    def test_행_개수가_모자라면_거부한다(self):
        with self.assertRaises(ValueError):
            self.read("2 1 3\n1\n1\n0\n")

    def test_총_개수보다_많이_할당되어_있으면_거부한다(self):
        with self.assertRaises(ValueError):
            self.read("2 1 1\n1\n1\n0\n0\n")


if __name__ == "__main__":
    unittest.main()
