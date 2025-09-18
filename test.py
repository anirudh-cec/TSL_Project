from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from typing import TypedDict, Literal,Annotated
from dotenv import load_dotenv
from pydantic import BaseModel, Field



load_dotenv()
model = ChatOpenAI(model='gpt-4o-mini')

class GetInvvoice(BaseModel):
    invoice_number:Annotated[...,str,Field(description="Extract the invoice number from the given details")]


invoice_model_pdf = model.with_structured_output(GetInvvoice)

class DocState(TypedDict):
    ticket_header:str
    ticket_details:str
    attachment_path:str

def get_invoice_number(state:DocState):
    pass



graph = StateGraph(TypedDict)

graph.add_node('get_invoice_number', get_invoice_number)