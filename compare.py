# %%
import random
from itertools import islice
from collections import deque
import time
from tqdm.auto import tqdm

dq = deque(range(1000000))
lst = list(range(1000000))

# Method 1: List conversion (fast)
start = time.perf_counter()
for _ in tqdm(range(100)):
    latest = list(dq)[-100:]
print(f"deque list conversion: {time.perf_counter() - start:.6f}s")

# Method 2: Using islice (memory efficient for large deques)
start = time.perf_counter()
for _ in tqdm(range(100)):
    latest = list(islice(dq, len(dq)-100, len(dq)))
print(f"deque islice: {time.perf_counter() - start:.6f}s")

# Method 3: Using list
start = time.perf_counter()
for _ in tqdm(range(100)):
    latest = lst[-100:]
print(f"list: {time.perf_counter() - start:.6f}s")

# %%
print(dq[3])

exit(0)

# %%


def test_append_and_get_latest(n_elements=100000, n_latest=100, n_iterations=1000):
    """测试持续添加并获取最新N个元素"""

    # 使用 deque
    start = time.perf_counter()
    dq = deque(maxlen=n_latest)
    for i in range(n_elements):
        dq.append(i)
        if i % (n_elements // n_iterations) == 0:
            latest = list(dq)
    deque_time = time.perf_counter() - start

    # 使用 list
    start = time.perf_counter()
    lst = []
    for i in range(n_elements):
        lst.append(i)
        if len(lst) > n_latest:
            lst = lst[-n_latest:]  # 创建新列表
        if i % (n_elements // n_iterations) == 0:
            latest = lst[-n_latest:]
    list_time = time.perf_counter() - start

    return deque_time, list_time


def test_random_access(n_elements=100000, n_accesses=10000):
    """测试随机访问性能"""
    dq = deque(range(n_elements))
    lst = list(range(n_elements))

    # 随机索引
    indices = random.sample(range(n_elements), n_accesses)

    # deque 随机访问
    start = time.perf_counter()
    for idx in indices:
        val = dq[idx]
    deque_random = time.perf_counter() - start

    # list 随机访问
    start = time.perf_counter()
    for idx in indices:
        val = lst[idx]
    list_random = time.perf_counter() - start

    return deque_random, list_random


def test_slicing_performance(n_elements=100000, n_latest=100, n_tests=1000):
    """测试切片操作性能"""
    dq = deque(range(n_elements))
    lst = list(range(n_elements))

    # deque 需要转换为 list
    start = time.perf_counter()
    for _ in range(n_tests):
        latest = list(dq)[-n_latest:]
    deque_slice = time.perf_counter() - start

    # list 直接切片
    start = time.perf_counter()
    for _ in range(n_tests):
        latest = lst[-n_latest:]
    list_slice = time.perf_counter() - start

    return deque_slice, list_slice


# 运行测试
print("=== 性能对比测试 ===\n")

# 测试1: 持续添加并维护最新N个元素
dq_time, lst_time = test_append_and_get_latest()
print(f"1. 持续添加并维护最新元素:")
print(f"   deque (maxlen): {dq_time:.4f}秒")
print(f"   list (手动维护): {lst_time:.4f}秒")
print(f"   性能比: deque 快 {lst_time/dq_time:.1f}x\n")

# 测试2: 随机访问
dq_rand, lst_rand = test_random_access()
print(f"2. 随机索引访问:")
print(f"   deque: {dq_rand:.4f}秒")
print(f"   list: {lst_rand:.4f}秒")
print(f"   性能比: list 快 {dq_rand/lst_rand:.1f}x\n")

# 测试3: 切片获取最后N个
dq_slice, lst_slice = test_slicing_performance()
print(f"3. 切片获取最后N个元素:")
print(f"   deque (转list): {dq_slice:.4f}秒")
print(f"   list (直接切片): {lst_slice:.4f}秒")
print(f"   性能比: list 快 {dq_slice/lst_slice:.1f}x\n")
