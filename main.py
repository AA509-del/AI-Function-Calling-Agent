import os
import json
from tools import tools,TOOL_FUNCTIONS
from zhipuai import ZhipuAI
from dotenv import load_dotenv

load_dotenv()
client=ZhipuAI(api_key=os.getenv("zhipu_key"))

def call_tool(name,args):
    try:
        func=TOOL_FUNCTIONS[name]
        if args:
            return func(** args)
        else:
            return func()
    except Exception as e:
        return f"【工具异常】{name} 执行失败：{str(e)}"

# ==================== 主程序 ====================
messages=[{"role":"system","content":"请精简回复，直接给出结果"}]
MAX_TOOL_CALLS=5
print("=" *50)
print(" AI Function Calling Agent（工具调用智能体）")
print(" 支持：天气查询 | 数学计算 | 时间获取")
print(" 输入【退出】结束")
print("=" *50)

while True:
    user_input=input("你：").strip()
    if user_input.lower() in ["退出","exit","quit"]:
        print("\n结束运行，感谢使用！")
        break
    if not user_input:
        print("输入不能为空，请重新输入！")
        continue
    messages.append({"role":"user","content":user_input})
    if len(messages)>10:
        messages=[messages[0]]+messages[-9:]

    tool_call_count=0
    need_answer=True
    while tool_call_count<MAX_TOOL_CALLS and need_answer:
        print(f"\n--- 第 {tool_call_count + 1} 次模型调用 ---")
        r=client.chat.completions.create(
            model="glm-4-flash",
            messages=messages,
            temperature=0.1,
            max_tokens=1024,
            tools=tools
        )
        msg=r.choices[0].message
        if not msg.tool_calls:
            print(f"AI：{msg.content}")
            messages.append(msg.model_dump())
            need_answer = False
            break

        print(f"【工具调用】")
        for tc in msg.tool_calls:
            print(f"  工具：{tc.function.name}")
            print(f"  参数：{tc.function.arguments}")

        messages.append(msg.model_dump())
        tool_call_count+=1

        for tc in msg.tool_calls:
            t_name=tc.function.name
            t_args=json.loads(tc.function.arguments)
            t_result=call_tool(t_name,t_args)
            print(f"【执行结果】{t_result}")
            messages.append({
                "role":"tool",
                "tool_call_id":tc.id,
                "content":str(t_result)
            })

    if tool_call_count >= MAX_TOOL_CALLS:
        print("AI：已达到最大工具调用次数，停止执行。")
