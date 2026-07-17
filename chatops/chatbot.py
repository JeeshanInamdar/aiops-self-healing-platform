from fastapi import FastAPI
from pydantic import BaseModel

from fastapi.responses import FileResponse

import google.generativeai as genai
import json
import os

app = FastAPI()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)


class UserQuery(BaseModel):
    question: str


def read_file(filename):

    try:

        with open(filename, "r") as f:
            return f.read()

    except FileNotFoundError:
        return "No data available"


@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/ask")
def ask_ai(query: UserQuery):

    incidents = read_file(
        "/app/aiops_data/incidents.jsonl"
    )

    events = read_file(
        "/app/aiops_data/events.jsonl"
    )

    mttr = read_file(
        "/app/aiops_data/mttr_report.jsonl"
    )

    context = f"""
You are an AIOps Incident Assistant.

IMPORTANT RULES:
- Only answer using the supplied data.
- Do not invent incidents.
- If no incidents exist, explicitly say:
  "No incident data available."

Incident Data:
{incidents}

Event Data:
{events}

MTTR Data:
{mttr}
"""


    response = model.generate_content(
        context + "\n\nQuestion: "
        + query.question
    )

    return {
        "answer": response.text
    }
