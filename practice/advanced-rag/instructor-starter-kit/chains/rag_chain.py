
"""Chapter 02 LCEL RAG chain."""

import json
import re

from pydantic import BaseModel, ConfigDict, model_validator

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnableLambda, RunnablePassthrough


class RagAnswer(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )

    answer: str
    sources: list[str]
    abstained: bool

    @model_validator(mode="after")
    def consistency(self):
        if not self.answer.strip():
            raise ValueError("empty answer")

        if self.abstained == bool(self.sources):
            raise ValueError(
                "sources required for answer, "
                "forbidden for abstention"
            )

        if len(self.sources) != len(set(self.sources)):
            raise ValueError("duplicate source ID")

        return self


def validate_sources(answer, evidence):
    candidate_ids = {
        item["id"]
        for item in evidence
    }

    returned_ids = set(answer.sources)

    if not returned_ids.issubset(candidate_ids):
        raise ValueError("unknown evidence ID")

    inline_ids = {
        value.strip()
        for value in re.findall(
            r"\[출처:\s*([^\]]+)\]",
            answer.answer
        )
    }

    if inline_ids != returned_ids:
        raise ValueError("invalid inline citation")

    return answer


def build_rag_chain(model):
    parser = PydanticOutputParser(
        pydantic_object=RagAnswer
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "{system}\n\n"
            "반드시 지정된 출력 형식을 사용한다.\n"
            "sources에는 실제 답변에 사용한 "
            "근거 ID 전체를 중복 없이 넣는다.\n"
            "본문의 출처는 [출처: id]로 표시한다.\n"
            "본문에 표시한 출처와 sources는 "
            "정확히 일치해야 한다.\n"
            "근거 부족으로 전체 답변을 보류할 경우 "
            "abstained는 true, sources는 빈 목록으로 "
            "반환하고 본문에 출처를 넣지 않는다.\n\n"
            "{format_instructions}"
        ),
        (
            "human",
            "{payload}"
        )
    ]).partial(
        format_instructions=parser.get_format_instructions()
    )

    def prepare(data):
        return {
            "system": data["system"],
            "payload": json.dumps(
                data["payload"],
                ensure_ascii=False
            )
        }

    chain = RunnableLambda(prepare) | prompt | model

    return (
        chain
        | {
            "raw": RunnablePassthrough(),
            "parsed": parser
        }
    )
