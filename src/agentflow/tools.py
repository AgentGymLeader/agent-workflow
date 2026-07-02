"""Pure-function tools and a small registry."""

from __future__ import annotations

import ast
import operator
import re
from collections.abc import Callable
from typing import Any

Tool = Callable[[str], dict[str, Any]]


class ToolError(ValueError):
    """Raised when a tool cannot process its input."""


class ToolRegistry:
    """Maps tool names to deterministic pure functions."""

    def __init__(self, tools: dict[str, Tool] | None = None) -> None:
        self._tools = dict(tools or {})

    def register(self, name: str, tool: Tool) -> None:
        self._tools[name] = tool

    def invoke(self, name: str, tool_input: str) -> dict[str, Any]:
        try:
            tool = self._tools[name]
        except KeyError as exc:
            raise ToolError(f"Unknown tool: {name}") from exc
        return tool(tool_input)

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._tools))


def default_tool_registry() -> ToolRegistry:
    return ToolRegistry(
        {
            "calculator": calculator,
            "text_stats": text_stats,
        }
    )


def calculator(expression: str) -> dict[str, Any]:
    """Evaluate simple arithmetic through a restricted AST."""

    try:
        parsed = ast.parse(expression, mode="eval")
        result = _eval_node(parsed.body)
    except (SyntaxError, TypeError) as exc:
        raise ToolError("Calculator input must be simple arithmetic.") from exc

    return {"result": _normalize_number(result)}


def text_stats(text: str) -> dict[str, Any]:
    words = re.findall(r"\b[\w']+\b", text)
    return {
        "words": len(words),
        "characters": len(text),
        "lines": 0 if text == "" else text.count("\n") + 1,
    }


_BINARY_OPERATORS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_UNARY_OPERATORS: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ToolError("Calculator supports only numeric constants.")
        return float(node.value)

    if isinstance(node, ast.BinOp):
        operator_type = type(node.op)
        if operator_type not in _BINARY_OPERATORS:
            raise ToolError("Calculator supports +, -, *, and / only.")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if operator_type is ast.Div and right == 0:
            raise ToolError("Division by zero is not allowed.")
        return _BINARY_OPERATORS[operator_type](left, right)

    if isinstance(node, ast.UnaryOp):
        operator_type = type(node.op)
        if operator_type not in _UNARY_OPERATORS:
            raise ToolError("Calculator supports unary + and - only.")
        return _UNARY_OPERATORS[operator_type](_eval_node(node.operand))

    raise ToolError("Calculator input contains an unsupported expression.")


def _normalize_number(value: float) -> int | float:
    if value.is_integer():
        return int(value)
    return value
