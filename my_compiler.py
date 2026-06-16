import re
import subprocess
import sys
from dataclasses import dataclass, field
from typing import List


# =========================================
# TOKEN
# =========================================

class Token:
    def __init__(self, lexeme, category):
        self.lexeme = lexeme
        self.category = category

    def __str__(self):
        return f"Value: {self.lexeme}    Category: {self.category}"


# =========================================
# LANGUAGE DEFINITIONS
# =========================================

keywords = {
    "def": "DEF_KEYWORD",
    "start_day": "START_OF_PROGRAM",
    "show_task": "DISPLAY_OUTPUT",
    "enter_task": "GET_USER_INPUT",
    "if_completed": "IF_CONDITION",
    "take_break": "ELSE_CONDITION",
    "focus_session": "WHILE_LOOP",
    "for_day": "FOR_LOOP",
    "plan": "DEFINE_FUNCTION",
    "goal_done": "RETURN_VALUE",
    "in": "IN_KEYWORD",
    "range": "RANGE_FUNCTION"
}

operators = {
    "+": "ADDITION",
    "-": "SUBTRACTION",
    "*": "MULTIPLICATION",
    "/": "DIVISION",
    "=": "ASSIGN_VALUE",
    "==": "EQUALITY_CHECK",
    "!=": "NOT_EQUAL_CHECK",
    "<=": "LESS_EQUAL_CHECK",
    ">=": "GREATER_EQUAL_CHECK",
    "<": "LESS_THAN",
    ">": "GREATER_THAN"
}

symbols = {
    "(": "OPEN_PARENTHESIS",
    ")": "CLOSE_PARENTHESIS",
    "{": "OPEN_BRACE",
    "}": "CLOSE_BRACE",
    ";": "END_OF_STATEMENT"
}

patterns = {
    "NUMBER":     r'\d+(\.\d+)?',
    "STRING":     r'"[^"]*"',
    "IDENTIFIER": r'[A-Za-z_][A-Za-z0-9_]*',
    "OPERATOR":   r'==|!=|<=|>=|\+|\-|\*|\/|=|<|>',
    "SYMBOL":     r'\(|\)|\{|\}|;',
    "NEWLINE":    r'\n',
    "SKIP":       r'[ \t]+'
}

token_pattern = '|'.join(
    f'(?P<{name}>{pattern})'
    for name, pattern in patterns.items()
)


# =========================================
# SCANNER
# =========================================

def scan(code):
    tokens = []
    for match in re.finditer(token_pattern, code):
        category = match.lastgroup
        lexeme   = match.group()
        if category == "NEWLINE":
            tokens.append(Token("\\n", "NEWLINE"))
            continue
        if category == "SKIP":
            tokens.append(Token(lexeme, "WHITESPACE"))
            continue
        if category == "IDENTIFIER":
            category = keywords.get(lexeme, "IDENTIFIER")
        elif category == "OPERATOR":
            category = operators.get(lexeme, "OPERATOR")
        elif category == "SYMBOL":
            category = symbols.get(lexeme, "SYMBOL")
        tokens.append(Token(lexeme, category))
    return tokens


# =========================================
# PARSER TREE NODE
# =========================================

@dataclass
class STNode:
    type:     str
    value:    str            = ""
    children: List['STNode'] = field(default_factory=list)


