import os
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.core.credentials import AzureKeyCredential

# GitHub Models endpoint - works with the same azure-ai-inference SDK
ENDPOINT = "https://models.inference.ai.azure.com"


def get_client() -> ChatCompletionsClient:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN environment variable is not set")
    return ChatCompletionsClient(
        endpoint=ENDPOINT,
        credential=AzureKeyCredential(token),
    )


def chat_completion(messages: list[dict], model: str | None = None, temperature: float = 0.7) -> str:
    """Send messages (list of {"role": ..., "content": ...} dicts) and return the text response."""
    client = get_client()
    model_name = model or os.environ.get("MODEL_NAME", "gpt-4o-mini")

    sdk_messages = []
    for m in messages:
        if m["role"] == "system":
            sdk_messages.append(SystemMessage(content=m["content"]))
        else:
            sdk_messages.append(UserMessage(content=m["content"]))

    response = client.complete(
        messages=sdk_messages,
        model=model_name,
        temperature=temperature,
    )
    return response.choices[0].message.content
