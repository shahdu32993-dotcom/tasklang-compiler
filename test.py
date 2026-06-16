import sys
sys.stdout.reconfigure(encoding="utf-8")

from my_compiler import scan, Parser, print_tree, SemanticAnalyzer, CodeGenerator, run_pipeline


def divider(title):
    print("\n" + "=" * 55)
    print(f"  {title}")
    print("=" * 55)


# =========================================
# TEST 1 - Scanner only
# =========================================
divider("TEST 1 - SCANNER")

code1 = 'x = 5 ;\nshow_task("hello") ;'
tokens = scan(code1)
print(f"{'Value':<25} {'Category'}")
print("-" * 45)
for t in tokens:
    print(f"{t.lexeme:<25} {t.category}")


# =========================================
# TEST 2 - Full pipeline (happy path)
# =========================================
divider("TEST 2 - FULL PIPELINE")

code2 = 'x = 0 ;\nfocus_session (x < 3) {\n    show_task("Stay focused") ;\n    x = x + 1 ;\n}'

results = run_pipeline(code2)
print("--- Scanner ---")
print(results["scanner"])
print("--- Parser ---")
print(results["parser"])
print("--- Semantic ---")
print(results["semantic"])
print("--- Generated Python Code ---")
print(results["codegen"])
print("--- Execution Output ---")
print(results["execution"])


# =========================================
# TEST 3 - if / else
# =========================================
divider("TEST 3 - IF / ELSE")

code3 = 'x = 7 ;\nif_completed (x > 5) {\n    show_task("big") ;\n} take_break {\n    show_task("small") ;\n}'

results3 = run_pipeline(code3)
print("--- Generated Python Code ---")
print(results3["codegen"])
print("--- Execution Output ---")
print(results3["execution"])


# =========================================
# TEST 4 - Syntax Error
# =========================================
divider("TEST 4 - SYNTAX ERROR (missing ;)")

code4 = 'x = 5\nshow_task(x) ;'

results4 = run_pipeline(code4)
print("--- Parser ---")
print(results4["parser"])


# =========================================
# TEST 5 - Semantic Error
# =========================================
divider("TEST 5 - SEMANTIC ERROR (undeclared z)")

code5 = 'x = 5 ;\nshow_task(z) ;'

results5 = run_pipeline(code5)
print("--- Semantic ---")
print(results5["semantic"])