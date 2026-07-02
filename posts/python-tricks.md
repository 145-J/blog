---
title: Python 实用技巧
date: 2024-06-25
categories: [技术]
---

整理一些日常用到的 Python 小技巧。

## 1. 解包赋值

```python
a, b, *rest = [1, 2, 3, 4, 5]
# a=1, b=2, rest=[3,4,5]
```

## 2. 字典合并

```python
d1 = {"a": 1, "b": 2}
d2 = {"c": 3, "d": 4}
merged = {**d1, **d2}
# {'a': 1, 'b': 2, 'c': 3, 'd': 4}
```

## 3. 推导式

```python
squares = [x**2 for x in range(10) if x % 2 == 0]
# [0, 4, 16, 36, 64]
```

## 4. with 上下文管理

```python
from contextlib import contextmanager

@contextmanager
def timer():
    import time
    start = time.time()
    yield
    print(f"耗时: {time.time() - start:.2f}s")

with timer():
    sum(range(1000000))
```

> 掌握这些技巧可以让代码更简洁、更 Pythonic。
