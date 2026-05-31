"""监控脚本 - 检查系统状态"""

import requests
import time
import json
from datetime import datetime


class SystemMonitor:
    """系统监控器"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.status_history = []
    
    def check_health(self) -> dict:
        """检查健康状态"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return {
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "status_code": response.status_code,
                "response_time": response.elapsed.total_seconds(),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def check_api_docs(self) -> dict:
        """检查 API 文档"""
        try:
            response = requests.get(f"{self.base_url}/docs", timeout=5)
            return {
                "status": "available" if response.status_code == 200 else "unavailable",
                "status_code": response.status_code,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def check_database(self) -> dict:
        """检查数据库连接"""
        try:
            response = requests.get(f"{self.base_url}/api/v1/health", timeout=5)
            data = response.json()
            return {
                "status": "connected" if data.get("status") == "healthy" else "disconnected",
                "details": data,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def run_full_check(self) -> dict:
        """运行完整检查"""
        health = self.check_health()
        docs = self.check_api_docs()
        database = self.check_database()
        
        overall_status = "healthy" if all(
            s.get("status") in ["healthy", "available", "connected"]
            for s in [health, docs, database]
        ) else "unhealthy"
        
        result = {
            "overall_status": overall_status,
            "checks": {
                "health": health,
                "api_docs": docs,
                "database": database
            },
            "timestamp": datetime.now().isoformat()
        }
        
        self.status_history.append(result)
        return result
    
    def print_status(self, result: dict):
        """打印状态"""
        status_icons = {
            "healthy": "✅",
            "unhealthy": "❌",
            "error": "⚠️"
        }
        
        overall_icon = status_icons.get(result["overall_status"], "❓")
        print(f"\n{overall_icon} 系统状态: {result['overall_status'].upper()}")
        print(f"⏰ 检查时间: {result['timestamp']}")
        print("\n详细检查:")
        
        for check_name, check_result in result["checks"].items():
            icon = status_icons.get(check_result.get("status"), "❓")
            print(f"  {icon} {check_name}: {check_result.get('status', 'unknown')}")
    
    def monitor_continuously(self, interval: int = 60):
        """持续监控"""
        print("🚀 开始系统监控...")
        print(f"📊 监控间隔: {interval} 秒")
        print("🛑 按 Ctrl+C 停止监控\n")
        
        try:
            while True:
                result = self.run_full_check()
                self.print_status(result)
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n\n⏹️  监控已停止")
            print(f"📈 共进行 {len(self.status_history)} 次检查")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Personal AI 系统监控")
    parser.add_argument("--url", default="http://localhost:8000", help="服务 URL")
    parser.add_argument("--interval", type=int, default=60, help="监控间隔（秒）")
    parser.add_argument("--once", action="store_true", help="只检查一次")
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.url)
    
    if args.once:
        result = monitor.run_full_check()
        monitor.print_status(result)
    else:
        monitor.monitor_continuously(args.interval)


if __name__ == "__main__":
    main()