# =========================================
# PARSER
# =========================================

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0
        if not self.tokens or self.tokens[-1].category != "EOF":
            self.tokens.append(Token("EOF", "EOF"))

    def skip_ignored(self):
        while (self.pos < len(self.tokens) and
               self.tokens[self.pos].category in ["WHITESPACE", "NEWLINE"]):
            self.pos += 1

    def current_token(self):
        self.skip_ignored()
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token("EOF", "EOF")

    def match(self, expected_type):
        self.skip_ignored()
        token = self.current_token()
        if token.category == expected_type:
            self.pos += 1
            return token
        raise SyntaxError(
            f"Unexpected token: '{token.lexeme}' "
            f"(expected {expected_type}, got {token.category})"
        )

    def parse(self):
        self.st_root = STNode(type="Program")
        stmt_list    = self.StatementList()
        self.match("EOF")
        self.st_root.children.append(stmt_list)
        return self.st_root

    def StatementList(self):
        node = STNode(type="StatementList")
        while self.current_token().category not in ["EOF", "CLOSE_BRACE"]:
            node.children.append(self.Statement())
        return node

    def Statement(self):
        cat = self.current_token().category
        if cat == "IDENTIFIER":
            return self.Assignment()
        elif cat == "IF_CONDITION":
            return self.IfStatement()
        elif cat == "WHILE_LOOP":
            return self.WhileStatement()
        elif cat == "DISPLAY_OUTPUT":
            return self.PrintStatement()
        else:
            raise SyntaxError(
                f"Unexpected token in Statement: '{self.current_token().lexeme}'"
            )

    def Assignment(self):
        node = STNode(type="Assignment")
        id_t = self.match("IDENTIFIER")
        node.children.append(STNode(type="ID", value=id_t.lexeme))
        self.match("ASSIGN_VALUE")
        node.children.append(self.Expression())
        self.match("END_OF_STATEMENT")
        return node

    def IfStatement(self):
        node = STNode(type="If_Statement")
        self.match("IF_CONDITION")
        self.match("OPEN_PARENTHESIS")
        node.children.append(self.Condition())
        self.match("CLOSE_PARENTHESIS")
        self.match("OPEN_BRACE")
        node.children.append(self.StatementList())
        self.match("CLOSE_BRACE")
        if self.current_token().category == "ELSE_CONDITION":
            self.match("ELSE_CONDITION")
            self.match("OPEN_BRACE")
            node.children.append(self.StatementList())
            self.match("CLOSE_BRACE")
        return node

    def WhileStatement(self):
        node = STNode(type="While_Loop")
        self.match("WHILE_LOOP")
        self.match("OPEN_PARENTHESIS")
        node.children.append(self.Condition())
        self.match("CLOSE_PARENTHESIS")
        self.match("OPEN_BRACE")
        node.children.append(self.StatementList())
        self.match("CLOSE_BRACE")
        return node

    def PrintStatement(self):
        node = STNode(type="Print")
        self.match("DISPLAY_OUTPUT")
        self.match("OPEN_PARENTHESIS")
        node.children.append(self.Expression())
        self.match("CLOSE_PARENTHESIS")
        self.match("END_OF_STATEMENT")
        return node

    def Expression(self):
        node = self.Term()
        while self.current_token().category in ["ADDITION", "SUBTRACTION"]:
            op = self.match(self.current_token().category)
            new_node = STNode(type="BinaryOp", value=op.lexeme)
            new_node.children.append(node)
            new_node.children.append(self.Term())
            node = new_node
        return node

    def Term(self):
        node = self.Factor()
        while self.current_token().category in ["MULTIPLICATION", "DIVISION"]:
            op = self.match(self.current_token().category)
            new_node = STNode(type="BinaryOp", value=op.lexeme)
            new_node.children.append(node)
            new_node.children.append(self.Factor())
            node = new_node
        return node

    def Factor(self):
        t = self.current_token()
        if t.category in ["NUMBER", "IDENTIFIER", "STRING"]:
            self.match(t.category)
            return STNode(type=t.category, value=t.lexeme)
        elif t.category == "OPEN_PARENTHESIS":
            self.match("OPEN_PARENTHESIS")
            node = self.Expression()
            self.match("CLOSE_PARENTHESIS")
            return node
        raise SyntaxError(f"Invalid expression near: '{t.lexeme}'")

    def Condition(self):
        node = STNode(type="Condition")
        node.children.append(self.Expression())
        rel_ops = [
            "EQUALITY_CHECK", "NOT_EQUAL_CHECK",
            "LESS_THAN",      "GREATER_THAN",
            "LESS_EQUAL_CHECK","GREATER_EQUAL_CHECK"
        ]
        if self.current_token().category in rel_ops:
            op  = self.match(self.current_token().category)
            node.value = op.lexeme
            node.children.append(self.Expression())
        return node


