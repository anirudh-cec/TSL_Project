from langgraph.graph import StateGraph,START,END
from typing import TypedDict, Annotated, Optional, NotRequired
from pydantic import BaseModel,Field
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from exception.custom_exception import DocumentPortalException
from logger.custom_logger import CustomLogger
from prompt.prompt_library import Promptlibrary
from utils.state_control import StateControl
from utils.state_control import ServicenowState



state_control = StateControl()
def basic_check(state):
    return state_control.basic_check(state)

def is_sub_categoryfunc(state):
    return state_control.is_sub_categoryfunc(state)

def get_subcategory(state):
    return state_control.get_subcategory(state)

def get_invoiceNumber(state):
    return state_control.get_invoiceNumber(state)

def check_attachments(state):
    return state_control.check_attachments(state)

def open_attachments(state):
    return state_control.open_attachments(state)

graph = StateGraph(ServicenowState)
graph.add_node("basic_check",basic_check)
graph.add_node("check_sub_category", is_sub_categoryfunc)
graph.add_node("get_subcategory",get_subcategory)
graph.add_node("check_attachments",check_attachments)
graph.add_node("get_invoiceNumber",get_invoiceNumber)
graph.add_node("open_attachments",open_attachments)


# Define the workflow edges according to the specified logic
graph.add_edge(START, "basic_check")
graph.add_edge("basic_check", "check_sub_category")

# From check_sub_category: if subcategory exists go to check_attachments, else go to get_subcategory
graph.add_conditional_edges(
    "check_sub_category",
    lambda state: "check_attachments" if state.get("is_sub_category") else "get_subcategory"
)

# After get_subcategory, always go to check_attachments
graph.add_edge("get_subcategory", "check_attachments")

# From check_attachments: if attachments exist go to open_attachments, else go to get_invoiceNumber
graph.add_conditional_edges(
    "check_attachments",
    lambda state: "open_attachments" if state.get("is_attachments") else "get_invoiceNumber"
)

# Both open_attachments and get_invoiceNumber end the workflow
graph.add_edge("open_attachments", END)
graph.add_edge("get_invoiceNumber", END)

workflow = graph.compile()



if __name__ == '__main__':
    input_state: ServicenowState = {
        'category':'ABC',
        'sub_category':'other',
        'ticket_header':"Dear Sir/Madam,  We would like to inform that our grn has been cleared against our invoice no :SOE/193/25-26 grn no :500568577",
        'ticket_details':"""Dear Sir/Madam,

We would like to inform that our grn has been cleared against our invoice no :SOE/193/25-26 grn no :5005685771.  

Please process our iv and provide us the details for the same.  

Awaiting location or store GRN processed (GRN NO ATTACH).""",
        'attachment': '/Users/anirudh/Downloads/TSL_Project_Practice/TSL_Project/attachments/'
    }

    print(workflow.invoke(input_state))
