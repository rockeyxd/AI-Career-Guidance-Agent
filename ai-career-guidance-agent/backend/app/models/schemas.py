from typing import List, Optional
from pydantic import BaseModel, Field


class CareerAnalysisRequest(BaseModel):
    full_name: str = Field(..., min_length=1, description="Candidate name")
    current_role: str = Field(..., description="Current academic year, degree, or job title")
    experience_level: str = Field(..., description="Student / Fresher, 1-3 YOE, 3-6 YOE, Senior")
    target_role: str = Field(..., description="Desired career destination")
    location: str = Field(default="Bengaluru, India", description="Preferred job market")
    skills: List[str] = Field(default_factory=list, description="Current technical and domain skills")
    resume_summary: str = Field(default="", description="Projects, achievements, or pasted resume text")
    timeline_weeks: int = Field(default=12, ge=4, le=52)


class SkillAxis(BaseModel):
    axis: str
    current_score: int
    target_score: int


class RoleMatch(BaseModel):
    title: str
    fit_score: int
    salary_range_inr: str
    salary_range_global: str
    demand_trend: str
    key_differentiator: str


class RoadmapPhase(BaseModel):
    phase: str
    duration: str
    focus_theme: str
    deliverable: str
    action_items: List[str]
    tools: List[str]


class InterviewQuestion(BaseModel):
    category: str
    difficulty: str
    question: str
    ideal_signal: str


class AgentStepLog(BaseModel):
    agent_id: str
    agent_name: str
    status: str
    latency_ms: int
    summary: str


class CareerAnalysisResponse(BaseModel):
    mode: str
    model_used: str
    readiness_score: int
    executive_verdict: str
    strengths: List[str]
    critical_gaps: List[str]
    skill_radar: List[SkillAxis]
    recommended_roles: List[RoleMatch]
    roadmap: List[RoadmapPhase]
    resume_upgrades: List[str]
    interview_questions: List[InterviewQuestion]
    agent_logs: List[AgentStepLog]


class ChatTurn(BaseModel):
    role: str
    content: str


class CoachChatRequest(BaseModel):
    target_role: str
    skills: List[str] = Field(default_factory=list)
    message: str
    history: List[ChatTurn] = Field(default_factory=list)


class CoachChatResponse(BaseModel):
    reply: str
    feedback_badge: str
    follow_up_prompt: str
