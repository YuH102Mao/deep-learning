import os
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI, base_url
from langchain_openai import ChatOpenAI

def get_openai_key():
    # find_dotenv() 会自动向上查找项目根目录的.env文件，解决路径问题
    _ = load_dotenv(find_dotenv())
    # 找不到密钥时会抛出明确的KeyError，方便排查
    return os.environ['OPENAI_API_KEY']

def get_qianwen_key():
    _ = load_dotenv(find_dotenv())
    return os.environ['QIANWEN_API_KEY']


client = OpenAI(
    api_key=get_openai_key()
)

client_deepseek = OpenAI(
    api_key=get_qianwen_key(),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)


def get_completion(prompt, model="gpt-5.5", timeout=60):
    """
    调用OpenAI API获取回复，包含自动重试和超时处理
    """
    response = client.responses.create(
        model=model,
        input=prompt,
        timeout=timeout
    )
    return response.output_text


def get_completion_qianwen(prompt,temperature=0,model="qwen3.6-flash", timeout=60):
    response = client_deepseek.chat.completions.create(
        model=model,
        messages=[
            {'role': 'system', 'content': prompt},
        ],
        temperature=temperature,
        timeout=timeout
    )
    return response.choices[0].message.content

def get_completion_from_messages(messages, model="qwen3.6-flash", temperature=0,max_tokens=500):
    client = OpenAI(
        api_key=get_qianwen_key(),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
    )
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens, # 这决定模型输出的最大的 token 数
    )
    return response.choices[0].message.content

chat = ChatOpenAI(
    model="qwen3.6-flash",               # 通义千问的模型 ID
    temperature=0.0,
    openai_api_key=get_qianwen_key(),
    openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

