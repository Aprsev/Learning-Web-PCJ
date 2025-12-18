import json
from openai import OpenAI
from config import AI_API_KEY, AI_BASE_URL, AI_MODEL_NAME

class AIService:
    def __init__(self):
        if AI_BASE_URL:
            self.client = OpenAI(api_key=AI_API_KEY, base_url=AI_BASE_URL)
        else:
            self.client = OpenAI(api_key=AI_API_KEY)
        self.model = AI_MODEL_NAME

    def generate_problem_metadata(self, code_content, language='python'):
        """
        ETL: 强制 AI 生成包含 Markdown 代码块示例的描述
        """
        prompt = f"""
        你是一个{language}语言出题专家。
        分析以下{language}代码...
        
        如果是 Java，请确保生成的示例代码类名为 Main。
        如果是 C，请确保包含必要的头文件。

        【目标代码】:
        {code_content}

        【任务要求】:
        请返回严格的 JSON 格式，必须包含以下字段：

        1. title: (字符串) 题目标题。
        2. description: (字符串) 题目详细描述，支持 Markdown。
           - 必须包含 "### 题目描述"。
           - 必须包含 "### 示例" 章节。
           - 【重要】在示例章节中，**必须**将输入和输出分开展示，并使用 bash 代码块格式(bash前和输入输出后的```不可忘记)，以便前端正确渲染多行数据。格式如下：
             **输入示例:**
             ```bash
             3
             10 20 30
             ```
             **输出示例:**
             ```bash
             60
             ```
           - 如果有复杂交互，请在描述文字中说明，但"输入/输出示例"只需展示核心数据。

        3. input: (字符串) 提取出的测试输入数据（用于后台评测）。如果有换行，请用 "\\n" 表示（例如 "3\\n10 20 30"）。
        4. output: (字符串) 代码在上述输入下的标准期望输出。
        5. difficulty: (整数) 1-5。
        6. knowledge: (字符串) 知识点，逗号分隔。
        """
        
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个严格输出JSON的数据处理助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            content = resp.choices[0].message.content
            content = content.replace("```json", "").replace("```", "").strip()
            return json.loads(content)
        except Exception as e:
            print(f"ETL Error: {e}")
            return None

    def chat(self, user_msg, context):
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是Python助教。请根据上下文回答问题。"},
                    {"role": "user", "content": f"上下文:{context}\n问题:{user_msg}"}
                ]
            )
            return resp.choices[0].message.content
        except Exception as e:
            return f"连接失败: {e}"

    def cluster_problems(self, problems_summary):
        """
        优化版：基于预设的“章节级”大纲进行归类，
        确保 Roadmap 里的节点是宽泛的知识点（如“循环结构”），而不是具体的细分（如“for循环”）。
        """
        
        # 1. 定义一套标准的教材章节体系作为“参考系”
        # 你可以根据需要增删这个列表
        standard_chapters = [
            "基础语法与输入输出",
            "变量与数据类型",
            "条件分支 (If/Else)",
            "循环结构 (Loops)",
            "数组与列表 (Arrays/Lists)",
            "字符串处理 (Strings)",
            "函数与模块化",
            "指针与内存管理 (C语言特有)",
            "面向对象基础 (Classes/Objects)",
            "文件操作 (File I/O)",
            "递归与回溯",
            "排序与搜索算法",
            "线性数据结构 (Stack/Queue/LinkedList)",
            "树与图论 (Trees/Graphs)",
            "动态规划 (DP)",
            "综合应用/其他"
        ]

        prompt = f"""
        你是一名计算机科学课程设计专家。现在的任务是对题库进行“章节级”归类，以便生成清晰的学习路线图。
        
        【目标】
        将具体的编程题目归类到宽泛的“知识点章节”中。
        **核心要求：不要创建太细碎的标签！** 例如：不要使用“For循环”、“While循环”这种细标签，请统一归类为“循环结构”。
        例如：不要使用“冒泡排序”，请归类为“排序与搜索算法”。

        【参考章节列表 (优先使用这些)】:
        {", ".join(standard_chapters)}

        【待处理题目列表】:
        {json.dumps(problems_summary, ensure_ascii=False)}

        【输出要求】:
        请返回一个 JSON 对象，Key 是题目ID (字符串格式)，Value 是归类后的章节名称。
        格式示例: {{"1": "基础语法与输入输出", "2": "循环结构", ...}}
        """

        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个严谨的教务排课系统，只输出JSON。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1, # 降低随机性，让分类更稳定
                response_format={"type": "json_object"}
            )
            content = resp.choices[0].message.content
            # 清理可能的 Markdown 标记
            content = content.replace("```json", "").replace("```", "").strip()
            return json.loads(content)
        except Exception as e:
            print(f"Cluster Error: {e}")
            return {}

ai = AIService()