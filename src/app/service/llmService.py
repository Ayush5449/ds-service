from typing import Optional
import os
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_mistralai import ChatMistralAI
from app.service.Expense import Expense
from langchain_core.utils.function_calling import convert_to_openai_tool
from dotenv import load_dotenv, dotenv_values 


class LLMService:
    def __init__(self):
        load_dotenv()
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                "system",
                "You are an expert extraction algorithm. "
                "Only extract relevant information from the text. "
                "If you do not know the value of an attribute asked to extract. "
                "return null for the attribute's value.",
                ),
                ("human", "{text}")
            ]
        )
        self.apikey = os.getenv('OPENAI_API_KEY')
        self.llm = ChatMistralAI(api_key=self.apikey, model="mistral-large-latest")
        self.runnable = self.prompt | self.llm.with_structured_output(schema=Expense)

    def runLLM(self, message):
       try:
          result = self.runnable.invoke({"text": message})
          print("Raw LLM result:", result)

          if hasattr(result, "dict"):
            return result.dict()
          return result
       except Exception as e:
          print(" LLM Error:", str(e))
          return {"error": str(e)}

