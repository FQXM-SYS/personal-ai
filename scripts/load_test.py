"""性能测试脚本"""

import requests
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
import json


class LoadTester:
    """负载测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.results: List[Dict] = []
    
    def test_endpoint(self, endpoint: str, method: str = "GET", 
                     headers: Dict = None, data: Dict = None) -> Dict:
        """测试单个端点"""
        url = f"{self.base_url}{endpoint}"
        start_time = time.time()
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, json=data, timeout=10)
            else:
                raise ValueError(f"不支持的 HTTP 方法: {method}")
            
            end_time = time.time()
            response_time = end_time - start_time
            
            return {
                "endpoint": endpoint,
                "method": method,
                "status_code": response.status_code,
                "response_time": response_time,
                "success": 200 <= response.status_code < 300,
                "timestamp": time.time()
            }
        except Exception as e:
            end_time = time.time()
            return {
                "endpoint": endpoint,
                "method": method,
                "status_code": None,
                "response_time": end_time - start_time,
                "success": False,
                "error": str(e),
                "timestamp": time.time()
            }
    
    def run_concurrent_tests(self, endpoint: str, num_requests: int = 100,
                           concurrency: int = 10, method: str = "GET",
                           headers: Dict = None, data: Dict = None) -> Dict:
        """运行并发测试"""
        print(f"🚀 开始负载测试: {endpoint}")
        print(f"📊 请求数量: {num_requests}")
        print(f"⚡ 并发数: {concurrency}")
        
        results = []
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = []
            for _ in range(num_requests):
                future = executor.submit(
                    self.test_endpoint, endpoint, method, headers, data
                )
                futures.append(future)
            
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # 统计结果
        successful = [r for r in results if r["success"]]
        failed = [r for r in results if not r["success"]]
        response_times = [r["response_time"] for r in results]
        
        stats = {
            "endpoint": endpoint,
            "total_requests": num_requests,
            "successful_requests": len(successful),
            "failed_requests": len(failed),
            "success_rate": len(successful) / num_requests * 100,
            "total_time": total_time,
            "requests_per_second": num_requests / total_time,
            "response_times": {
                "min": min(response_times) if response_times else 0,
                "max": max(response_times) if response_times else 0,
                "mean": statistics.mean(response_times) if response_times else 0,
                "median": statistics.median(response_times) if response_times else 0,
                "p95": sorted(response_times)[int(len(response_times) * 0.95)] if response_times else 0,
                "p99": sorted(response_times)[int(len(response_times) * 0.99)] if response_times else 0,
            }
        }
        
        self.results.append(stats)
        return stats
    
    def print_results(self, stats: Dict):
        """打印测试结果"""
        print(f"\n📊 测试结果: {stats['endpoint']}")
        print("=" * 50)
        print(f"✅ 成功请求: {stats['successful_requests']}/{stats['total_requests']}")
        print(f"📈 成功率: {stats['success_rate']:.2f}%")
        print(f"⏱️  总时间: {stats['total_time']:.2f} 秒")
        print(f"🚀 吞吐量: {stats['requests_per_second']:.2f} 请求/秒")
        print("\n响应时间:")
        print(f"  最小值: {stats['response_times']['min']:.3f} 秒")
        print(f"  最大值: {stats['response_times']['max']:.3f} 秒")
        print(f"  平均值: {stats['response_times']['mean']:.3f} 秒")
        print(f"  中位数: {stats['response_times']['median']:.3f} 秒")
        print(f"  P95: {stats['response_times']['p95']:.3f} 秒")
        print(f"  P99: {stats['response_times']['p99']:.3f} 秒")
    
    def run_full_test_suite(self):
        """运行完整测试套件"""
        print("🚀 开始 Personal AI 性能测试")
        print("=" * 50)
        
        # 测试健康检查端点
        health_stats = self.run_concurrent_tests(
            "/health",
            num_requests=100,
            concurrency=10
        )
        self.print_results(health_stats)
        
        # 测试 API 文档端点
        docs_stats = self.run_concurrent_tests(
            "/docs",
            num_requests=50,
            concurrency=5
        )
        self.print_results(docs_stats)
        
        print("\n" + "=" * 50)
        print("📊 测试完成")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Personal AI 性能测试")
    parser.add_argument("--url", default="http://localhost:8000", help="服务 URL")
    parser.add_argument("--requests", type=int, default=100, help="请求数量")
    parser.add_argument("--concurrency", type=int, default=10, help="并发数")
    parser.add_argument("--endpoint", default="/health", help="测试端点")
    
    args = parser.parse_args()
    
    tester = LoadTester(args.url)
    
    stats = tester.run_concurrent_tests(
        args.endpoint,
        num_requests=args.requests,
        concurrency=args.concurrency
    )
    tester.print_results(stats)


if __name__ == "__main__":
    main()