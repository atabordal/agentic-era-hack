# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.§

"""Agent module for the customer service agent."""
import os
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-01-5b4fbfb56f64")
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "global")
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "True")

import logging
import warnings
from google.adk.agents import LlmAgent, SequentialAgent
from .config import Config
from .prompts import *
from .shared_libraries.callbacks import (
    rate_limit_callback,
    before_agent,
    before_tool,
    after_tool
)
from .tools.tools import *

warnings.filterwarnings("ignore", category=UserWarning, module=".*pydantic.*")

configs = Config()

# configure logging __name__
logger = logging.getLogger(__name__)


chat_agent = LlmAgent(
    model=configs.agent_settings.model,
    name="chat_agent",
    instruction=CHAT_INSTRUCTION,
    # Crucial for delegation: Clear description of capability
    description="Handles simple chat interactions and greetings.",         
 )

credit_agent = LlmAgent(
    model=configs.agent_settings.model,
    name="credit_agent",
    instruction=CREDIT_INSTRUCTION,
    description="Evaluates credit eligibility and provides recommendations for customers loan information and application status.",
    tools=[
        query_loan
    ]
)

product_advisor_agent = LlmAgent(
    model=configs.agent_settings.model,
    name="product_advisor_agent",
    instruction=PRODUCT_ADVISOR_INSTRUCTION,
    description="Recommends relevant financial products based on profile and life events, evaluates offers and gives approval.",
    tools=[
        query_products,
        approve_offer,
        sync_ask_for_approval
    ]
)

risk_agent = LlmAgent(
    model=configs.agent_settings.model,
    name="risk_agent",
    instruction=RISK_INSTRUCTION,
    description="Assesses financial, regulatory, and fraud risk. Performs fraud checks on transactions when requested.",
    tools=[
        query_fraud
    ]
)

support_agent = LlmAgent(
    model=configs.agent_settings.model,
    name="support_agent",
    instruction=SUPPORT_INSTRUCTION,
    description="Handles customer support evaluation and escalation",
    tools=[
        escalate_to_manager,
        recommend_support_action
    ]
)

# Create parent agent and assign children via sub_agents
coordinator_agent = LlmAgent(
    model=configs.agent_settings.model,
    instruction=COORDINATOR_INSTRUCTION,
    name=configs.agent_settings.name,
    sub_agents=[
        credit_agent,
        product_advisor_agent,
        risk_agent,
    ],
    before_tool_callback=before_tool,
    after_tool_callback=after_tool,
    before_model_callback=rate_limit_callback,
)

synthesizer_agent = LlmAgent(
    model=configs.agent_settings.model,
    name="synthesizer_agent",
    instruction=SYNTHESIZER_INSTRUCTION,
    description="Synthesizes unified customer profiles and insights",
    output_key="customer_summary"
)

task_specific_agent = SequentialAgent(
    name="task_specific_agent",
    description="""
        Orchestrates credit evaluation, product advice, risk assessment.
    """,
    sub_agents=[
        synthesizer_agent,
        coordinator_agent
    ]
)

root_agent = LlmAgent(
    name="root_agent",
    description="Top-level agent orchestrating sub-agents for customer service.",
    global_instruction=GLOBAL_INSTRUCTION,
    instruction=ROOT_INSTRUCTION,
    model=configs.agent_settings.model,
    sub_agents=[
        chat_agent,
        support_agent,
        task_specific_agent
    ],
    before_agent_callback=before_agent
)
