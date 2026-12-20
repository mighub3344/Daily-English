
import os
import re
import time
import random
import requests

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path


# =========================
# 1. 基本设置
# =========================

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "OPENROUTER_API_KEY is missing. "
        "Please check GitHub Repository Secrets."
    )

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openrouter/free"

TODAY_DATE = datetime.now(
    ZoneInfo("Asia/Tashkent")
).date()

TODAY = TODAY_DATE.strftime("%Y-%m-%d")

ARTICLE_DIR = Path("articles")


# =========================
# 2. 学习主题
# =========================

TOPICS = [
    "Daily Conversation（日常对话）",
    "News English（新闻英语）",
    "Short Story（短篇小说）",
    "Business English（商务英语）",
    "Travel English（旅游英语）",
    "Workplace English（职场英语）",
    "Life and Culture（生活与文化）",
    "Movie-style Dialogue（原创电影场景对话）",
    "Technology and Innovation（科技与创新）",
    "Economy and Finance（经济与金融）",
    "Health and Lifestyle（健康与生活方式）",
    "International Trade（国际贸易）",
    "Science and Education（科学与教育）",
    "Social Issues（社会话题）",
    "Personal Development（个人成长）"
]


# =========================
# 3. 避免主题重复
# =========================

ARTICLE_DIR.mkdir(parents=True, exist_ok=True)

recent_topics = []

for i in range(1, 31):

    old_date = TODAY_DATE - timedelta(days=i)

    old_file = ARTICLE_DIR / f"{old_date.strftime('%Y-%m-%d')}.md"

    if old_file.exists():

        old_content = old_file.read_text(encoding="utf-8")

        match = re.search(
            r"^## Topic:\s*(.+)",
            old_content,
            re.MULTILINE
        )

        if match:
            recent_topics.append(match.group(1).strip())


available_topics = [
    t for t in TOPICS
    if t not in recent_topics[:7]
]

topic = random.choice(
    available_topics or TOPICS
)


# =========================
# 4. 生成学习提示词
# =========================

prompt = f"""
You are an experienced native English teacher
specializing in teaching English to Chinese speakers.

Your student is a Chinese professional who wants
to improve practical English for daily life,
international communication and business.

# Today's Learning Task

Date: {TODAY}
Topic: {topic}
English Level: A2-B1

# Teaching Principles

1. Use natural English that native speakers actually use.
2. Prioritize common vocabulary and practical expressions.
3. Avoid rare words and unnecessarily complicated grammar.
4. Use clear and relatively short sentences.
5. Include useful expressions for daily life and work.
6. Explain difficult points in simple Chinese.
7. Use American English as the default.
8. Do not use unnatural textbook-style expressions.
9. Keep the difficulty suitable for A2-B1 learners.
10. Occasionally introduce slightly more advanced expressions.

# Article Requirements

1. Write an English text of approximately 150-250 words.
2. Use realistic situations and natural language.
3. The format can be an article, short story, dialogue or news-style text.
4. Avoid repeating recent topics and storylines.
5. News-style articles must not invent current events or
   present unverified information as facts.
6. Movie-style dialogues must be completely original.
7. Use a suitable level of vocabulary and grammar.

# Recent Topics

Avoid repeating these recently used topics:

{chr(10).join(recent_topics[:7]) if recent_topics else "No previous topics."}

# Required Markdown Structure

# Daily English - {TODAY}

## Topic: {topic}

## 1. English Original

Write the complete English article or dialogue.

Requirements:
- Approximately 150-250 words.
- Use natural English.
- Divide the text into readable paragraphs.
- Do not insert Chinese into the English original.

## 2. Chinese Translation

Translate the entire English text into natural Chinese.

Requirements:
- Keep paragraphs aligned with the original.
- Do not omit sentences.
- Translate according to the actual context.

## 3. Key Vocabulary

Select important or useful words and expressions
from the article.

Do not force a fixed number. Select as many as
necessary. Common and easy words do not need explanation.

Use this Markdown table:

| No. | Word / Expression | IPA | Part of Speech | Chinese Meaning | Example |
|---|---|---|---|---|---|

Requirements:
- Provide accurate American English IPA.
- Identify the part of speech.
- Provide natural Chinese meanings.
- Include a simple English example.
- Add the Chinese translation of each example.
- Prioritize practical words and common collocations.

## 4. Useful Expressions

Select 3 useful expressions or sentences from the article.

For each expression provide:

- Original expression.
- Chinese meaning.
- Explanation of its usage.
- Whether it is formal, informal or commonly used in daily conversation.
- One additional practical example with Chinese translation.

Prioritize expressions that can be directly used
in daily conversations and workplace communication.

## 5. Daily Practice

Create 3 exercises:

1. One Chinese-to-English translation question.
2. One vocabulary or grammar multiple-choice question.
3. One reading comprehension question.

Provide the correct answers and brief explanations
at the end of this section.

# Final Requirements

- Strictly follow the Markdown structure.
- Output Markdown only.
- Do not add introductory or concluding comments.
- Do not omit any section.
- Ensure the English and Chinese texts are consistent.
- Ensure IPA pronunciations are accurate.
- Prioritize natural, practical and understandable English.
"""


