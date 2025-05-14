import os

from openai import OpenAI


def generate_ai_response(instructions:str, _input:str, model:str = "gpt-4o") -> str:
    client = OpenAI(
        # This is the default and can be omitted
        api_key=os.environ.get("OPENAI_API_KEY"),
    )

    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=_input,
    )

    return response.output_text