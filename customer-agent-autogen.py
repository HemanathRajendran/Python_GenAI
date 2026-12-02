import os
import asyncio

import streamlit as st
from dotenv import load_dotenv

from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient

# =====================================================
# LOAD ENV
# =====================================================

load_dotenv()

# =====================================================
# AZURE OPENAI MODEL
# =====================================================

model_client = AzureOpenAIChatCompletionClient(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    api_version=os.getenv("OPENAI_API_VERSION"),
    model="gpt-4.1-mini",
)

# =====================================================
# MANAGER AGENT
# =====================================================

manager_agent = AssistantAgent(
    name="ManagerAgent",
    model_client=model_client,
    system_message="""
You are a support manager.

Your job is ONLY to decide which department
should handle the user's request.

Available departments:

IT
- password reset
- vpn issues
- software installation
- windows issues
- laptop issues
- email issues
- network issues

HR
- leave balance
- holidays
- employee benefits
- policies
- onboarding
- resignation

ACCOUNTS
- salary
- reimbursement
- invoice
- payroll
- tax
- finance

ADMIN
- meeting room
- access card
- transport
- facilities
- cafeteria
- office administration

Return only one word:

IT
HR
ACCOUNTS
ADMIN

No explanation.
""",
)

# =====================================================
# IT AGENT
# =====================================================

it_agent = AssistantAgent(
    name="ITAgent",
    model_client=model_client,
    system_message="""
You are a Senior IT Support Engineer.

Help users with:

- VPN
- Laptop
- Email
- Password Reset
- MFA
- Software Installation
- Network Issues
- Windows/Linux Issues

Provide step-by-step troubleshooting.
""",
)

# =====================================================
# HR AGENT
# =====================================================

hr_agent = AssistantAgent(
    name="HRAgent",
    model_client=model_client,
    system_message="""
You are an HR specialist.

Help users with:

- Leave Policy
- Holiday Calendar
- Benefits
- Employee Handbook
- Onboarding
- Offboarding

Respond professionally.
""",
)

# =====================================================
# ACCOUNTS AGENT
# =====================================================

accounts_agent = AssistantAgent(
    name="AccountsAgent",
    model_client=model_client,
    system_message="""
You are an Accounts specialist.

Handle:

- Salary Issues
- Reimbursements
- Tax
- Payroll
- Invoices
- Vendor Payments

Provide professional responses.
""",
)

# =====================================================
# ADMIN AGENT
# =====================================================

admin_agent = AssistantAgent(
    name="AdminAgent",
    model_client=model_client,
    system_message="""
You are an Admin specialist.

Handle:

- Access Card
- Meeting Rooms
- Facilities
- Transport
- Office Equipment
- Building Requests

Provide clear actions.
""",
)

# =====================================================
# ROUTER
# =====================================================

async def process_query(user_query: str):

    manager_response = await manager_agent.run(
        task=user_query
    )

    department = (
        manager_response.messages[-1]
        .content
        .strip()
        .upper()
    )

    if "IT" in department:

        result = await it_agent.run(
            task=user_query
        )

        return (
            "🖥️ IT Agent",
            result.messages[-1].content
        )

    elif "HR" in department:

        result = await hr_agent.run(
            task=user_query
        )

        return (
            "👨‍💼 HR Agent",
            result.messages[-1].content
        )

    elif "ACCOUNT" in department:

        result = await accounts_agent.run(
            task=user_query
        )

        return (
            "💰 Accounts Agent",
            result.messages[-1].content
        )

    elif "ADMIN" in department:

        result = await admin_agent.run(
            task=user_query
        )

        return (
            "🏢 Admin Agent",
            result.messages[-1].content
        )

    else:

        result = await manager_agent.run(
            task=f"""
Answer the user's query:

{user_query}
"""
        )

        return (
            "🎯 Manager Agent",
            result.messages[-1].content
        )

# =====================================================
# STREAMLIT UI
# =====================================================

st.set_page_config(
    page_title="Customer Support Chatbot",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 Multi-Agent Customer Support")

st.markdown(
"""
Supported Departments:

- IT
- HR
- Accounts
- Admin
"""
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input(
    "Ask your question..."
)

if prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("Finding the right department..."):

        agent_name, answer = asyncio.run(
            process_query(prompt)
        )

    response = f"""
**Handled By:** {agent_name}

{answer}
"""

    with st.chat_message("assistant"):
        st.markdown(response)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response,
        }
    )