# =========================================
# PRINT TREE
# =========================================

def print_tree(node, level=0):
    indent = "  " * level
    val    = f" ({node.value})" if node.value else ""
    result = f"{indent}|-- {node.type}{val}\n"
    for child in node.children:
        result += print_tree(child, level + 1)
    return result


# =========================================
# SEMANTIC ANALYZER
# =========================================

class IdentifierInfo:
    def __init__(self, name, dtype):
        self.name  = name
        self.dtype = dtype


class SymbolTable:
    def __init__(self):
        self.scopes = [{}]

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        if len(self.scopes) > 1:
            self.scopes.pop()

    def declare(self, name, dtype):
        current_scope = self.scopes[-1]
        if name in current_scope:
            raise Exception(f"Redeclaration of '{name}'")
        current_scope[name] = IdentifierInfo(name, dtype)

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise Exception(f"Undeclared identifier '{name}'")


def check_type(type1, type2, operator):
    if operator == "+":
        if type1 == type2:
            return type1
        raise Exception(
            f"Type Mismatch: Cannot apply '+' on {type1} and {type2}"
        )
    if operator in ["-", "*", "/"]:
        if type1 == "int" and type2 == "int":
            return "int"
        raise Exception(f"Type Mismatch: '{operator}' requires integers")
    return "int"


class SemanticAnalyzer:
    def __init__(self, ast):
        self.ast = ast
        self.symbol_table = SymbolTable()

    def analyze(self):
        self.visit(self.ast)

    def visit(self, node):
        method = getattr(self, f"visit_{node.type}", self.generic)
        return method(node)

    def generic(self, node):
        for c in node.children:
            self.visit(c)

    def visit_Program(self, node):  self.generic(node)
    def visit_StatementList(self, node): self.generic(node)
    def visit_NUMBER(self, node):        return "int"
    def visit_STRING(self, node):        return "string"

    def visit_IDENTIFIER(self, node):
        return self.symbol_table.lookup(node.value).dtype

    def visit_Assignment(self, node):
        name= node.children[0].value
        expr_type = self.visit(node.children[1])
        self.symbol_table.declare(name, expr_type)

    def visit_BinaryOp(self, node):
        l = self.visit(node.children[0])
        r = self.visit(node.children[1])
        return check_type(l, r, node.value)

    def visit_Print(self, node):
        self.visit(node.children[0])

    def visit_Condition(self, node):
        self.generic(node)

    def visit_If_Statement(self, node):
        self.visit(node.children[0])
        self.symbol_table.push_scope()
        self.visit(node.children[1])
        self.symbol_table.pop_scope()
        if len(node.children) == 3:
            self.symbol_table.push_scope()
            self.visit(node.children[2])
            self.symbol_table.pop_scope()

    def visit_While_Loop(self, node):
        self.visit(node.children[0])
        self.symbol_table.push_scope()
        self.visit(node.children[1])
        self.symbol_table.pop_scope()


# =========================================
# CODE GENERATOR -> Python
# =========================================

