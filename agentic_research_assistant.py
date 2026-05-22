import json
import textwrap
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class StepResult:
    step: str
    output: str


class Planner:
    def plan(self, topic: str) -> List[str]:
        return [
            f"Clarify the topic: {topic}",
            "Search for relevant sources",
            "Extract key points",
            "Draft a structured answer",
            "Review for missing facts and revise",
        ]


class SearchTool:
    def search(self, query: str) -> List[str]:
        try:
            from bs4 import BeautifulSoup
        except ImportError:
            return ["Install beautifulsoup4 first: pip install beautifulsoup4"]

        url = f"https://duckduckgo.com/html/?q={urllib.parse.quote(query)}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            html = r.read().decode("utf-8", errors="ignore")

        soup = BeautifulSoup(html, "html.parser")
        results = []

        for item in soup.select(".result"):
            title = item.select_one(".result__title")
            snippet = item.select_one(".result__snippet")

            title_text = title.get_text(" ", strip=True) if title else ""
            snippet_text = snippet.get_text(" ", strip=True) if snippet else ""

            if title_text or snippet_text:
                if title_text and snippet_text:
                    results.append(f"{title_text} — {snippet_text}")
                else:
                    results.append(title_text or snippet_text)

            if len(results) >= 5:
                break

        return results or ["No snippets found. Try another query."]


class WriterAgent:
    def draft(self, topic: str, sources: List[str]) -> str:
        source_text = "\n".join(f"- {s}" for s in sources[:5])
        return textwrap.dedent(
            f"""
            Topic: {topic}

            Key findings:
            {source_text}

            Draft summary:
            This assistant gathers sources, plans the workflow, and produces a concise answer.
            It demonstrates tool use, planning, reflection, and a multi-agent style pipeline.
            """
        ).strip()


class ReviewerAgent:
    def review(self, draft: str) -> Dict[str, Any]:
        issues = []
        if len(draft) < 200:
            issues.append("Draft is too short")
        if "source" not in draft.lower():
            issues.append("Missing source discussion")
        return {"needs_revision": bool(issues), "issues": issues}


class AgenticResearchAssistant:
    def __init__(self):
        self.planner = Planner()
        self.search_tool = SearchTool()
        self.writer = WriterAgent()
        self.reviewer = ReviewerAgent()

    def run(self, topic: str) -> Dict[str, Any]:
        plan = self.planner.plan(topic)
        sources = self.search_tool.search(topic + " generative AI")
        draft = self.writer.draft(topic, sources)
        review = self.reviewer.review(draft)

        if review["needs_revision"]:
            draft += "\n\nRevision: Added source-based workflow and reflection loop."

        return {
            "plan": plan,
            "sources": sources,
            "output": draft,
            "review": review,
        }


if __name__ == "__main__":
    import sys

    topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Agentic AI"
    agent = AgenticResearchAssistant()
    result = agent.run(topic)
    print(json.dumps(result, indent=2))