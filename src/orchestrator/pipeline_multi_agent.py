# smaller pipeline for multi-agent news processing
from src.agents.pipeline_summerizer import summarize_article
from src.agents.pipeline_qa import answer_query
from src.agents.pipeline_factchecker import fact_check_claim

# import tool decorator from langchain.tools
from langchain_classic.tools import tool
from langsmith import Client
from langchain_core.prompts import PromptTemplate

# import agents and chat models from langchain
from langchain_classic.agents import create_react_agent,AgentExecutor
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_retries=1
)

@tool
def summarize_article_tool(input_article: str) -> str:
    """
    Summarizes a news article.

    Args:
        input_article (str): The news article to summarize.

    Returns:
        dict: A dictionary containing the summary of the article.
    """
    return summarize_article(input_article)

@tool
def answer_query_tool(query: str) -> str:  
    """
    Answers a user's question based on retrieved news context.

    Args:
        query (str): The user's question.

    Returns:
        dict: A dictionary containing the answer to the question.
    """
    return answer_query(query)

@tool
def fact_check_claim_tool(claim: str) -> str:
    """
    Fact-checks a claim based on retrieved news context.

    Args:
        claim (str): The claim to fact-check.

    Returns:
        dict: A dictionary containing the verdict, explanation, and evidence.
    """
    return fact_check_claim(claim)

Tools = [summarize_article_tool, answer_query_tool, fact_check_claim_tool]


#prompt template for fact checking a claim

client = Client()
prompt = client.pull_prompt("hwchase17/react", dangerously_pull_public_prompt=True)


instructions = """
You are a multi-agent news processing orchestrator.

- Select the appropriate tool for the user's request.
- Use multiple tools when necessary.
- Ensure every tool input is self-contained.
- Resolve ambiguous references using the original user request.
- Preserve relevant names, dates and event details.
- Include supporting evidence and source IDs in the final answer.
- Never fabricate information.
"""

prompt = PromptTemplate.from_template(
    instructions + "\n\n" + prompt.template
)


# print("prompt loaded!")

agent = create_react_agent(
    llm = llm,
    tools = Tools,
    prompt = prompt
)
# print("agent created!")

agent_executor = AgentExecutor(
    agent = agent,
    tools = Tools,
    verbose = True
)
# print("agent executor created!")



########### Example usage of the multi-agent news processing pipeline ###########


# input = """Summarize the following news passage in 2-3 sentences:
# Australia won by two wickets by running a bye on the final ball of the closing Group A tie on September 30, which ensured they reached the semifinals and ended India's hopes.

# Then answer the following question:
# How did Australia score the winning run in their final Group A match on September 30?

# Finally, fact-check this claim:
# Australia won their final Group A cricket match on September 30 by five wickets.

# Provide the summary, answer, fact-check verdict, supporting evidence and source IDs."""

# response = agent_executor.invoke({"input":input})

# print("Agent Response: ", response["output"])





def run_multi_agent_pipeline(input_text: str) -> str:
    """
    Runs the multi-agent news processing pipeline.

    Args:
        input_text (str): The input text containing the news passage, question, and claim.

    Returns:
        str: The output text containing the results from the multi-agent pipeline.
    """
    return agent_executor.invoke({"input": input_text})["output"]