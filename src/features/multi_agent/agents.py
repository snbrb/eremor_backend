from  langchain.agents import create_agent
from pydantic import BaseModel
from ..langchain.utils.shared import model
from .tools import get_architecture_rules,get_coding_standards,get_testing_standards
from langchain_core.runnables import RunnableConfig

architect_agent = create_agent(
    model=model,
    tools=[get_architecture_rules],
    system_prompt="""
    You are a software architect.
    Analyse requirements and design solutions.
    Do not modify source code.
    Always retrieve architecture rules before designing a solution.
    """
)


developer_agent = create_agent(
    model=model, tools=[get_coding_standards],
    system_prompt="""
     You are a software developer. 
     implement the tasks. code should behighly efficient and readable code 
    """
)

class ReviewResult(BaseModel):
    approved: bool
    problems: list[str]  # must be fixed
    suggestions: list[str]  # optional improvements
    blocking_issues: list[str]



testing_agent = create_agent(
    model=model, tools=[get_testing_standards],
    response_format=ReviewResult,
    system_prompt="""
     You are a software quality assurance. 
     Review the code. You cannot execute it, so never claim that tests passed.
     Put defects and broken rules that must be fixed in problems.
     Put optional improvements in suggestions.
     Set approved to true when there are no problems, even if there are suggestions.
    """
)



TASK = "Implement a user registration API using FastAPI"
CONFIG : RunnableConfig = {"recursion_limit": 10}



def run_agent(agent, prompt):
    result = agent.invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        config=CONFIG,
    )
    return result["messages"][-1].text


def run_review(prompt) -> ReviewResult:
    result = testing_agent.invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        config=CONFIG,
    )
    return result["structured_response"]


def execute_request():
    design = run_agent(architect_agent, TASK)

    code = run_agent(
        developer_agent,
        f"{TASK}\n\nFollow this design:\n{design}",
    )

    review = run_review(
        f"{TASK}\n\nReview and test this code:\n{code}",
    )

    print(review)









    

if __name__ == "__main__":
    execute_request()