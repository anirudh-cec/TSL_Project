from langgraph.graph import StateGraph,START,END
from typing import TypedDict, Annotated, Optional, NotRequired,List
from pydantic import BaseModel,Field
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from exception.custom_exception import DocumentPortalException
from logger.custom_logger import CustomLogger
from prompt.prompt_library import Promptlibrary
import operator
import os
import glob
import PyPDF2
from io import BytesIO

load_dotenv()
#llm = ChatOpenAI(model='gpt-4o-mini')

class GetInvvoice(BaseModel):
    invoice_number:Annotated[str,Field(description="Extract the invoice number from the given details")]

class GetOrderNumber(BaseModel):
    order_number:Annotated[str,Field(description="Extract the order number from the given details")]
#invoice_model_pdf = llm.with_structured_output(GetInvvoice)

class ServicenowState(TypedDict, total=False):
    category: str
    sub_category: Optional[str]
    ticket_header: str
    ticket_details: str
    attachment: Optional[str]
    invoice_number: Annotated[list[str],operator.add]
    order_number: Annotated[list[str],operator.add]
    is_sub_category: bool
    is_attachments:bool



class StateControl:
    def __init__(self):
        load_dotenv()
        self.__validate_env()
        self.llm = ChatOpenAI(model='gpt-4o-mini')
        self.invoice_model_pdf = self.llm.with_structured_output(GetInvvoice)
        self.order_model_pdf = self.llm.with_structured_output(GetOrderNumber)


    def __validate_env(self):
        logger = CustomLogger().get_logger("__validate_env")
        try:
            required_vars = ['OPENAI_API_KEY']
            missing_vars = [var for var in required_vars if not os.getenv(var)]
            if missing_vars:
                raise DocumentPortalException(
                    f"Missing environment variables {missing_vars}"
                )
            self.openai_api_key = os.getenv("OPENAI_API_KEY")
        except Exception as e:
            logger.error("Exception occurred in __validate_env", error=str(e))
            raise DocumentPortalException(e)
        
    def basic_check(self,state: ServicenowState) -> ServicenowState:
        logger = CustomLogger().get_logger("basic_check")
        try:
            if not state.get("category"):
                raise DocumentPortalException("Category is missing in the state.")
            if not state.get("ticket_header"):
                raise DocumentPortalException("Ticket header is missing in the state.")
            if not state.get("ticket_details"):
                raise DocumentPortalException("Ticket details are missing in the state.")
            return state
        except Exception as e:
            logger.error("Exception occurred in basic_check", error=str(e))
            raise DocumentPortalException(e)
        
    def is_sub_categoryfunc(self,state: ServicenowState) -> ServicenowState:
        logger = CustomLogger().get_logger("is_sub_category")
        try:
            state["is_sub_category"] = bool(state.get("sub_category"))
            return state
        except Exception as e:
            logger.error("Exception occurred in is_sub_category", error=str(e))
            raise DocumentPortalException(e)
        
    def get_subcategory(self,state: ServicenowState) -> ServicenowState:
        logger = CustomLogger().get_logger("get_subcategory")
        try:
            # Placeholder: in real flow, determine subcategory here
            if not state.get("sub_category"):
                state["sub_category"] = "general"
            return state
        except Exception as e:
            logger.error("Exception occurred in get_subcategory", error=str(e))
            raise DocumentPortalException(e)
        

    def get_invoiceNumber(self,state:ServicenowState) ->ServicenowState:
        logger = CustomLogger().get_logger("get_invoiceNumber")
        try:
            ticket_details_prompt = Promptlibrary(
                state.get("ticket_header", ""),
                state.get("ticket_details", ""),
                state.get('attachment')
            )
            prompt = ticket_details_prompt.get_prompt_from_ticketDetails()
            # Only attempt structured extraction when there is no attachment
            if not state.get('attachment'):
                invoice = self.invoice_model_pdf.invoke(prompt).invoice_number
                state['invoice_number'] = [invoice]
            return state
        except Exception as e:
            logger.error("Exception occurred in get_invoiceNumber", error=str(e))
            raise DocumentPortalException(e)

    def check_attachments(self, state: ServicenowState) -> ServicenowState:
        logger = CustomLogger().get_logger("check_attachments")
        try:
            # Check if attachments exist and are not empty
            attachment = state.get("attachment", "")
            state["is_attachments"] = bool(attachment and attachment.strip())
            return state
        except Exception as e:
            logger.error("Exception occurred in check_attachments", error=str(e))
            raise DocumentPortalException(e)

    def open_attachments(self, state: ServicenowState) -> ServicenowState:
        logger = CustomLogger().get_logger("open_attachments")
        try:
            attachment = state.get("attachment", "")
            
            # Check if attachment is not null/empty
            if not attachment or not attachment.strip():
                raise DocumentPortalException("Attachment path is null or empty")
            
            # Check if the attachment path exists
            if not os.path.exists(attachment):
                raise DocumentPortalException(f"Attachment folder path does not exist: {attachment}")
            
            # Check if it's a directory
            if not os.path.isdir(attachment):
                raise DocumentPortalException(f"Attachment path is not a directory: {attachment}")
            
            # Loop through all files in the folder
            for file_path in glob.glob(os.path.join(attachment, "*")):
                if os.path.isfile(file_path):
                    # Get file extension
                    _, file_extension = os.path.splitext(file_path.lower())
                    
                    if file_extension == '.pdf':
                        # PDF processing logic
                        pdf_text = self._extract_text_from_pdf(file_path)
                        
                        # Use the new prompt method for PDF content analysis
                        pdf_prompt_library = Promptlibrary(
                            state.get("ticket_header", ""),
                            state.get("ticket_details", ""),
                            state.get('attachment')
                        )
                        
                        # Get prompt with PDF text content
                        prompt_invoice = pdf_prompt_library.get_invoice_number_from_attachment_pdf(pdf_text)
                        #prompt1 = prompt_invoice.replace("{{INVOICE_TEXT_PLACEHOLDER}}", pdf_text)
                        

                        prompt_order = pdf_prompt_library.get_order_number_from_attachment_pdf(pdf_text)
                        #prompt2 = prompt_order.replace("{{INVOICE_TEXT_PLACEHOLDER}}", pdf_text)
                        
                        # Extract invoice and order numbers
                        invoice = self.invoice_model_pdf.invoke(prompt_invoice).invoice_number
                        order = self.order_model_pdf.invoke(prompt_order).order_number
                        
                        # Update state with extracted information
                        if 'invoice_number' not in state:
                            state['invoice_number'] = []
                        if 'order_number' not in state:
                            state['order_number'] = []
                            
                        state['invoice_number'].append(invoice)
                        state['order_number'].append(order)
                    elif file_extension == '.png':
                        # PNG processing logic - placeholder
                        pass
                    else:
                        # Raise exception for unsupported formats
                        raise DocumentPortalException(
                            f"Unsupported file format: {file_extension} in file {file_path}. Only PDF and PNG files are supported."
                        )
            
            return state
        except Exception as e:
            logger.error("Exception occurred in open_attachments", error=str(e))
            raise DocumentPortalException(e)

    def _extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text content from a PDF file"""
        logger = CustomLogger().get_logger("_extract_text_from_pdf")
        try:
            text_content = ""
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract text from all pages
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text_content += page.extract_text() + "\n"
            
            return text_content.strip()
        except Exception as e:
            logger.error(f"Exception occurred in _extract_text_from_pdf for file {pdf_path}", error=str(e))
            raise DocumentPortalException(f"Failed to extract text from PDF: {pdf_path}")
