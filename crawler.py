import os
import shutil
import tempfile
import subprocess
import glob
from database import db
from ai_service import ai

class RepoCrawler:
    def __init__(self):
        self.is_busy = False
        self.logs = [] 
        self.temp_repo_path = None 
        self.found_files = []
        
        # 🟢 [新增] 定义支持的后缀名与语言的映射关系
        self.EXT_MAP = {
            '.py': 'python',
            '.c': 'c',
            '.java': 'java'
        }

    def add_log(self, msg):
        print(f"[Crawler] {msg}")
        self.logs.append(msg)

    def scan_structure(self, repo_url):
        """Step 1: 下载代码并扫描 Python/C/Java 文件"""
        if self.is_busy: return
        self.is_busy = True
        self.logs = []
        self.found_files = []
        
        if self.temp_repo_path and os.path.exists(self.temp_repo_path):
            shutil.rmtree(self.temp_repo_path, ignore_errors=True)

        self.temp_repo_path = tempfile.mkdtemp()
        
        try:
            self.add_log(f"正在连接仓库: {repo_url}")
            subprocess.run(["git", "clone", "--depth", "1", repo_url, self.temp_repo_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # 🟢 [修改] 扫描逻辑：使用 os.walk 遍历所有文件，不再局限于 **/*.py
            # 这样可以一次性把 .c, .java, .py 都找出来
            for root, dirs, files in os.walk(self.temp_repo_path):
                # 过滤掉 .git 目录
                if '.git' in dirs: dirs.remove('.git')
                
                for file in files:
                    full_path = os.path.join(root, file)
                    _, ext = os.path.splitext(file)
                    
                    # 1. 检查后缀名是否在支持列表中
                    if ext not in self.EXT_MAP:
                        continue
                        
                    # 2. 针对特定语言的排除规则
                    if ext == '.py' and ('__init__.py' in file or 'setup.py' in file):
                        continue
                    
                    # 3. 文件大小过滤 (太小可能是空文件，太大可能是自动生成的垃圾)
                    f_size = os.path.getsize(full_path)
                    if f_size < 20 or f_size > 50000: 
                        continue
                    
                    rel_path = os.path.relpath(full_path, self.temp_repo_path)
                    self.found_files.append(rel_path)
            
            self.add_log(f"✅ 扫描完成! 发现 {len(self.found_files)} 个代码文件 (Py/C/Java)。")
            
        except Exception as e:
            self.add_log(f"❌ 扫描出错: {str(e)}")
            self.temp_repo_path = None
        finally:
            self.is_busy = False

    def process_selected(self, selected_indices):
        """Step 2: 对选中的文件进行 AI 分析入库"""
        if self.is_busy: return
        self.is_busy = True
        
        total = len(selected_indices)
        self.add_log(f"开始 AI 分析 {total} 个文件...")
        
        try:
            success_count = 0
            for i, idx in enumerate(selected_indices):
                if idx < 0 or idx >= len(self.found_files): continue
                
                rel_path = self.found_files[idx]
                full_path = os.path.join(self.temp_repo_path, rel_path)
                
                # 🟢 [新增] 根据文件后缀判断当前文件的语言
                _, ext = os.path.splitext(rel_path)
                # 默认为 python，防止异常
                current_lang = self.EXT_MAP.get(ext, 'python') 
                
                self.add_log(f"[{i+1}/{total}] 分析中 ({current_lang}): {rel_path}")
                
                try:
                    with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                        code = f.read()
                    
                    # 🟢 [修改] 调用 AI 时传入 language 参数
                    # 注意：你需要同步修改 ai_service.py 的 generate_problem_metadata 方法接收这个参数
                    meta = ai.generate_problem_metadata(code, language=current_lang)
                    
                    if meta and isinstance(meta, dict):
                        if isinstance(meta.get('knowledge'), list):
                            meta['knowledge'] = ", ".join(str(x) for x in meta['knowledge'])
                        if not meta.get('knowledge'): meta['knowledge'] = "基础"
                        
                        meta['source_repo'] = "Git Import"
                        meta['file_path'] = rel_path
                        meta['code'] = code
                        
                        # 🟢 [新增] 将识别到的语言写入 meta 数据，传给数据库
                        meta['language'] = current_lang
                        
                        # 1. 保存题目 (数据库会自动处理 language 字段)
                        db.add_problem_from_crawler(meta)
                        
                        # 获取 ID 用于存测试点
                        conn = db.get_conn()
                        cursor = conn.cursor()
                        cursor.execute("SELECT id FROM problems WHERE source_repo=? AND file_path=?", (meta['source_repo'], meta['file_path']))
                        pid = cursor.fetchone()[0]
                        conn.close()

                        # 2. 保存测试用例 (逻辑不变)
                        db.clear_test_cases(pid)
                        if 'test_cases' in meta and isinstance(meta['test_cases'], list):
                            for case in meta['test_cases']:
                                inp = case.get('input', '')
                                out = case.get('output', '')
                                db.add_test_case(pid, inp, out)
                            print(f"✅ 已保存 {len(meta['test_cases'])} 组测试数据")
                        else:
                            db.add_test_case(pid, meta.get('input', ''), meta.get('output', ''))

                        success_count += 1
                    else:
                        self.add_log(f"⚠️ 跳过 {rel_path}: AI 数据生成失败")
                        
                except Exception as e:
                    print(f"File Error: {e}")
            
            self.add_log(f"🎉 全部完成! 成功入库: {success_count} 题。")
            
        except Exception as e:
            self.add_log(f"❌ 流程中断: {e}")
        finally:
            if self.temp_repo_path and os.path.exists(self.temp_repo_path):
                shutil.rmtree(self.temp_repo_path, ignore_errors=True)
                self.temp_repo_path = None
                self.found_files = []
            self.is_busy = False

    # organize_database 方法保持不变，无需修改
    def organize_database(self):
        self.is_busy = True
        self.logs.append("开始整理知识点...")
        try:
            all_probs = db.get_all_problems()
            summary = [{"id": p["id"], "title": p["title"]} for p in all_probs]
            updates = ai.cluster_problems(summary)
            if updates:
                db.update_knowledge_tags(updates)
                self.logs.append(f"✅ 整理完成，更新 {len(updates)} 条。")
        finally:
            self.is_busy = False

crawler_service = RepoCrawler()