
import asyncio
import unittest

from pydantic import ValidationError
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import StrOutputParser

from lesson17_lab import (
    PROMPT,
    CHAIN,
    STREAM,
    QUESTIONS,
    Answer,
    direct,
    structured,
    async_run,
    provider_message,
    provider_json,
    to_ai_message
)


class Lesson17Tests(unittest.TestCase):

    def test_roles(self):
        self.assertEqual(
            [m.type for m in PROMPT.invoke(
                {"question": QUESTIONS[0]}
            ).to_messages()],
            ["system", "human"]
        )

    def test_direct_equivalence(self):
        for q in QUESTIONS:
            self.assertEqual(
                CHAIN.invoke({"question": q}),
                direct(q)
            )

    def test_structure(self):
        self.assertEqual(
            structured(QUESTIONS[0]).sources,
            ["FALL-01"]
        )
        self.assertTrue(structured("날씨").abstained)

    def test_invalid(self):
        with self.assertRaises(ValidationError):
            Answer.model_validate({
                "answer": "8개",
                "abstained": "false"
            })

    def test_no_sources(self):
        with self.assertRaises(ValidationError):
            Answer(
                answer="8개",
                sources=[],
                abstained=False
            )

    def test_batch(self):
        self.assertEqual(
            CHAIN.batch([{"question": q} for q in QUESTIONS]),
            [direct(q) for q in QUESTIONS]
        )

    def test_async(self):
        self.assertEqual(
            asyncio.run(async_run()),
            [direct(q) for q in QUESTIONS]
        )

    def test_stream(self):
        parts = list(
            STREAM.stream({"question": QUESTIONS[0]})
        )
        self.assertGreater(len(parts), 1)
        self.assertEqual("".join(parts), "8개")

    # STEP 10: Adapter tests

    def test_adapter_same_contract(self):
        for question in QUESTIONS:
            data = {"question": question}
            value = PROMPT.invoke(data)

            raw_a = provider_message(value)
            raw_b = provider_json(value)

            self.assertIsInstance(raw_a, AIMessage)
            self.assertIsInstance(raw_b, dict)

            adapted_a = to_ai_message(raw_a)
            adapted_b = to_ai_message(raw_b)

            self.assertIsInstance(adapted_a, AIMessage)
            self.assertIsInstance(adapted_b, AIMessage)

            self.assertEqual(
                adapted_a.content,
                adapted_b.content
            )

            for provider in (provider_message, provider_json):
                model = RunnableLambda(
                    lambda v: to_ai_message(provider(v))
                )
                chain = PROMPT | model | StrOutputParser()

                self.assertEqual(
                    str(chain.invoke(data)),
                    direct(question)
                )

    def test_adapter_rejects_unsupported(self):
        invalid_outputs = [
            "unsupported",
            {"output": [{"type": "image"}]},
            {"output": []},
            {"output": [{"type": "text", "text": 123}]}
        ]

        for raw in invalid_outputs:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    to_ai_message(raw)


if __name__ == "__main__":
    unittest.main()