class CodeGenerator:
    def __init__(self, ast):
        self.ast    = ast
        self.output = ""
        self.indent = 0

    def generate(self):
        self.visit(self.ast)
        return self.output

    def write(self, text):
        self.output += "    " * self.indent + text + "\n"

    def visit(self, node):
        method = getattr(self, f"visit_{node.type}", self.generic)
        return method(node)

    def generic(self, node):
        for child in node.children:
            self.visit(child)

    def visit_Program(self, node):
        self.visit(node.children[0])

    def visit_StatementList(self, node):
        for stmt in node.children:
            self.visit(stmt)

    def visit_Assignment(self, node):
        name = node.children[0].value
        expr = self.expr(node.children[1])
        self.write(f"{name} = {expr}")

    def visit_Print(self, node):
        expr = self.expr(node.children[0])
        self.write(f"print({expr})")

    def visit_If_Statement(self, node):
        cond = self.condition(node.children[0])
        self.write(f"if {cond}:")
        self.indent += 1
        self.visit(node.children[1])
        self.indent -= 1
        if len(node.children) > 2:
            self.write("else:")
            self.indent += 1
            self.visit(node.children[2])
            self.indent -= 1

    def visit_While_Loop(self, node):
        cond = self.condition(node.children[0])
        self.write(f"while {cond}:")
        self.indent += 1
        self.visit(node.children[1])
        self.indent -= 1

    def expr(self, node):
        if node.type in ["NUMBER", "STRING", "IDENTIFIER"]:
            return node.value
        elif node.type == "BinaryOp":
            left  = self.expr(node.children[0])
            right = self.expr(node.children[1])
            return f"({left} {node.value} {right})"
        return ""

    def condition(self, node):
        left = self.expr(node.children[0])
        if len(node.children) > 1:
            right = self.expr(node.children[1])
            return f"{left} {node.value} {right}"
        return left


# =========================================
# PIPELINE - runs all phases
# =========================================

def run_pipeline(code):
    result = {
        "scanner":   "",
        "parser":    "",
        "semantic":  "",
        "codegen":   "",
        "execution": ""
    }

    # Phase 1: Scanner
    try:
        tokens = scan(code)
        text   = f"{'Value':<25} {'Category'}\n" + "-" * 45 + "\n"
        for t in tokens:
            text += f"{t.lexeme:<25} {t.category}\n"
        result["scanner"] = text
    except Exception as e:
        result["scanner"] = f"[SCANNER ERROR]\n{e}"
        return result

    # Phase 2: Parser
    try:
        parser = Parser(tokens)
        ast    = parser.parse()
        result["parser"] = "[OK] Syntax is correct!\n\n" + print_tree(ast)
    except SyntaxError as e:
        result["parser"]    = f"[SYNTAX ERROR]\n{e}"
        result["semantic"]  = "Skipped - fix Syntax Error first"
        result["codegen"]   = "Skipped - fix Syntax Error first"
        result["execution"] = "Skipped - fix Syntax Error first"
        return result

    # Phase 3: Semantic
    try:
        SemanticAnalyzer(ast).analyze()
        result["semantic"] = "[OK] Semantic Check Passed"
    except Exception as e:
        result["semantic"]  = f"[SEMANTIC ERROR]\n{e}"
        result["codegen"]   = "Skipped - fix Semantic Error first"
        result["execution"] = "Skipped - fix Semantic Error first"
        return result

    # Phase 4: Code Generation
    try:
        generated_code    = CodeGenerator(ast).generate()
        result["codegen"] = generated_code
        with open("output.py", "w", encoding="utf-8") as f:
            f.write(generated_code)
    except Exception as e:
        result["codegen"]   = f"[CODE GEN ERROR]\n{e}"
        result["execution"] = "Skipped - fix Code Gen Error first"
        return result

    # Phase 5: Execution
    try:
        proc = subprocess.run(
            [sys.executable, "output.py"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if proc.stdout:
            result["execution"] = proc.stdout
        if proc.stderr:
            result["execution"] += f"\n[RUNTIME ERROR]\n{proc.stderr}"
        if not proc.stdout and not proc.stderr:
            result["execution"] = "(no output)"
    except subprocess.TimeoutExpired:
        result["execution"] = "[ERROR] Infinite loop detected - execution stopped"
    except Exception as e:
        result["execution"] = f"[EXECUTION ERROR]\n{e}"

    return result