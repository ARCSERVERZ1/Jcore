# ==============================
# LOAD TOOLS FROM Actions.py
# ==============================
import inspect
import Actions

def load_tools():

    tools = []

    for name, func in inspect.getmembers(Actions, inspect.isfunction):

        signature = inspect.signature(func)

        args = []

        for param in signature.parameters.values():
            args.append(param.name)

        tools.append({
            "function": name,
            "description": inspect.getdoc(func) or "",
            "arguments": args
        })

    return tools

print(load_tools())