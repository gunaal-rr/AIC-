from pydantic import BaseModel, EmailStr
from typing import List


class Receiver(BaseModel):
    name: str
    email: EmailStr
    company: str


class User(BaseModel):
    email: EmailStr
    idea: str


class EmailCampaignRequest(BaseModel):
    user: User
    receivers: List[Receiver]