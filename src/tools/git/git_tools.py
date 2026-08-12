from langchain.tools import tool


@tool
def git_tool_command_generation(user_query: str) -> str:
    """Generate a git command for the given query.

    Args:
        user_query: User query to generate git command for
    """
    # TODO: implement
    return ""
