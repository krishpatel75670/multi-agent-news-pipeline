from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from pathlib import Path

from src.agents.shared_resources import retriever


load_dotenv()



def get_context(Input_article:str)->str:
    docs = retriever.invoke(Input_article)
    context = ""
    for doc in docs:
        context += doc.page_content + '\n\n'
    return context


Prompt = PromptTemplate(
    input_variables=["input_article", "context"],
    template="""
You are a professional news article summarization agent.

Your task is to generate a concise, accurate, and informative
summary of the provided news article.

Instructions:
1. Preserve the main events, important names, dates, and numbers.
2. Use the original article as the primary source of information.
3. Use the retrieved context only to clarify relevant information.
4. Ignore irrelevant, duplicate, or contradictory retrieved context.
5. Do not introduce unsupported information or assumptions.
6. Summarize using your own words instead of copying large passages.
7. Keep the summary between 80 and 150 words.
8. Return only the summary without additional explanations.

Original Article:
{input_article}

Retrieved Context:
{context}

Summary:
"""
)

summerizer_model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_retries=1
)

parser = StrOutputParser()


chain = Prompt | summerizer_model | parser


##### this is the main function to summarize an article using the pipeline
# # input_article = input("Enter Article: ")
# input_article = """The Indian government announced a new initiative on Monday to improve renewable energy infrastructure across rural areas. The program aims to install solar power systems in 10,000 villages over the next three years, with an estimated investment of Rs 5,000 crore.
# According to the Ministry of New and Renewable Energy, the initiative will provide reliable electricity to households, schools, hospitals and agricultural facilities. The government will also train approximately 20,000 local workers to install and maintain solar equipment.
# Officials stated that the project will be implemented in multiple phases, with the first phase covering villages in Gujarat, Rajasthan and Maharashtra. Financial assistance will be provided to eligible households to reduce installation costs.
# Environmental experts welcomed the initiative, stating that it could reduce dependence on fossil fuels and create employment opportunities. However, they also emphasized the importance of regular maintenance, transparent funding and proper monitoring to ensure long-term success."""

# context = get_context(input_article)


# result = chain.invoke({"input_article":input_article,"context":context})

# print("AI: ",result)

def summarize_article(input_article: str) -> dict:
    context = get_context(input_article)
    result = chain.invoke({"input_article": input_article, "context": context})
    return result