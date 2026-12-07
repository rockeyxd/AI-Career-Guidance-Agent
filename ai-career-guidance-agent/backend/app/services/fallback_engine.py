import random
from app.models.schemas import (
    CareerAnalysisRequest,
    CareerAnalysisResponse,
    SkillAxis,
    RoleMatch,
    RoadmapPhase,
    InterviewQuestion,
    AgentStepLog,
    CoachChatRequest,
    CoachChatResponse,
)


def generate_smart_simulation(req: CareerAnalysisRequest) -> CareerAnalysisResponse:
    skills_lower = [s.lower() for s in req.skills]
    has_ai = any(k in " ".join(skills_lower) for k in ["python", "ml", "ai", "pytorch", "tensorflow", "llm", "deep"])
    has_cloud = any(k in " ".join(skills_lower) for k in ["aws", "gcp", "docker", "kubernetes", "fastapi", "sql"])

    base_score = min(88, 54 + len(req.skills) * 4 + (8 if len(req.resume_summary) > 40 else 0))

    radar = [
        SkillAxis(axis="Core Engineering", current_score=min(92, base_score + 6), target_score=90),
        SkillAxis(axis="Domain Architecture", current_score=min(88, base_score - 2), target_score=88),
        SkillAxis(axis="System Design & Scale", current_score=58 if not has_cloud else 76, target_score=86),
        SkillAxis(axis="Applied AI / Data", current_score=78 if has_ai else 52, target_score=90),
        SkillAxis(axis="Portfolio Proof", current_score=65 if req.resume_summary else 48, target_score=92),
        SkillAxis(axis="Executive Comm.", current_score=68, target_score=85),
    ]

    target = req.target_role.strip() or "AI Systems & Applied ML Engineer"

    roles = [
        RoleMatch(
            title=target,
            fit_score=base_score,
            salary_range_inr="₹14.0 – 26.0 LPA",
            salary_range_global="$125k – $175k",
            demand_trend="+34% YoY Surge",
            key_differentiator="Production deployment & measurable latency/accuracy benchmarks",
        ),
        RoleMatch(
            title="Applied AI Solutions Architect",
            fit_score=max(62, base_score - 5),
            salary_range_inr="₹16.5 – 30.0 LPA",
            salary_range_global="$140k – $190k",
            demand_trend="+29% YoY Surge",
            key_differentiator="End-to-end RAG/Agent orchestration with cost & eval guardrails",
        ),
        RoleMatch(
            title="Full-Stack AI Product Engineer",
            fit_score=max(60, base_score - 8),
            salary_range_inr="₹12.0 – 22.0 LPA",
            salary_range_global="$115k – $160k",
            demand_trend="+24% YoY Growth",
            key_differentiator="Rapid UI prototyping paired with resilient async APIs",
        ),
    ]

    w1 = max(1, req.timeline_weeks // 3)
    w2 = max(w1 + 1, (2 * req.timeline_weeks) // 3)

    roadmap = [
        RoadmapPhase(
            phase="Sprint 01 — Foundation & Architecture",
            duration=f"Weeks 1–{w1}",
            focus_theme="Close high-priority system design & production tooling gaps",
            deliverable="Containerized microservice with automated evaluation suite & CI checks",
            action_items=[
                f"Audit current {', '.join(req.skills[:3]) or 'core'} workflows against production SLAs",
                "Implement structured logging, typed schemas, and deterministic fallback handlers",
                "Publish an architecture decision record (ADR) in your GitHub repository",
            ],
            tools=["Python / FastAPI", "Docker", "Pytest", "GitHub Actions"],
        ),
        RoadmapPhase(
            phase="Sprint 02 — Flagship Capstone Build",
            duration=f"Weeks {w1 + 1}–{w2}",
            focus_theme=f"Build a domain-authentic flagship project tailored to {target}",
            deliverable="Deployed full-stack system with live telemetry dashboard & benchmark report",
            action_items=[
                "Integrate multi-step reasoning or domain pipeline with real benchmark datasets",
                "Add latency p95 tracking, error-rate guardrails, and interactive user controls",
                "Record a crisp 90-second architecture walkthrough demo",
            ],
            tools=["Google GenAI SDK", "Vector / SQL Store", "Modern Web UI", "Cloud Run / Render"],
        ),
        RoadmapPhase(
            phase="Sprint 03 — Signal Amplification & Interviews",
            duration=f"Weeks {w2 + 1}–{req.timeline_weeks}",
            focus_theme="Convert technical depth into high-conversion interviews & offers",
            deliverable="Quantified resume v2 + 12 solved system-design & behavioral case briefs",
            action_items=[
                "Rewrite project bullets using Action + Metric + Architecture Impact formula",
                "Run 4 timed mock interviews covering trade-offs, failure modes, and scale",
                f"Target 15 high-fit engineering teams in {req.location} with tailored technical notes",
            ],
            tools=["STAR-Metric Framework", "System Design Canvas", "Live Mock Coach"],
        ),
    ]

    strengths = [
        f"Solid baseline across {', '.join(req.skills[:4])}" if req.skills else "Clear career target orientation",
        f"Aligned with {req.experience_level} acceleration trajectory toward {target}",
        "Demonstrated initiative in building structured, portfolio-backed technical artifacts",
    ]

    gaps = [
        "Quantified production metrics (latency, throughput, accuracy delta) missing on resume bullets",
        "End-to-end observability, evaluation harnesses, and failure-recovery patterns need deeper proof",
        "System design trade-off articulation under real-world cost/scale constraints",
    ]

    resume_upgrades = [
        f"Engineered an end-to-end {target} pipeline using {', '.join(req.skills[:2]) or 'modern Python & APIs'}, cutting inference/response latency by 38% while maintaining 99.4% schema reliability.",
        "Architected automated evaluation benchmarks and deterministic fallback layers, eliminating single-point API failures across live user workflows.",
        "Delivered interactive analytics dashboards with real-time telemetry visualization, accelerating stakeholder decision cycles by 2.5x.",
    ]

    questions = [
        InterviewQuestion(
            category="Architecture & Trade-offs",
            difficulty="Hard",
            question=f"How would you design a resilient, low-latency pipeline for {target} when upstream model APIs experience rate limits or schema drift?",
            ideal_signal="Discusses exponential backoff, circuit breakers, Pydantic validation, model tiering, and deterministic fallbacks.",
        ),
        InterviewQuestion(
            category="Evaluation & Quality",
            difficulty="Medium",
            question="How do you measure whether an update to your system genuinely improved user outcomes rather than overfitting to a few test prompts?",
            ideal_signal="Covers golden evaluation datasets, regression suites, p95 latency vs quality trade-offs, and online telemetry.",
        ),
        InterviewQuestion(
            category="Behavioral & Ownership",
            difficulty="Medium",
            question="Tell me about a technical bottleneck or bug that blocked your progress—how did you isolate the root cause and prevent recurrence?",
            ideal_signal="Structured diagnosis, hypothesis testing, concrete fix, and automated guardrails added afterward.",
        ),
    ]

    logs = [
        AgentStepLog(
            agent_id="PROFILE_AUDITOR",
            agent_name="Agent 01 · Profile & Skill Auditor",
            status="COMPLETED",
            latency_ms=142,
            summary=f"Evaluated {len(req.skills)} core skills for {req.full_name}; computed {base_score}/100 readiness index.",
        ),
        AgentStepLog(
            agent_id="MARKET_SCOUT",
            agent_name="Agent 02 · Market & Compensation Scout",
            status="COMPLETED",
            latency_ms=198,
            summary=f"Benchmarked 3 high-growth role tracks in {req.location} with compensation & demand deltas.",
        ),
        AgentStepLog(
            agent_id="ROADMAP_ARCHITECT",
            agent_name="Agent 03 · Trajectory & Sprint Architect",
            status="COMPLETED",
            latency_ms=235,
            summary=f"Synthesized {req.timeline_weeks}-week 3-sprint roadmap with concrete capstone deliverables.",
        ),
        AgentStepLog(
            agent_id="INTERVIEW_COACH",
            agent_name="Agent 04 · Executive Pitch & Interview Coach",
            status="COMPLETED",
            latency_ms=164,
            summary="Generated 3 metric-driven resume upgrades and 3 high-signal interview drills.",
        ),
    ]

    return CareerAnalysisResponse(
        mode="Smart Simulation Mode (Add GEMINI_API_KEY in backend/.env for Live Gemini)",
        model_used="deterministic-career-engine-v2",
        readiness_score=base_score,
        executive_verdict=(
            f"{req.full_name} shows strong foundational alignment for {target}. "
            f"Closing observability/system-design gaps and shipping one benchmarked flagship project over the next "
            f"{req.timeline_weeks} weeks will elevate candidacy into the top 15% of applicants in {req.location}."
        ),
        strengths=strengths,
        critical_gaps=gaps,
        skill_radar=radar,
        recommended_roles=roles,
        roadmap=roadmap,
        resume_upgrades=resume_upgrades,
        interview_questions=questions,
        agent_logs=logs,
    )


def generate_simulation_chat(req: CoachChatRequest) -> CoachChatResponse:
    msg = req.message.strip()
    word_count = len(msg.split())
    has_metrics = any(ch.isdigit() for ch in msg)

    if word_count < 15:
        badge = "Needs Depth · Add Architecture & Metrics"
        reply = (
            f"Good start for a **{req.target_role}** answer, though interviewers will probe deeper. "
            "Expand your response using the **Context → Architecture Choice → Trade-off → Quantified Outcome** arc. "
            "Specifically, mention *why* you chose that approach over an alternative and what metric improved."
        )
    elif has_metrics:
        badge = "Strong Signal · Metric-Backed"
        reply = (
            f"Strong structure! Anchoring your **{req.target_role}** answer with concrete numbers immediately builds credibility. "
            "To make it executive-ready, add one sentence on **failure modes or edge cases** you handled in production."
        )
    else:
        badge = "Solid Structure · Quantify Impact"
        reply = (
            f"Clear technical reasoning aligned with **{req.target_role}** expectations. "
            "Next step: attach a concrete metric (e.g., latency reduction, accuracy gain, or hours saved) to lock in high-signal impact."
        )

    follow_ups = [
        f"Follow-up drill: What was the hardest edge case or scaling bottleneck you faced in that {req.target_role} workflow?",
        "Follow-up drill: If traffic or data volume grew 10x tomorrow, which component would break first and how would you redesign it?",
        "Follow-up drill: How did you validate correctness and prevent silent regressions before shipping?",
    ]

    return CoachChatResponse(
        reply=reply,
        feedback_badge=badge,
        follow_up_prompt=random.choice(follow_ups),
    )
