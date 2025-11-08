
from openai import OpenAI

client = OpenAI(
    base_url='https://api-inference.modelscope.cn/v1',
    api_key='ms-eb4207b7-b200-43d9-bce2-a49c0b7b43b1', # ModelScope Token
)

response = client.chat.completions.create(
    model='MiniMax/MiniMax-M2', # ModelScope Model-Id
    messages=[
        {
            'role': 'system',
            'content': 'You are a helpful assistant.'
        },
        {
            'role': 'user',
            'content': '你好'
        }
    ],
    stream=False
)
'''
for chunk in response:
    print(chunk.choices[0].delta.content, end='', flush=True)
'''
print(response.choices[0].message.content)