"""ReAct Loop — shared Reason-Act-Observe engine for tool-calling agents.

Flow per iteration:
1.  Send (system_prompt + accumulated messages) to LLM with tool schemas.
2.  If the LLM returns ``tool_calls``  → execute each tool, append results.
3.  If the LLM returns plain text     → that is the final answer; stop.
4.  Repeat until ``max_steps`` is reached.

Production features:
-  Each tool call is individually logged with name + arguments.
-  Total token count is accumulated across all LLM calls.
-  The loop is model-agnostic; any OpenAI-compatible endpoint works.
"""
from __future__ import annotations

import json
from typing import Any

from loguru import logger

from src.infrastructure.clients.llm_client import LLMClient
from src.agents.shared.base_tool import BaseTool


class ReActLoop:
    """Stateless execution engine — create a new instance per agent run."""

    def __init__(self, llm: LLMClient, max_steps: int = 5) -> None:
        self.llm = llm
        self.max_steps = max_steps
        self.tools: dict[str, BaseTool] = {}
        self.total_tokens: int = 0

    # ------------------------------------------------------------------
    # Tool registration
    # ------------------------------------------------------------------
    def register_tool(self, tool: BaseTool) -> None:
        self.tools[tool.name] = tool

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    async def run(
        self,
        task: str,
        system_prompt: str,
        context: dict[str, Any] | None = None,
    ) -> str:
        """Execute the ReAct loop and return the final textual answer."""

        # Build initial user message
        user_msg = f"Task: {task}"
        if context:
            user_msg += f"\nContext: {json.dumps(context, default=str)}"

        messages = user_msg
        tool_schemas = [t.to_openai_tool() for t in self.tools.values()] or None

        for step in range(1, self.max_steps + 1):
            logger.debug(f"ReAct step {step}/{self.max_steps}")

            result = await self.llm.generate(
                prompt=messages,
                system_prompt=system_prompt,
                tools=tool_schemas,
            )
            self.total_tokens += result["tokens_used"]

            tool_calls = result["tool_calls"]
            content = result["content"]

            # No tools invoked → final answer
            if not tool_calls:
                logger.info(f"ReAct finished at step {step} (total tokens: {self.total_tokens})")
                return content

            # Execute each tool ------------------------------------------------
            messages += f"\nAssistant: {content}" if content else ""
            for tc in tool_calls:
                fn = tc.function
                tool_name = fn.name
                try:
                    args = json.loads(fn.arguments)
                except json.JSONDecodeError:
                    args = {}

                logger.info(f"Tool call: {tool_name}({args})")

                if tool_name not in self.tools:
                    observation = f"Error: tool '{tool_name}' not registered."
                else:
                    try:
                        observation = await self.tools[tool_name].execute(**args)
                    except Exception as exc:
                        logger.error(f"Tool {tool_name} raised: {exc}")
                        observation = f"Error: {exc}"

                messages += f"\nObservation [{tool_name}]: {observation}"

        logger.warning("ReAct hit max_steps without final answer")
        return content or "I was unable to reach a conclusion within the allowed steps."
