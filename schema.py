from typing import Optional

from pydantic import BaseModel, Field


class Extracted(BaseModel):
    job_title: Optional[str] = Field(None, description="The role being hired for")
    company: Optional[str] = Field(None, description="Hiring company name")
    location: Optional[str] = Field(None, description="City or country of the job")
    employment_type: Optional[str] = Field(
        None, description="full-time, part-time, contract or internship")
    remote: Optional[bool] = Field(None, description="true if remote work is allowed")
    salary_min: Optional[int] = Field(None, description="Lower salary bound as a whole number")
    salary_max: Optional[int] = Field(None, description="Upper salary bound as a whole number")
    salary_currency: Optional[str] = Field(None, description="Currency code such as USD or PKR")
    skills: list[str] = Field(default_factory=list, description="Required skills")
    application_deadline: Optional[str] = Field(None, description="Deadline as written in the text")