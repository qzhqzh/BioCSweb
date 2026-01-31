#!/usr/bin/env python3
"""
统一测试入口脚本
运行前端和后端的所有测试，并生成统一的测试报告
"""

import subprocess
import sys
import os
import json
from datetime import datetime
from pathlib import Path


class Colors:
    """终端颜色"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


class TestRunner:
    """测试运行器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.frontend_dir = self.project_root / 'frontend'
        self.backend_dir = self.project_root / 'backend'
        self.results = {
            'frontend': None,
            'backend': None,
            'timestamp': datetime.now().isoformat(),
            'total_passed': 0,
            'total_failed': 0,
            'total_tests': 0
        }

    def print_header(self, text):
        """打印标题"""
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.BLUE}{text.center(80)}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.RESET}\n")

    def print_section(self, text):
        """打印分节"""
        print(f"\n{Colors.BOLD}{Colors.YELLOW}{'-' * 80}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.YELLOW}{text}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.YELLOW}{'-' * 80}{Colors.RESET}\n")

    def run_frontend_tests(self):
        """运行前端测试"""
        self.print_section("正在运行前端测试 (Vitest)...")
        
        try:
            # 切换到前端目录
            os.chdir(self.frontend_dir)
            
            # 运行 vitest
            result = subprocess.run(
                ['npm', 'run', 'test', '--', '--reporter=json', '--reporter=verbose'],
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            # 解析结果
            success = result.returncode == 0
            
            # 尝试解析 JSON 输出
            try:
                # Vitest 会输出多行，需要找到 JSON 部分
                lines = result.stdout.split('\n')
                json_output = None
                for line in lines:
                    if line.strip().startswith('{'):
                        try:
                            json_output = json.loads(line)
                            break
                        except:
                            continue
                
                if json_output:
                    self.results['frontend'] = {
                        'success': success,
                        'passed': json_output.get('numPassedTests', 0),
                        'failed': json_output.get('numFailedTests', 0),
                        'total': json_output.get('numTotalTests', 0)
                    }
                else:
                    # 如果无法解析 JSON，使用退出码判断
                    self.results['frontend'] = {
                        'success': success,
                        'output': result.stdout + result.stderr
                    }
            except Exception as e:
                self.results['frontend'] = {
                    'success': success,
                    'error': str(e),
                    'output': result.stdout + result.stderr
                }
            
            # 打印输出
            print(result.stdout)
            if result.stderr:
                print(result.stderr)
            
            return success
            
        except subprocess.TimeoutExpired:
            print(f"{Colors.RED}前端测试超时！{Colors.RESET}")
            self.results['frontend'] = {'success': False, 'error': 'timeout'}
            return False
        except Exception as e:
            print(f"{Colors.RED}前端测试失败: {e}{Colors.RESET}")
            self.results['frontend'] = {'success': False, 'error': str(e)}
            return False
        finally:
            os.chdir(self.project_root)

    def run_backend_tests(self):
        """运行后端测试"""
        self.print_section("正在运行后端测试 (pytest)...")
        
        try:
            # 切换到后端目录
            os.chdir(self.backend_dir)
            
            # 运行 pytest
            result = subprocess.run(
                ['pytest', '-v', '--tb=short', '--json-report', '--json-report-file=test-report.json'],
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            # 解析结果
            success = result.returncode == 0
            
            # 尝试读取 JSON 报告
            try:
                report_file = self.backend_dir / 'test-report.json'
                if report_file.exists():
                    with open(report_file, 'r', encoding='utf-8') as f:
                        report = json.load(f)
                    
                    self.results['backend'] = {
                        'success': success,
                        'passed': report['summary'].get('passed', 0),
                        'failed': report['summary'].get('failed', 0),
                        'total': report['summary'].get('total', 0),
                        'duration': report['summary'].get('duration', 0)
                    }
                else:
                    self.results['backend'] = {
                        'success': success,
                        'output': result.stdout + result.stderr
                    }
            except Exception as e:
                self.results['backend'] = {
                    'success': success,
                    'error': str(e),
                    'output': result.stdout + result.stderr
                }
            
            # 打印输出
            print(result.stdout)
            if result.stderr:
                print(result.stderr)
            
            return success
            
        except subprocess.TimeoutExpired:
            print(f"{Colors.RED}后端测试超时！{Colors.RESET}")
            self.results['backend'] = {'success': False, 'error': 'timeout'}
            return False
        except Exception as e:
            print(f"{Colors.RED}后端测试失败: {e}{Colors.RESET}")
            self.results['backend'] = {'success': False, 'error': str(e)}
            return False
        finally:
            os.chdir(self.project_root)

    def calculate_totals(self):
        """计算总计"""
        if self.results['frontend'] and isinstance(self.results['frontend'], dict):
            self.results['total_passed'] += self.results['frontend'].get('passed', 0)
            self.results['total_failed'] += self.results['frontend'].get('failed', 0)
            self.results['total_tests'] += self.results['frontend'].get('total', 0)
        
        if self.results['backend'] and isinstance(self.results['backend'], dict):
            self.results['total_passed'] += self.results['backend'].get('passed', 0)
            self.results['total_failed'] += self.results['backend'].get('failed', 0)
            self.results['total_tests'] += self.results['backend'].get('total', 0)

    def print_summary(self):
        """打印测试摘要"""
        self.calculate_totals()
        
        self.print_header("测试摘要")
        
        # 前端结果
        if self.results['frontend']:
            frontend = self.results['frontend']
            status = f"{Colors.GREEN}✓ 通过{Colors.RESET}" if frontend.get('success') else f"{Colors.RED}✗ 失败{Colors.RESET}"
            print(f"前端测试: {status}")
            if 'passed' in frontend:
                print(f"  通过: {Colors.GREEN}{frontend['passed']}{Colors.RESET}")
                print(f"  失败: {Colors.RED}{frontend['failed']}{Colors.RESET}")
                print(f"  总计: {frontend['total']}")
        
        print()
        
        # 后端结果
        if self.results['backend']:
            backend = self.results['backend']
            status = f"{Colors.GREEN}✓ 通过{Colors.RESET}" if backend.get('success') else f"{Colors.RED}✗ 失败{Colors.RESET}"
            print(f"后端测试: {status}")
            if 'passed' in backend:
                print(f"  通过: {Colors.GREEN}{backend['passed']}{Colors.RESET}")
                print(f"  失败: {Colors.RED}{backend['failed']}{Colors.RESET}")
                print(f"  总计: {backend['total']}")
                if 'duration' in backend:
                    print(f"  耗时: {backend['duration']:.2f}秒")
        
        print()
        print(f"{Colors.BOLD}整体统计:{Colors.RESET}")
        print(f"  总测试数: {self.results['total_tests']}")
        print(f"  通过: {Colors.GREEN}{self.results['total_passed']}{Colors.RESET}")
        print(f"  失败: {Colors.RED}{self.results['total_failed']}{Colors.RESET}")
        
        if self.results['total_tests'] > 0:
            pass_rate = (self.results['total_passed'] / self.results['total_tests']) * 100
            color = Colors.GREEN if pass_rate >= 80 else Colors.YELLOW if pass_rate >= 60 else Colors.RED
            print(f"  通过率: {color}{pass_rate:.1f}%{Colors.RESET}")
        
        print()

    def save_report(self):
        """保存测试报告"""
        report_file = self.project_root / 'test-report.json'
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            
            print(f"测试报告已保存到: {Colors.BLUE}{report_file}{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}保存报告失败: {e}{Colors.RESET}")

    def run_all(self):
        """运行所有测试"""
        self.print_header("BioCSweb 项目测试套件")
        
        frontend_success = self.run_frontend_tests()
        backend_success = self.run_backend_tests()
        
        self.print_summary()
        self.save_report()
        
        # 返回退出码
        if frontend_success and backend_success:
            print(f"\n{Colors.GREEN}{Colors.BOLD}所有测试通过！{Colors.RESET}\n")
            return 0
        else:
            print(f"\n{Colors.RED}{Colors.BOLD}有测试失败！{Colors.RESET}\n")
            return 1


def main():
    """主函数"""
    runner = TestRunner()
    exit_code = runner.run_all()
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
