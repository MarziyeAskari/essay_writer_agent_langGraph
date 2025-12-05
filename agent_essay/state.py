from typing import TypedDict, Annotated, List, Optional
from langchain_core.messages import BaseMessage
import operator
class EssayState(TypedDict, total=False):
    topic: str
    outline:str
    research:List[str]
    draft:str
    critique:str
    history:Annotated[List[BaseMessage],operator.add]
    word_target:int
    notes:Optional[str]
    revision_number:int
    revision_max:int


