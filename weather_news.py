import asyncio
import os

from dotenv import load_dotenv
from ddgs import DDGS

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient

load_dotenv()


def search_weather_news(city: str) -> str:
    """
    Search for today's weather news and weather updates for a city.
    Use this tool whenever the user asks for current weather news,
    weather conditions, rain, storms, forecasts, or weather updates.
    """
    results = DDGS().news(
        query=f"{city} weather today",
        max_results=5
    )
    return str(results)


city = input("Which city? ")

model_client = AzureOpenAIChatCompletionClient(
    model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("OPENAI_API_VERSION"),
)

agent = AssistantAgent(
    name="weather_news",
    model_client=model_client,
    tools=[search_weather_news],
    system_message="""
You are a weather news assistant.
Use the search_weather_news tool whenever weather information is needed.
Reply in exactly 3 short lines.
""",
    reflect_on_tool_use=True,
)


async def main():
    await Console(
        agent.run_stream(
            task=f"""
Get today's weather news for {city}.
Reply in exactly 3 short lines.
"""
        )
    )

    await model_client.close()


asyncio.run(main())
