import random
import time
from heapq import merge
import matplotlib.pyplot as plt
import numpy as np
import timeit


   
class EvoSorterV3:
        def __init__(self):
            self.strategies = {
                'merge_sort': self.merge_sort,
                'insertion_sort': self.insertion_sort,
                'quick_sort': self.quick_sort
            }
            self.pattern_stats = {'pattern_matched': 0, 'benchmarked': 0}

        def detect_pattern(self, chunk):
            if chunk == sorted(chunk):
                return 'insertion_sort'  # Fastest on already sorted
            if chunk == sorted(chunk, reverse=True):
                return 'merge_sort'  # Merge performs well on reverses
            if len(set(chunk)) == 1:
                return 'insertion_sort'  # All duplicates
            if len(chunk) <= 32:
                return 'insertion_sort'  # Small chunks
            return None  # No clear pattern

        def benchmark_strategies(self, chunk):
            times = {}
            for name, strategy in self.strategies.items():
                sample_copy = chunk.copy()
                start = time.perf_counter()
                strategy(sample_copy)
                elapsed = time.perf_counter() - start
                times[name] = elapsed
            best_strategy = min(times, key=times.get)
            return best_strategy

        def sort(self, arr):
            if len(arr) < 2:
                return arr

            chunk_size = 100
            sorted_chunks = []

            for i in range(0, len(arr), chunk_size):
                chunk = arr[i:i + chunk_size]
                detected = self.detect_pattern(chunk)
                if detected:
                    best_strategy = detected
                    self.pattern_stats['pattern_matched'] += 1
                else:
                    best_strategy = self.benchmark_strategies(chunk)
                    self.pattern_stats['benchmarked'] += 1
                sorted_chunk = self.strategies[best_strategy](chunk)
                sorted_chunks.append(sorted_chunk)

            return self.multiway_merge(sorted_chunks)

        def multiway_merge(self, chunks):
            sorted_arr = chunks[0]
            for chunk in chunks[1:]:
                sorted_arr = list(merge(sorted_arr, chunk))
            return sorted_arr

        # --- Strategies ---
        def merge_sort(self, arr):
            if len(arr) <= 1:
                return arr
            mid = len(arr) // 2
            left = self.merge_sort(arr[:mid])
            right = self.merge_sort(arr[mid:])
            return self.merge(left, right)

        def merge(self, left, right):
            result = []
            i = j = 0
            while i < len(left) and j < len(right):
                if left[i] < right[j]:
                    result.append(left[i])
                    i += 1
                else:
                    result.append(right[j])
                    j += 1
            result.extend(left[i:])
            result.extend(right[j:])
            return result

        def insertion_sort(self, arr):
            for i in range(1, len(arr)):
                key = arr[i]
                j = i - 1
                while j >= 0 and key < arr[j]:
                    arr[j + 1] = arr[j]
                    j -= 1
                arr[j + 1] = key
            return arr

        def quick_sort(self, arr):
            if len(arr) <= 1:
                return arr
            pivot = arr[len(arr) // 2]
            left = [x for x in arr if x < pivot]
            middle = [x for x in arr if x == pivot]
            right = [x for x in arr if x > pivot]
            return self.quick_sort(left) + middle + self.quick_sort(right)


    # ================== Benchmarking Functions ==================

def benchmark_algorithm(sort_func, array):
        timer = timeit.Timer(lambda: sort_func(array.copy()))
        return timer.timeit(number=10) / 10  # Average over 10 runs

def generate_dataset(n, kind='random'):
        if kind == 'random':
            return [random.randint(0, 10000) for _ in range(n)]
        elif kind == 'sorted':
            return list(range(n))
        elif kind == 'reverse_sorted':
            return list(range(n, 0, -1))
        elif kind == 'duplicates':
            return [random.choice([1, 2, 3])] * n
        else:
            raise ValueError("Unknown dataset type")

def run_benchmarks(sizes, dataset_kinds=['random', 'sorted', 'reverse_sorted', 'duplicates']):
        results = {kind: {} for kind in dataset_kinds}
        
        evo_sorter = EvoSorterV3()

        for kind in dataset_kinds:
            print(f"\n📊 Benchmarking on {kind} dataset")
            for size in sizes:
                data = generate_dataset(size, kind)
                
                print(f"Size: {size}")
                results[kind][size] = {
                    "evosort": benchmark_algorithm(evo_sorter.sort, data),
                    "timsort": benchmark_algorithm(sorted, data),
                    "merge_sort": benchmark_algorithm(evo_sorter.merge_sort, data),
                    "insertion_sort": benchmark_algorithm(evo_sorter.insertion_sort, data),
                    "quick_sort": benchmark_algorithm(evo_sorter.quick_sort, data)
                }
                print(f"Done with size {size}: {results[kind][size]}")
        return results

def plot_results(results, dataset_kind="random"):
        sizes = list(results[dataset_kind].keys())
        algo_names = ["evosort", "timsort", "merge_sort", "insertion_sort", "quick_sort"]

        plt.figure(figsize=(12, 6))
        for algo in algo_names:
            times = [results[dataset_kind][s][algo] for s in sizes]
            plt.plot(sizes, times, label=algo.title())

        plt.xlabel('Input Size')
        plt.ylabel('Time (seconds)')
        plt.title(f'Sorting Algorithm Performance ({dataset_kind})')
        plt.legend()
        plt.grid(True)
        plt.show()


    # ================== Main Execution ==================
if __name__ == "__main__":
        # Test sizes
        test_sizes = [1_000, 5_000, 10_000]

        # Run benchmarks
        benchmark_results = run_benchmarks(test_sizes, dataset_kinds=['random'])

        # Plot for one dataset type
        plot_results(benchmark_results, dataset_kind='random')

        # Optional: Save benchmark results to CSV for later analysis
        import pandas as pd
        df_list = []
        for kind, data in benchmark_results.items():
            for size, times in data.items():
                row = {"type": kind, "size": size}
                row.update(times)
                df_list.append(row)
        df = pd.DataFrame(df_list)
        df.to_csv("sorting_benchmark_results.csv", index=False)
