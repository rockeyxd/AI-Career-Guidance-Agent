import json
import time
from google import genai
from google.genai import types

from app.core.config import settings
from app.models.schemas import (
    CareerAnalysisRequest,
    CareerAnalysisResponse,
    CoachChatRequest,
    CoachChatResponse,
    AgentStepLog,
)
from app.services.fallback_engine import generate_smart_simulation, generate_simulation_chat


SYSTEM_ORCHESTRATOR_PROMPT = """You are CareerNexus AI, an elite 4-agent career intelligence system combining:
1. PROFILE_AUDITOR: Evaluates candidate readiness (0-100), core strengths, critical gaps, and 6 skill radar dimensions.
2. MARKET_SCOUT: Benchmarks 3 realistic, high-growth role trajectories with accurate INR LPA and Global USD salary bands.
3. ROADMAP_ARCHITECT: Designs a 3-sprint, milestone-driven execution roadmap tailored to the candidate's timeline.
4. INTERVIEW_COACH: Crafts high-impact, metric-driven resume power bullets and realistic interview questions with ideal hiring signals.

Return strictly valid JSON matching the requested schema. Be concrete, encouraging, and grounded in real industry hiring bars.
"""


class CareerAgentOrchestrator:
    def __init__(self):
        self.client = None
        if settings.has_valid_api_key:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def _call_gemini_structured(self, prompt: str) -> tuple[dict, str]:
        models_to_try = [settings.PRIMARY_MODEL, settings.FALLBACK_MODEL]
        last_err = None

        for model_name in models_to_try:
            try:
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_ORCHESTRATOR_PROMPT,
                        temperature=0.35,
                        response_mime_type="application/json",
                        response_schema=CareerAnalysisResponse,
                    ),
                )
                parsed = json.loads(response.text)
                return parsed, model_name
            except Exception as exc:
                last_err = exc
                continue

        raise RuntimeError(f"All Gemini models failed: {last_err}")

    def run_pipeline(self, req: CareerAnalysisRequest) -> CareerAnalysisResponse:
        if not self.client:
            return generate_smart_simulation(req)

        t0 = time.perf_counter()
        user_prompt = f"""
Analyze this candidate profile and generate a complete multi-agent career strategy:
- Name: {req.full_name}
- Current Role / Stage: {req.current_role}
- Experience Level: {req.experience_level}
- Target Role: {req.target_role}
- Preferred Market / Location: {req.location}
- Current Skills: {", ".join(req.skills) if req.skills else "Not specified"}
- Resume / Project Summary: {req.resume_summary or "Not provided"}
- Target Roadmap Timeline: {req.timeline_weeks} weeks

Ensure skill_radar has exactly 6 axes, recommended_roles has 3 roles, roadmap has 3 sprints, resume_upgrades has 3 bullets, interview_questions has 3 questions, and agent_logs has 4 entries (PROFILE_AUDITOR, MARKET_SCOUT, ROADMAP_ARCHITECT, INTERVIEW_COACH).
"""
        try:
            data, model_used = self._call_gemini_structured(user_prompt)
            elapsed_ms = int((time.perf_counter() - t0) * 1000)
            data["mode"] = "Live Gemini Multi-Agent Engine"
            data["model_used"] = model_used
            if not data.get("agent_logs"):
                data["agent_logs"] = [
                    AgentStepLog(
                        agent_id="ORCHESTRATOR",
                        agent_name="4-Agent Gemini Synthesis",
                        status="COMPLETED",
                        latency_ms=elapsed_ms,
                        summary=f"Completed full profile, market, roadmap, and interview synthesis via {model_used}.",
                    ).model_dump()
                ]
            return CareerAnalysisResponse(**data)
        except Exception:
            fallback = generate_smart_simulation(req)
            fallback.mode = "Fallback Simulation (Gemini API unreachable or key invalid)"
            return fallback

    def run_coach_chat(self, req: CoachChatRequest) -> CoachChatResponse:
        if not self.client:
            return generate_simulation_chat(req)

        history_text = "\n".join([f"{t.role.upper()}: {t.content}" for t in req.history[-6:]])
        prompt = f"""
You are an executive technical & career interview coach helping a candidate prepare for: {req.target_role}.
Candidate skills: {", ".join(req.skills)}.

Recent conversation:
{history_text}

Candidate's latest message/answer:
{req.message}

Evaluate their response concisely, give actionable feedback with a short status badge, and ask one sharp follow-up interview question.
"""
        for model_name in [settings.PRIMARY_MODEL, settings.FALLBACK_MODEL]:
            try:
                res = self.client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.4,
                        response_mime_type="application/json",
                        response_schema=CoachChatResponse,
                    ),
                )
                return CoachChatResponse(**json.loads(res.text))
            except Exception:
                continue

        return generate_simulation_chat(req)


orchestrator = CareerAgentOrchestrator()
