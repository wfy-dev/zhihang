"""Agents package for LangGraph/LangChain based workflows."""
import warnings

import langchain  # noqa: F401
import langchain_core  # noqa: F401
from langchain_core.load.load import Reviver
from langchain_core._api.deprecation import LangChainPendingDeprecationWarning

warnings.filterwarnings(
    "ignore",
    message="The default value of `allowed_objects` will change in a future version.*",
    category=LangChainPendingDeprecationWarning,
)
from langgraph.checkpoint.serde import jsonplus as _langgraph_jsonplus

_langgraph_jsonplus.LC_REVIVER = Reviver()

