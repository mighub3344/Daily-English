
import os
import random
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

# =========================
# 基本设置
# =========================

API_KEY = os.environ["OPENROUTER_API_KEY"]

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openrouter/free"

TODAY = datetime.now(
    ZoneInfo("Asia/Tashkent")
).strftime("%Y-%m-%d")

# 每天随机选择一种英语学习主题
TOPICS = [
    "Daily Conversation（日常对话）",
    "News English（新闻英语）",
    "Short Story（短篇小说）",
    "Business English（商务英语）",
    "Travel English（旅游英语）",
    "Workplace English（职场英语）",
    "Life and Culture（生活与文化）",
    "Movie-style Dialogue（原创电影场景对话）"
]

topic = random.choice(TOPICS)

# =========================
# 英语文章生成要求
# =========================

prompt = f"""
You are a professional English teacher.

Create one English learning article for a Chinese student.

Date: {TODAY}
Topic: {topic}

Requirements:

1. English level: A2-B1.
2. English text: 150-250 words.
3. Use natural and practical English.
4. Randomly create an article, story or dialogue
   according to the selected topic.
5. News-style articles should not invent breaking
   news or present unverified current events as facts.
6. Movie-style dialogues must be original,
   not copied from copyrighted movies.

Use the following exact Markdown structure:

# Daily English - {TODAY}

## 1. English Original

Write the complete English article.

## 2. Chinese Translation

Translate the entire article into natural Chinese.
Keep paragraphs aligned with the original.

## 3. Key Vocabulary

Select 8-12 important words or expressions.

For each item provide:
- Word
- IPA pronunciation
- Part of speech
- Chinese meaning
- English explanation
- Common usage or collocation
- One example sentence with Chinese translation

## 4. Useful Expressions

Select 3 useful sentences from the article.

For each sentence provide:
- Original sentence
- Chinese translation
- Grammar or expression explanation
- Practical usage

## 5. Daily Practice

Create 3 questions to test comprehension.
Provide answers at the end.

Important:
- Output Markdown only.
- Do not add introductory comments.
- Ensure the Chinese translation is complete.
- Ensure IPA pronunciations are included.
"""

# =========================
# 调用 OpenRouter API
# =========================

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "X-Title": "Daily English Learning"
}

data = {
    "model": MODEL,
    "messages": [
        {
            "role": "user",
            "content": prompt
        }
    ],
    "temperature": 0.8
}

print("Generating English article...")

response = requests.post(
    API_URL,
    headers=headers,
    json=data,
    timeout=180
)

response.raise_for_status()

result = response.json()

content = result["choices"][0]["message"]["content"]

if not content or not content.strip():
    raise RuntimeError("AI returned empty content.")

# 去除可能出现的 Markdown 代码围栏
content = content.strip()

if content.startswith("```"):
    content = content.split("\n", 1)[1]
    if content.endswith("```"):
        content = content[:-3].strip()

# =========================
# 保存 Markdown 文件
# =========================

folder = Path("articles")
folder.mkdir(exist_ok=True)

file_path = folder / f"{TODAY}.md"

file_path.write_text(
    content + "\n",
    encoding="utf-8"
)

print(f"Article saved: {file_path}")
print("Daily English article generated successfully!")
