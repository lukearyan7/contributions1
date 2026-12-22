import os
import requests
from pathlib import Path
from google import genai

# Fetch LeetCode daily challenge
url = "https://leetcode.com/graphql"

query = """
query {
  activeDailyCodingChallengeQuestion {
    date
    question {
      questionId
      title
      titleSlug
      difficulty
      content
    }
  }
}
"""

response = requests.post(
    url,
    json={"query": query},
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)

response.raise_for_status()

daily = response.json()["data"][
    "activeDailyCodingChallengeQuestion"
]

question = daily["question"]
date = daily["date"]
title = question["title"]
slug = question["titleSlug"]
difficulty = question["difficulty"]

# Create Gemini client
client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)

prompt = f"""
Solve the following LeetCode problem using Python 3.

Title: {title}
Difficulty: {difficulty}
Problem: {question['content']}

Generate a Markdown document containing:
1. Problem summary
2. Optimal approach
3. Python solution
4. Time complexity
5. Space complexity
6. Example test cases
7. Edge cases

Use the appropriate LeetCode Solution class.
Do not claim the solution has been tested.
"""

result = client.models.generate_content(
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    contents=prompt
)

if not result.text:
    raise RuntimeError("Gemini returned no solution")

# Create solutions folder
folder = Path("solutions")
folder.mkdir(exist_ok=True)

filename = folder / f"{date}-{slug}.md"

content = f"""# {title}

- Date: {date}
- Difficulty: {difficulty}
- Problem: https://leetcode.com/problems/{slug}/
- Status: AI-generated, not verified by LeetCode

{result.text}
"""

filename.write_text(content, encoding="utf-8")

print(f"Solution saved: {filename}")
