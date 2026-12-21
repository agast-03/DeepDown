from memory.state import State
from utils.ai_models import ai_model


class BriefAgent:
    def __init__(self,state:State):
        self.state = state

    def generate_brief(self):
        SYSTEM_PROMPT = """
        You are a resercher and an expert in making detail research brief
        This research brief is used to do further research on various topic
        """
        USER_PROMPT = f"""
        This is a research topic user want to do

        Research Topic: {self.state.user_query} Based on this research topic
        use were asked some questions and here are questions with options.

        Questions for clarification: {self.state.clarify_questions} and here is a
        answer or option seleted or given by user

        Selected answer: {self.state.clarify_answers}

        Now you have full context and Make sure to make a well documented research.

        And follow this example

        <reference_example>
            Research Brief: Developer Adoption of Local SLMs for Code Review (2026)

            Scope: B2B DevTools (Global) | Confidence: High (8/10)

            Executive Summary

            Mid-market engineering teams are increasingly running 7B–14B local Small Language Models (SLMs) on developer laptops for first-pass PR linting to cut cloud API costs and avoid external code leakage. While cloud frontier models still own complex architectural reviews, local models now handle ~60% of routine style and security checks with sub-second latency.

            Key Findings

            • Cost & Privacy Drive Adoption: Teams with 50+ developers cut monthly LLM inference spend by 40%–55% by offloading syntax and secret-scanning checks locally.
            • Hardware Floor: 16GB unified memory (Apple M-series or equivalent) is the baseline threshold for acceptable IDE responsiveness.
            • Primary Limitation: Local SLMs miss cross-repository context, causing a 25% higher false-positive rate on multi-file refactors compared to cloud models.

            Evidence Snapshot


            Metric	Local SLMs (7B–14B)	Cloud Frontier Models	Source
            Median Latency
           	~350 ms	~1,800 ms	[DevOps Benchmark, 2026]
            Multi-File Accuracy
           	64%	89%	[arXiv CodeEval, 2026]


            Recommendations

            1. Route by Complexity: Run local SLMs on single-file diffs; escalate multi-file PRs to cloud APIs.
            2. Enforce AST Context: Pair local models with local tree-sitter/AST chunking to reduce false positives.

            Caveats & Gaps

            Data skews toward Python/TypeScript teams; enterprise Java/.NET benchmarks remain sparse.

        </reference_example>

        Rules: Match the exact section order, brevity, and citation style above. Never invent metrics—log missing data under "Caveats & Gaps".

        """
        TEMP = 0.7

        brief = ai_model(
            system_prompt= SYSTEM_PROMPT,
            user_prompt= USER_PROMPT,
            temp= TEMP
        )

        self.state.brief = brief or ""

        return {"brief": self.state.brief}
