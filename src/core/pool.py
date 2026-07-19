"""Thread pool executor"""
from concurrent.futures import ThreadPoolExecutor

class PoolExecutor:
    def __init__(self, max_workers: int = 10):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
