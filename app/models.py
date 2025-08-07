
"""
Pydantic Data Models for Requests/Responses and Product Structure
"""

from pydantic import BaseModel
from typing import List, Dict, Optional

class ChatTurn(BaseModel):
    role: str
    content: str

class ChatQuery(BaseModel):
    question: str
    history: List[ChatTurn] = []

class FeatureRequest(BaseModel):
    feature: str
    context: Dict
    history: List[ChatTurn] = []
    extra: Optional[Dict] = None

class ProductRecord(BaseModel):
    HTS_Code: str
    Description: str
    General_Duty_Rate: str
    Special_Duty_Rate: str
    Column2_Duty_Rate: str
    Country_of_Origin: str
    FTA_Program: str
    Product_Material: str
    Alternative_Material: str
    Estimated_Landed_Cost: str
    Year: int
