import subprocess
import sys
import tempfile
import os

class Sandbox:
    @staticmethod
    def run(code: str, input_data: str, language: str = 'python', timeout: int = 2):
        """
        支持 python, c, java 的通用沙箱
        """
        tmp_dir = tempfile.mkdtemp()
        
        try:
            # --- 1. 准备源文件 & 编译指令 ---
            run_cmd = []
            compile_cmd = None
            src_file = ""
            
            if language == 'python':
                src_file = os.path.join(tmp_dir, 'solution.py')
                run_cmd = [sys.executable, src_file]
            
            elif language == 'c':
                src_file = os.path.join(tmp_dir, 'solution.c')
                exe_file = os.path.join(tmp_dir, 'solution')
                compile_cmd = ["gcc", src_file, "-o", exe_file]
                run_cmd = [exe_file]
            
            elif language == 'java':
                # Java 强制类名为 Main
                src_file = os.path.join(tmp_dir, 'Main.java')
                # 编译生成的 .class 会在同一目录
                compile_cmd = ["javac", src_file]
                # 运行时指定 classpath
                run_cmd = ["java", "-cp", tmp_dir, "Main"]
            
            # 写入代码文件
            with open(src_file, 'w', encoding='utf-8') as f:
                f.write(code)

            # --- 2. 编译阶段 (C/Java) ---
            if compile_cmd:
                compile_proc = subprocess.run(
                    compile_cmd, 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE, 
                    text=True
                )
                if compile_proc.returncode != 0:
                    return {
                        "stdout": "", 
                        "stderr": f"编译错误:\n{compile_proc.stderr}", 
                        "status": "compile_error"
                    }

            # --- 3. 运行阶段 ---
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"

            process = subprocess.Popen(
                run_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env,
                cwd=tmp_dir # 确保 Java 能找到 class
            )
            
            stdout, stderr = process.communicate(input=input_data, timeout=timeout)
            
            return {
                "stdout": stdout,
                "stderr": stderr,
                "status": "success" if process.returncode == 0 else "runtime_error"
            }

        except subprocess.TimeoutExpired:
            return {"stdout": "", "stderr": f"Time Limit Exceeded ({timeout}s)", "status": "timeout"}
        except Exception as e:
            return {"stdout": "", "stderr": f"System Error: {str(e)}", "status": "system_error"}
        finally:
            import shutil
            shutil.rmtree(tmp_dir, ignore_errors=True)