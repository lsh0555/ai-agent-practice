
import contextlib
import io
import os
import tempfile
import unittest

from unittest import mock
from lesson17_lab import Answer
from lesson17_extension import (
    EVIDENCE,
    main,
    measure,
    offline,
    validate_sources
)

SECRET = "sk-test-DO-NOT-PRINT-0123456789"

LIVE_VARS = (
    "OPENAI_API_KEY",
    "CHAT_MODEL",
    "LANGSMITH_API_KEY",
    "LANGSMITH_PROJECT",
    "LANGSMITH_TRACING",
    "LANGCHAIN_TRACING_V2",
    "LANGSMITH_AGENT_ID",
    "LANGSMITH_AGENT_ENVIRONMENT",
    "OPENAI_BASE_URL"
)


def run_cli(*argv):
    out = io.StringIO()

    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = main(list(argv))
        except SystemExit as e:
            code = e.code

    return code, out.getvalue()


class ExtensionTests(unittest.TestCase):

    def test_fixture_answer(self):
        result = offline()

        self.assertEqual(
            (result.answer, result.sources, result.abstained),
            ("8개", ["FALL-01"], False)
        )

    def test_unknown_source(self):
        with self.assertRaises(ValueError):
            validate_sources(
                Answer(
                    answer="8개",
                    sources=["UNKNOWN"],
                    abstained=False
                ),
                EVIDENCE
            )

    def test_empty_evidence(self):
        self.assertTrue(offline(evidence={}).abstained)

    def test_schema_not_truth(self):
        result = validate_sources(
            Answer(
                answer="99개",
                sources=["FALL-01"],
                abstained=False
            ),
            EVIDENCE
        )

        self.assertNotEqual(result.answer, "8개")


class PreflightAndLiveGateTests(unittest.TestCase):

    def setUp(self):
        patcher = mock.patch.dict(os.environ, {}, clear=False)
        patcher.start()
        self.addCleanup(patcher.stop)

        for name in LIVE_VARS:
            os.environ.pop(name, None)

    def test_preflight_missing_is_hold_without_network(self):
        with mock.patch(
            "socket.socket",
            side_effect=AssertionError("network used")
        ):
            code, out = run_cli("preflight")

        self.assertEqual(code, 2)
        self.assertIn("PREFLIGHT HOLD", out)

    def test_preflight_never_prints_secret_values(self):
        os.environ.update({
            "OPENAI_API_KEY": SECRET,
            "CHAT_MODEL": "approved-model"
        })

        code, out = run_cli("preflight")

        self.assertEqual(code, 0)
        self.assertNotIn(SECRET, out)
        self.assertIn("set (value hidden)", out)

    def test_env_file_is_loaded_and_process_value_wins(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, ".env")

            with open(path, "w", encoding="utf-8") as f:
                f.write(
                    f"OPENAI_API_KEY={SECRET}\n"
                    "CHAT_MODEL=from-file\n"
                    "LANGSMITH_TRACING=true\n"
                )

            os.environ["CHAT_MODEL"] = "from-process"

            code, out = run_cli(
                "preflight",
                "--env-file",
                path
            )

        self.assertEqual(code, 0)
        self.assertIn("from-process", out)
        self.assertNotIn(SECRET, out)
        self.assertEqual(
            os.environ["LANGSMITH_TRACING"],
            "false"
        )

    def test_live_requires_approval(self):
        code, _ = run_cli("live")
        self.assertEqual(code, 2)

    def test_live_with_failed_preflight_makes_no_call(self):
        with mock.patch(
            "lesson17_extension.live",
            side_effect=AssertionError("live called")
        ):
            code, out = run_cli("live", "--approved")

        self.assertEqual(code, 2)
        self.assertIn("LIVE: HOLD", out)

    def test_trace_with_failed_preflight_makes_no_call(self):
        os.environ["LANGSMITH_TRACING"] = "true"

        with mock.patch(
            "lesson17_extension.trace",
            side_effect=AssertionError("trace called")
        ):
            code, out = run_cli("trace", "--approved")

        self.assertEqual(code, 2)
        self.assertIn("TRACE: HOLD", out)

    def test_live_factual_check_failure_exits_nonzero(self):
        from langchain_core.runnables import RunnableLambda

        os.environ.update({
            "OPENAI_API_KEY": SECRET,
            "CHAT_MODEL": "approved-model"
        })

        cases = {
            "pass": (
                Answer(
                    answer="8개",
                    sources=["FALL-01"],
                    abstained=False
                ),
                0,
                "LIVE: PASS"
            ),
            "wrong": (
                Answer(
                    answer="7개",
                    sources=["FALL-01"],
                    abstained=False
                ),
                1,
                "LIVE: FAIL"
            ),
            "unknown_source": (
                Answer(
                    answer="8개",
                    sources=["UNKNOWN"],
                    abstained=False
                ),
                1,
                "LIVE: FAIL"
            )
        }

        for name, (answer, expected_code, marker) in cases.items():
            with self.subTest(name):
                fake = mock.MagicMock()

                fake.return_value.with_structured_output.return_value = (
                    RunnableLambda(lambda _, a=answer: a)
                )

                with mock.patch(
                    "langchain_openai.ChatOpenAI",
                    fake
                ), mock.patch(
                    "socket.socket",
                    side_effect=AssertionError("network used")
                ):
                    code, out = run_cli("live", "--approved")

                self.assertEqual(code, expected_code)
                self.assertIn(marker, out)
                self.assertNotIn(SECRET, out)
                self.assertEqual(
                    fake.call_args.kwargs["max_retries"],
                    0
                )


class MeasureTests(unittest.TestCase):

    def test_measure_structure_and_match(self):
        r = measure(delay_ms=0, repeat=2, warmup=1)

        self.assertEqual(
            set(r["modes"]),
            {"invoke x3", "batch(c=2)", "async x3"}
        )

        self.assertTrue(
            all(m["match"] for m in r["modes"].values())
        )

        self.assertTrue(r["stream"]["match"])

        self.assertLessEqual(
            r["stream"]["first_chunk_median_ms"],
            r["stream"]["total_median_ms"]
        )

    def test_delay_makes_concurrency_visible(self):
        r = measure(delay_ms=40, repeat=2, warmup=1)

        self.assertGreater(
            r["modes"]["invoke x3"]["median_ms"],
            r["modes"]["async x3"]["median_ms"]
        )


if __name__ == "__main__":
    unittest.main()
