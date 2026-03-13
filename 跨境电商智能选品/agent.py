"""
ReActAgent — 跨境电商选品版

完整复用自 /home/user/VideoCode/Agent的概念、原理与构建模式/agent.py
唯一改动：render_system_prompt 默认使用选品专用 prompt_template，
         去掉文件系统工具相关的 run_terminal_command 确认逻辑。
"""

import ast
import inspect
import os
import re
from string import Template
from typing import List, Callable, Tuple
import platform

from dotenv import load_dotenv
from openai import OpenAI

from prompt_template import product_selection_prompt_template


class ReActAgent:
    def __init__(self, tools: List[Callable], model: str, project_directory: str):
        self.tools = {func.__name__: func for func in tools}
        self.model = model
        self.project_directory = project_directory
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=ReActAgent.get_api_key(),
        )

    def run(self, user_input: str):
        messages = [
            {"role": "system", "content": self.render_system_prompt(product_selection_prompt_template)},
            {"role": "user", "content": f"<question>{user_input}</question>"}
        ]

        while True:
            content = self.call_model(messages)

            thought_match = re.search(r"<thought>(.*?)</thought>", content, re.DOTALL)
            if thought_match:
                print(f"\n\n💭 Thought: {thought_match.group(1).strip()}")

            if "<final_answer>" in content:
                final_answer = re.search(r"<final_answer>(.*?)</final_answer>", content, re.DOTALL)
                return final_answer.group(1)

            action_match = re.search(r"<action>(.*?)</action>", content, re.DOTALL)
            if not action_match:
                raise RuntimeError("模型未输出 <action>")
            action = action_match.group(1).strip()
            tool_name, args = self.parse_action(action)

            print(f"\n\n🔧 Action: {tool_name}({', '.join(str(a) for a in args)})")

            try:
                observation = self.tools[tool_name](*args)
            except KeyError:
                observation = f"工具不存在：{tool_name}，可用工具：{list(self.tools.keys())}"
            except Exception as e:
                observation = f"工具执行错误：{str(e)}"

            print(f"\n\n🔍 Observation：\n{observation}")
            messages.append({"role": "user", "content": f"<observation>{observation}</observation>"})

    def get_tool_list(self) -> str:
        tool_descriptions = []
        for func in self.tools.values():
            name = func.__name__
            signature = str(inspect.signature(func))
            doc = inspect.getdoc(func)
            tool_descriptions.append(f"- {name}{signature}: {doc}")
        return "\n".join(tool_descriptions)

    def render_system_prompt(self, system_prompt_template: str) -> str:
        tool_list = self.get_tool_list()
        try:
            file_list = ", ".join(
                os.path.abspath(os.path.join(self.project_directory, f))
                for f in os.listdir(self.project_directory)
            )
        except OSError:
            file_list = self.project_directory
        return Template(system_prompt_template).substitute(
            operating_system=self.get_operating_system_name(),
            tool_list=tool_list,
            file_list=file_list,
        )

    @staticmethod
    def get_api_key() -> str:
        load_dotenv()
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("未找到 OPENROUTER_API_KEY 环境变量，请在 .env 文件中设置。")
        return api_key

    def call_model(self, messages):
        print("\n\n正在请求模型，请稍等...")
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
        )
        content = response.choices[0].message.content
        messages.append({"role": "assistant", "content": content})
        return content

    def parse_action(self, code_str: str) -> Tuple[str, List]:
        match = re.match(r'(\w+)\((.*)\)', code_str, re.DOTALL)
        if not match:
            raise ValueError(f"无法解析 Action 语法：{code_str}")

        func_name = match.group(1)
        args_str = match.group(2).strip()

        args = []
        current_arg = ""
        in_string = False
        string_char = None
        i = 0
        paren_depth = 0

        while i < len(args_str):
            char = args_str[i]
            if not in_string:
                if char in ['"', "'"]:
                    in_string = True
                    string_char = char
                    current_arg += char
                elif char == '(':
                    paren_depth += 1
                    current_arg += char
                elif char == ')':
                    paren_depth -= 1
                    current_arg += char
                elif char == ',' and paren_depth == 0:
                    args.append(self._parse_single_arg(current_arg.strip()))
                    current_arg = ""
                else:
                    current_arg += char
            else:
                current_arg += char
                if char == string_char and (i == 0 or args_str[i - 1] != '\\'):
                    in_string = False
                    string_char = None
            i += 1

        if current_arg.strip():
            args.append(self._parse_single_arg(current_arg.strip()))

        return func_name, args

    def _parse_single_arg(self, arg_str: str):
        arg_str = arg_str.strip()
        if (arg_str.startswith('"') and arg_str.endswith('"')) or \
                (arg_str.startswith("'") and arg_str.endswith("'")):
            inner = arg_str[1:-1]
            inner = inner.replace('\\"', '"').replace("\\'", "'")
            inner = inner.replace('\\n', '\n').replace('\\t', '\t')
            inner = inner.replace('\\r', '\r').replace('\\\\', '\\')
            return inner
        try:
            return ast.literal_eval(arg_str)
        except (SyntaxError, ValueError):
            return arg_str

    @staticmethod
    def get_operating_system_name():
        return {"Darwin": "macOS", "Windows": "Windows", "Linux": "Linux"}.get(
            platform.system(), "Unknown"
        )
