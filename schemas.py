from pydantic import BaseModel, Field, HttpUrl


class JobListing(BaseModel):
    source: str
    source_job_id: str
    title: str
    company: str
    description: str
    application_url: HttpUrl
    location: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)
    min_years_experience: float | None = Field(default=None, ge=0)