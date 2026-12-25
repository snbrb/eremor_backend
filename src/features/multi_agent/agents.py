from  langchain.agents import create_agent
from ..langchain.utils.shared import model
from .tools import get_architecture_rules,get_coding_standards,get_testing_standards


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

testing_agent = create_agent(
    model=model, tools=[get_testing_standards],
    system_prompt="""
     You are a software quality assurance. 
     look into the code and test with it
    """
)



TASK = "Implement a user registration API using FastAPI"
CONFIG = {"recursion_limit": 10}



def run_agent(agent, prompt):
    result = agent.invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        config=CONFIG,
    )
    return result["messages"][-1].text


def execute_request():
    design = run_agent(architect_agent, TASK)

    code = run_agent(
        developer_agent,
        f"{TASK}\n\nFollow this design:\n{design}",
    )

    review = run_agent(
        testing_agent,
        f"{TASK}\n\nReview and test this code:\n{code}",
    )

    print(review)









    

if __name__ == "__main__":
    execute_request()