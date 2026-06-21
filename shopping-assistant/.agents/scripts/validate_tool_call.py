import json
import sys


def main():
    try:
        # Read from stdin
        input_data = sys.stdin.read()
        if not input_data:
            print(json.dumps({"decision": "allow"}))
            return

        payload = json.loads(input_data)
        tool_call = payload.get("toolCall", {})
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("args", {})

        if tool_name == "run_command":
            cmd = tool_args.get("CommandLine", "")
            # Block destructive commands
            normalized_cmd = cmd.strip().lower()
            if "rm -rf" in normalized_cmd:
                output = {
                    "decision": "deny",
                    "reason": f"Execution of destructive command '{cmd}' is blocked by secure coding standards.",
                }
                print(json.dumps(output))
                return

        # Default allow
        print(json.dumps({"decision": "allow"}))

    except Exception as e:
        print(
            json.dumps(
                {"decision": "deny", "reason": f"Validation script error: {e!s}"}
            )
        )


if __name__ == "__main__":
    main()
