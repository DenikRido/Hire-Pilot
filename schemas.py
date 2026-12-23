from pydantic import BaseModel, Field, HttpUrl, field_validator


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

    min_years_experience: float | None = Field(
        default=None,
        ge=0
    )

    # Validate mandatory text fields
    @field_validator(
        "source",
        "source_job_id",
        "title",
        "company",
        "description"
    )
    @classmethod
    def require_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be blank")

        return value

    # Clean optional location
    @field_validator("location")
    @classmethod
    def clean_location(cls, value: str | None) -> str | None:

        if value is None:
            return None

        return " ".join(value.split()) or None