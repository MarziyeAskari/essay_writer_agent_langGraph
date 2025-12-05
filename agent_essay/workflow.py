from agent_essay.state import EssayState
from agent_essay.graph import build_workflow


def init_state(topic: str, word_target: int,revision_max:int, notes: str | None) -> EssayState:
    return {"topic": topic.strip(),
            "word_target": word_target,
            "revision_max": revision_max,
            "notes": notes,
            "draft": "",
            "critique": "",
            "history": [],
            "revision_number": 0,
            "outline": "",
            "research": [],
            }
def run_workflow(topic: str, word_target: int,revision_max:int,notes: str | None) -> EssayState:
    workflow = build_workflow()
    result=workflow.invoke(init_state(topic, word_target, revision_max, notes))
    return result