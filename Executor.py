import importlib
from concurrent.futures import ThreadPoolExecutor, as_completed


def execute_single_intent(actions_module, intent):

    func_name = intent.get("function")
    args = intent.get("arguments", {})

    if not hasattr(actions_module, func_name):
        return {
            "Res": False,
            "message": f"Function {func_name} not found"
        }

    try:
        action_function = getattr(actions_module, func_name)

        print(f"Executing: {func_name} | Args: {args}")

        result = action_function(**args)

        # ensure proper format
        if isinstance(result, dict):
            return result

        return {
            "Res": False,
            "message": f"{func_name} returned invalid response"
        }

    except Exception as e:
        return {
            "Res": False,
            "message": f"{func_name} failed: {str(e)}"
        }


def execute_intents(llm_output):

    intents = llm_output.get("intent", [])

    actions_module = importlib.import_module("Actions")

    results = []

    with ThreadPoolExecutor(max_workers=10) as executor:

        futures = [
            executor.submit(execute_single_intent, actions_module, intent)
            for intent in intents
        ]

        for future in as_completed(futures):
            results.append(future.result())

    # Combine messages
    print(results)
    messages = [r["message"] for r in results if r.get("message")]

    final_message = ". ".join(messages)

    print("\nCombined Jarvis Message:")
    print(final_message)

    return {
        "Res": True,
        "message": final_message,
        "details": results
    }