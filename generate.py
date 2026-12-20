
import os
import time
import requests

from datetime import datetime
from zoneinfo import ZoneInfo


# =========================
# 1. 基本设置
# =========================

API_KEY = os.environ["OPENROUTER_API_KEY"]

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openrouter/free"

TODAY = datetime.now(
    ZoneInfo("Asia/Tashkent")
).strftime("%Y-%m-%d")

OUTPUT_DIR = "articles"

FILENAME = f"{OUTPUT_DIR}/{TODAY}.md"

MAX_RETRIES = 3


# =========================
# 2. 英语学习提示词
# =========================

prompt = f"""
You are an experienced American English teacher
specializing in teaching English to Chinese speakers.

Your student is a Chinese professional working in Central Asia.

The goal is to improve practical English for:
- Daily communication
- Business communication
- Workplace communication
- International trade
- Engineering
- General reading

Generate one English learning article every day.

# Required Markdown Structure

# Daily English - {TODAY}

## Topic: [Choose a suitable topic]

## 1. English Original

- Approximately 150-250 words.
- Use natural American English.
- Target English level: B1-B2.
- Use readable paragraphs.
- No Chinese in this section.
- Topics can include news, technology, business,
  workplace situations, daily life, travel, culture,
  or short stories.
- Prioritize practical everyday and workplace English.
- Avoid unnecessarily complicated grammar and vocabulary.
- Prefer expressions commonly used by native speakers.

## 2. Chinese Translation

- Translate the entire English text naturally.
- Keep paragraphs aligned with the original.
- Do not omit any sentences.
- Ensure the translation accurately reflects the original meaning.

## 3. Learning Notes

### A. Key Vocabulary

- Select useful or difficult words and expressions from the text.
- No fixed number, maximum 5.
- Do not explain basic words unnecessarily.
- Focus on vocabulary that is useful in real communication.

For each entry, provide:

- Word / Expression
- American IPA
- Part of Speech
- Chinese Meaning
- One practical English example with Chinese translation.

Present them as simple individual entries, not a table.

### B. Useful Expressions

- Select useful or difficult practical expressions from the text.
- No fixed number, maximum 5.
- Explain their meanings and usage.
- Indicate whether they are formal, informal,
  or commonly used in daily conversation.
- Provide one additional English example with Chinese translation.

# Final Requirements

- Follow the Markdown structure strictly.
- Output Markdown only.
- Do not add introductory or concluding comments.
- Ensure the English and Chinese content are consistent.
- Keep explanations concise and practical.
- Prioritize natural everyday and workplace English.
- Use American English spelling and expressions.
- Do not include daily exercises, quizzes, tests,
  questions, or homework.
- Do not invent real news, statistics, dates, or quotations.
- If reliable current information is unavailable,
  choose a general educational topic instead.
- Avoid repeating topics unnecessarily.
"""


# =========================
# 3. API 请求配置
# =========================

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com",
    "X-Title": "Daily English Learning",
}

payload = {
    "model": MODEL,
    "messages": [
        {
            "role": "user",
            "content": prompt
        }
    ],
    "temperature": 0.8,
}


# =========================
# 4. 请求与重试机制
# =========================

content = None

for attempt in range(1, MAX_RETRIES + 1):

    try:
        print(
            f"Generating article... "
            f"Attempt {attempt}/{MAX_RETRIES}"
        )

        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        content = (
            result["choices"][0]
            ["message"]["content"]
        )

        if not content or not content.strip():
            raise ValueError("The API returned empty content.")

        break

    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        IndexError,
        TypeError
    ) as e:

        print(f"Error: {e}")

        if attempt == MAX_RETRIES:
            raise RuntimeError(
                "Failed to generate the English article."
            ) from e

        wait_time = attempt * 10

        print(f"Retrying in {wait_time} seconds...")

        time.sleep(wait_time)


# =========================
# 5. 保存 Markdown 文件
# =========================

os.makedirs(OUTPUT_DIR, exist_ok=True)

with open(
    FILENAME,
    "w",
    encoding="utf-8"
) as file:

    file.write(content.strip() + "\n")


# =========================
# 6. 完成提示
# =========================

print("=" * 40)

print("Daily English article generated successfully!")

print(f"Date: {TODAY}")

print(f"File: {FILENAME}")

print("=" * 40)
