from pydantic import BaseModel

class PropertyQuestionInput(BaseModel):
    question: str

class PropertyAnswerResponse(BaseModel):
    answer: str