
from langgraph.graph import StateGraph, END
from typing import List, Any
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from agent_essay.state import EssayState
from agent_essay.config import get_llm, get_search_tool
from pydantic import BaseModel, ValidationError
# from langgraph.checkpoint.sqlite import SqliteSaver
#
#
# memory = SqliteSaver.from_conn_string(":memory:")
memory = None
PLAN_PROMPT = """you are an expert writer tasked with writing high level outline of a essay.\
write such an outline for the user provided topic .\
Give an outline of the essay along with any relevant notes or instruction for the section """

WRITER_PROMPT = """ you are an essay assistant tasked with writing excellent 5-paragraph essay.\
write the best essay possible  for user request and initial outline.\
if the user provided critique, response with a revised version of your previous attempts.\
utilize all information below as needed:
--------------------------
{content}
"""

REFLECTION_PROMPT = """ you are a teacher grading an essay submission:
generate critique and recommendations of  user's essay submission.
provide detailed recommendations including requests for depth, length, style and etc.   
"""

RESEARCH_PLAN_PROMPT = """ you are a senior researcher charged with providing information that can be used when writing the\
 following essay. Generate a list of search queries that will gathering relevant information about the essay.\
 Only generate 3 queries max.
 """

RESEARCH_CRITIQUE_PROMPT = """ you are a senior researcher charged with providing information that can be used \
when making any requested revisions (as outlined Below).
Generate a list of sear queries that will gather relevant information. Only 3 queries max.
"""


class Queries(BaseModel):
    queries: List[str]


LLM = get_llm()
SEARCH_TOOL = get_search_tool()


def search_result(state: EssayState, queries: list) -> list[str]:
    content_research: List[str] = list(state.get('research') or [])
    if not SEARCH_TOOL:
        return content_research
    for q in queries:
        response = SEARCH_TOOL.invoke({"query": q})

        if isinstance(response, dict):
            if 'results' in response:
                for doc in response["results"]:
                    if 'content' in doc:
                        content_research.append(doc["content"])  # <-- use append here
        elif isinstance(response, list):
            for item in response:
                if isinstance(item, dict) and "results" in item:
                    for r in item["results"]:
                        if "content" in r:
                            content_research.append(r["content"])
    return content_research


def _call_llm(*messages: SystemMessage | HumanMessage) -> str:
    response = LLM.invoke(list(messages))
    return response.content if isinstance(response.content, str) else str(response.content)


def plan_node(state: EssayState) -> EssayState:
    plan = _call_llm(SystemMessage(
        content=PLAN_PROMPT,
    ),
        HumanMessage(
            content=f"Topic:{state['topic']}\n"
                    f"Target word count:{state.get('word_target', 600)}"
        ))
    new_history = list(state.get('history', []))
    new_history.append(HumanMessage(content=f"plan for topic:{state['topic']}\n"))
    return {**state, "outline": plan, 'history': new_history}


def research_plan_node(state: EssayState) -> EssayState:
    topic = state['topic']
    raw_output = LLM.with_structured_output(Queries).invoke([SystemMessage(
        content=RESEARCH_PLAN_PROMPT,
    ),
        HumanMessage(
            content=topic
        )]
    )
    # try:
    #     data = json.loads(raw_output)
    #     query_list = Queries(**data).queries
    # except (json.JSONDecodeError, ValidationError):
    #     # fallback: attempt naive splitting
    #     query_list = [q.strip("-• ") for q in raw_output.split("\n") if q.strip()]
    content_research = search_result(state, raw_output.queries)
    new_state: EssayState = {**state, 'research': content_research}
    new_state.setdefault('history', []).append(HumanMessage(content=f"research for topic:{topic}"))
    return new_state


def draft_node(state: EssayState) -> EssayState:
    content = "\n\n".join(state['research'] or [])
    topic = state['topic']
    draft = _call_llm(SystemMessage(
        content=WRITER_PROMPT.format(content=content),
    ),
        HumanMessage(
            content=f"Topic:{topic}\n\n Here is my plan {state['outline']}",
        ))
    new_state: EssayState = {**state, "draft": draft, "revision_number": state.get("revision_number", 1) + 1}
    new_state.setdefault('history', []).append(HumanMessage(content=f"Draft for topic:{topic}"))
    return new_state


def reflection_node(state: EssayState) -> EssayState:
    reflect = _call_llm(SystemMessage(
        content=REFLECTION_PROMPT,
    ),
        HumanMessage(content=state['draft']))
    new_state: EssayState = {**state, "critique": reflect}
    new_state.setdefault("history", []).append(HumanMessage(content="Reflection complete"))
    return new_state


def research_critique_node(state: EssayState) -> EssayState:
    queries = LLM.with_structured_output(Queries).invoke([SystemMessage(
        content=RESEARCH_CRITIQUE_PROMPT,
    ),
        HumanMessage(content=state['critique']),
    ])
    content_critique_research = search_result(state, queries.queries)
    new_state: EssayState = {**state, "research": content_critique_research}
    new_state.setdefault('history', []).append(HumanMessage(content=f"Research again for topic:{state['topic']}"))
    return new_state


def should_continue(state):
    if state["revision_number"] > state["revision_max"]:
        return END
    return "reflect"


def build_workflow():
    builder = StateGraph(EssayState)
    builder.add_node("planner", plan_node)
    builder.add_node("research", research_plan_node)
    builder.add_node("draft", draft_node)
    builder.add_node("reflect", reflection_node)
    builder.add_node("research_critique", research_critique_node)
    builder.set_entry_point("planner")
    builder.add_edge("planner", "research")
    builder.add_edge("research", "draft")
    builder.add_conditional_edges(
        "draft",
        should_continue,
        {END: END, "reflect": "reflect"}
    )
    builder.add_edge("reflect", "research_critique")
    builder.add_edge("research_critique", "draft")
    if memory:
        return builder.compile(checkpointer=memory)

    return builder.compile(checkpointer=memory)