# =========================
# 5. 调用 OpenRouter API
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
    "temperature": 0.8,
    "max_tokens": 5000
}


# =========================
# 6. API 自动重试及错误诊断
# =========================

content = None

print("=" * 50)
print("Generating English article...")
print(f"Date: {TODAY}")
print(f"Topic: {topic}")
print(f"Model: {MODEL}")
print("=" * 50)

for attempt in range(1, 4):

    try:

        print(f"Attempt {attempt}/3")

        response = requests.post(
            API_URL,
            headers=headers,
            json=data,
            timeout=180
        )

        print(f"HTTP Status: {response.status_code}")

        # 检查 HTTP 状态
        if not response.ok:

            print("API Error Response:")
            print(response.text[:3000])

            response.raise_for_status()

        # 解析 JSON
        result = response.json()

        # 检查 API 返回的错误
        if "error" in result:

            raise RuntimeError(
                f"OpenRouter API Error: {result['error']}"
            )

        # 检查 choices
        choices = result.get("choices")

        if not choices:

            raise RuntimeError(
                f"API returned no choices: {str(result)[:2000]}"
            )

        # 获取生成内容
        message = choices[0].get("message", {})

        content = message.get("content")

        finish_reason = choices[0].get("finish_reason")

        print(f"Finish reason: {finish_reason}")

        # 检查生成内容
        if not isinstance(content, str) or not content.strip():

            raise RuntimeError(
                f"AI returned empty or invalid content: "
                f"{str(message)[:2000]}"
            )

        # 检查是否被截断
        if finish_reason == "length":

            raise RuntimeError(
                "AI response was truncated because max_tokens was reached."
            )

        print("API request successful!")

        break

    except Exception as e:

        print(
            f"Attempt {attempt} failed: "
            f"{type(e).__name__}: {e}"
        )

        if attempt == 3:
            raise

        wait_time = attempt * 15

        print(f"Retrying in {wait_time} seconds...")

        time.sleep(wait_time)


if content is None:

    raise RuntimeError(
        "Failed to generate English article."
    )


# =========================
# 7. 清理 Markdown 格式
# =========================

content = content.strip()

if content.startswith("```"):

    content = content.split("\n", 1)[1]

    if content.endswith("```"):

        content = content[:-3].strip()


# =========================
# 8. 检查文章完整性
# =========================

required_sections = [
    "## 1. English Original",
    "## 2. Chinese Translation",
    "## 3. Key Vocabulary",
    "## 4. Useful Expressions",
    "## 5. Daily Practice"
]

for section in required_sections:

    if section not in content:

        raise ValueError(
            f"Missing section: {section}"
        )


# 检查英文原文

match = re.search(
    r"## 1\. English Original\s*(.*?)\s*## 2\.",
    content,
    re.DOTALL
)

if not match:

    raise ValueError(
        "Cannot find English original."
    )

english_text = match.group(1)

words = re.findall(
    r"\b[A-Za-z]+(?:['’-][A-Za-z]+)*\b",
    english_text
)

word_count = len(words)

if word_count < 120:

    raise ValueError(
        f"English article is too short: {word_count} words."
    )


# =========================
# 9. 保存 Markdown 文件
# =========================

file_path = ARTICLE_DIR / f"{TODAY}.md"

file_path.write_text(
    content + "\n",
    encoding="utf-8"
)


# =========================
# 10. 输出运行结果
# =========================

print("=" * 50)

print("English article generated successfully!")

print(f"Date: {TODAY}")

print(f"Topic: {topic}")

print(f"English words: {word_count}")

print(f"Saved to: {file_path}")

print("=" * 50)
