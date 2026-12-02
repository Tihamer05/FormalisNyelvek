import pprint
import sys
from miniql import MiniQLError, check, execute, format_table, parse


def run_query(text, show_ast=False):
    try:
        queries = parse(text)
        for q in queries:
            if show_ast:
                print("--- AST ---")
                pprint.pprint(q)
            table = check(q)
            headers, rows = execute(q, table)
            print(format_table(headers, rows))
    except MiniQLError as e:
        print(f"ERROR -> {e}")


if __name__ == "__main__":
    show_ast = "--ast" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--ast"]

    if args:
        with open(args[0], encoding="utf-8") as f:
            run_query(f.read(), show_ast=show_ast)
    else:
        print("MiniQL REPL (exit)")
        while True:
            try:
                line = input("miniql> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not line or line.lower() == "exit":
                break
            run_query(line, show_ast=show_ast)