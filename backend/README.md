# ADK Example Project

This project implements an AI-powered orchestration system, designed to unify fragmented customer data across banking systems and deliver proactive, personalized, and compliant customer service. The system leverages a central orchestrator agent in coordination with specialized sub-agents to synthesize data from core banking, CRM, digital channels, and risk systems into a single, actionable customer profile.

## Overview

This is a Customer 360 Orchestration System for Unified Banking. It acts as the central brain of a multi-agent system. It receives a customer ID or session context as input and coordinates with specialized domain agents—such as Credit, Risk, Product Advisor, and Support—to gather and interpret data in real time. Using business rules and regulatory logic (e.g., GDPR, PSD2, AML), it generates explainable, traceable insights to guide customer interactions.

The system is designed to empower relationship managers and digital assistants with smart recommendations, risk alerts, and personalized actions that enhance customer trust and satisfaction.

## Agent Details

The key features of the Customer Service Agent include:

| Feature            | Description                                                             |
| ------------------ | ----------------------------------------------------------------------- |
| _Interaction Type_ | Conversational, event- or session-triggered                             |
| _Complexity_       | Intermediate (multi-agent orchestration)                                |
| _Agent Type_       | Multi-agent orchestration (root, sequential, and parallel agents) |
| _Components_       | Secure Agent-to-Agent Communication, Data Fusion, Rule Engine, Audit Layer |
| _Vertical_         | Banking                                                                 |

### Agent Architecture

![Multi-Agent System Architecture](../docs/images/agent-architecture.png)

The Customer 360 Orchestrator Agent is designed as the central intelligence layer within a modular, multi-agent architecture. It serves as a unified interface to aggregate, analyze, and act on fragmented customer data across disparate banking systems in real time. Built using a service-oriented and event-driven architecture, the orchestrator seamlessly coordinates with specialized sub-agents responsible for credit evaluation, fraud analysis, product recommendations, support operations, and regulatory compliance.

The architecture is composed of the following key components:

- **Root Agent**: The top-level agent that orchestrates the entire workflow. It delegates tasks to the appropriate sub-agents based on the user's intent. It manages the `chat_agent`, `support_agent`, and the `task_specific_agent`.

- **Task-Specific Agent**: A sequential agent that orchestrates the core business logic. It first calls the `synthesizer_agent` to build a unified customer profile and then passes the context to the `coordinator_agent`.

- **Coordinator Agent**: An LLM agent that executes multiple tasks concurrently. It invokes the `credit_agent`, `product_advisor_agent`, and `risk_agent` to gather all necessary information for a comprehensive customer view.

- **Specialized Sub-Agents**: These include agents for credit (`credit_agent`), product recommendations (`product_advisor_agent`), risk assessment (`risk_agent`), customer support (`support_agent`), and simple chat (`chat_agent`). Each agent has a specific role and a set of tools to perform its tasks.

- **Compliance Agent**: A dedicated agent that ensures all actions and recommendations adhere to regulatory and business rules.

- **Synthesizer Agent**: This agent is responsible for creating a unified customer profile by gathering and merging data from various sources.

- **Compliance & Orchestration Tools**: These tools enforce business and regulatory rules (e.g., KYC, AML, GDPR, PSD2) and handle sensitive flows like escalation, discounts, and approval workflows in a traceable and auditable manner.

- **Secure Agent-to-Agent Communication**: The orchestrator securely exchanges context and intent with downstream agents through authenticated channels, preserving trust boundaries and data ownership.

- **Extensibility Framework**: The system is designed to support additional verticals and sub-agents with minimal changes, making it ideal for evolving customer needs and banking service offerings.

### System Agents in Detail

#### Coordinator Agent

**Description:** 
Acts as the system’s central brain. It orchestrates interactions between specialized agents, merges data from various sources, and produces a unified and explainable view of the customer.

**Logic:**
- Receives the `customer_id` or session context.
- Coordinates calls to Credit, Product, Risk, and Support agents.
- Merges all responses with business logic and compliance rules.
- Builds a 360° customer profile for automated or human decisions.

**Inputs:** 
- Customer ID 
- Session context 
- Customer consent flags 
- Input channel

**Output:** 
- Unified customer profile 
- Personalized recommendations 
- Actionable alerts or insights

#### Credit Agent

**Description:** 
Assesses the customer’s creditworthiness and recommends suitable financial products based on profile and life stage.

**Logic:**
- Classifies by age, income, and credit score.
- Applies eligibility rules.
- Suggests appropriate loan types and amounts.
- Provides justifications for recommendations.

**Example Rules:**
- Age 18–25 → Recommend microloans or student loans. 
- Age 26–45 → Recommend personal or mortgage loans. 
- Age 45+ → Recommend debt consolidation or investment loans.

**Inputs:** 
- Age 
- Income 
- Credit history 
- Employment status 
- Debt level

**Output:** 
- Credit product recommendation 
- Explanation of reasoning

#### Product Advisor Agent

**Description:** 
Recommends personalized financial products based on the customer’s profile and life events.

**Logic:**
- Analyzes current product holdings and recent life events.
- Applies segmentation logic based on profile.
- Recommends relevant, high-value products.

**Example Rules:**
- Has children → Recommend life insurance or education savings accounts. 
- Recently bought a house → Suggest home insurance or investment products.

**Inputs:** 
- Financial profile 
- Product history 
- Life events (e.g., marriage, children)

**Output:** 
- Product recommendations list 
- Justification per product

#### Risk Agent

**Description:** 
Assesses risks related to fraud, regulatory compliance, and financial anomalies.

**Logic:**
- Analyzes recent transactions and behavioral data.
- Detects anomalies or unusual geographic activity.
- Evaluates KYC/AML compliance.
- Triggers alerts if necessary.

**Example Rules:**
- Suspicious location usage → Potential fraud alert. 
- Multiple high-risk products → Recommend portfolio review.

**Inputs:** 
- Recent transactions 
- Location data 
- Behavioral anomalies

**Output:** 
- Risk level assessment 
- Triggered alerts and flags

#### Support Agent

**Description:** 
Manages customer support inquiries and improves the overall experience.

**Logic:**
- Retrieves and analyzes ticket history.
- Assesses prior satisfaction levels and SLA compliance.
- Suggests proactive support actions.
- Escalates automatically when thresholds are met.

**Example Rules:**
- Multiple unresolved tickets → Auto-escalation. 
- Prefers WhatsApp → Route to preferred channel.

**Inputs:** 
- Ticket history 
- Past satisfaction scores 
- Preferred communication channel

**Output:** 
- Recommended support action 
- Summary of customer support history

### Key Features

| Feature | Description |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Unified Customer Profile Synthesis** | Aggregates data from core banking systems, CRM, digital channels, loans, and fraud systems into a single, coherent profile in real time. |
| **Multi-Agent Orchestration** | Delegates specific tasks to expert sub-agents (Credit, Risk, Product Advisor, etc.), and integrates results into a cohesive response. |
| **Proactive and Personalized Engagements** | Delivers intelligent, context-aware recommendations such as tailored product offers, next-best actions, or risk alerts based on real-time events. |
| **Compliance-First Decisioning** | Validates every action against internal policies and external regulatory frameworks (e.g., AML, GDPR) before execution. |
| **Offers and Escalation Management** | Provides tiered approval mechanisms for personalized incentives, loyalty rewards, or support escalations. |
| **Real-Time Digital Activity Monitoring** | Uses customer interactions across web, app, and support channels to enrich the decision context dynamically. |
| **Extensible Tooling Interface** | Built with modular APIs and tool functions, allowing easy plug-in of new services, products, or workflows. |
| **Auditability & Transparency** | All actions and data accesses are logged and explainable, enabling audit trails and trust assurance. |

If this behavior is expected to be modified edit the get_customer(current_customer_id: str) in customer.py

#### Agent State - Default customer information

When initialized, the orchestrator agent loads a default state for each session that includes a foundational snapshot of the customer. This ensures that even in the absence of deep user input, the agent can deliver relevant and personalized interactions from the start.

The default state typically includes the following dimensions:

| Attribute | Description |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| **Customer ID** | Unique identifier used to fetch and correlate data across banking, CRM, and support systems. |
| **Core Banking Summary** | Account holdings, transaction volumes, savings behavior, and income flow patterns retrieved via `get_core_banking_data`. |
| **CRM Profile Data** | Demographics, preferences, historical interactions, and relationship status sourced through `get_crm_data`. |
| **Digital Interaction History** | Recent activities across digital channels (e.g., app usage, web sessions, support queries) obtained from `get_digital_channel_activity`. |
| **Loan and Credit Status** | Current loan obligations, application history, and credit exposure pulled using `query_loan`. |
| **Fraud and Risk Indicators** | Watchlist status, unusual transaction flags, and behavioral anomalies from `query_fraud`. |
| **Sentiment Snapshot** | Overall customer sentiment derived from previous support interactions via `evaluate_customer_sentiment`. |
| **Cart & Product Interests** | If applicable, the customer’s shopping cart data or preferred product categories captured using `access_cart_information`. |

The agent maintains this state throughout the session and continuously updates it as new information or interactions are received. This persistent state allows the orchestrator to deliver deeply personalized recommendations and perform efficient re-queries only when necessary, optimizing performance and privacy.

If this behavior is expected to be modified edit the [get_customer(current_customer_id: str) in customer.py](./customer_service/entities/customer.py)

#### Tools

Each agent can have access to a subset of the following tools:

- `query_loan(customer_id: str, loan_application_id: Optional[str] = None) -> dict`: Retrieves loan data for the customer, including active loans and balances.
- `query_fraud(customer_id: str, transaction_id: Optional[str] = None) -> dict`: Returns fraud-related risk indicators and watch flags for the customer.
- `query_product_advisor(customer_id: str, desired_product_category: Optional[str] = None) -> dict`: Provides product recommendations based on customer profile and category preference.
- `escalate_to_manager(customer_id: str, ticket_id: str, reason: str) -> dict`: Escalates a customer support issue to a human manager for further handling.
- `recommend_support_action(customer_id: str, support_history: dict) -> dict`: Suggests next-best actions such as feedback surveys based on customer support history.
- `evaluate_customer_sentiment(support_tickets: list) -> str`: Analyzes past support tickets to return an overall sentiment rating.
- `query_loan(customer_id: str) -> Optional[list[dict]]`: Queries the loan database for customer's loan details.
- `query_products(desired_product_category: Optional[str] = None) -> dict`: Queries the product database for available products.
- `approve_offer(offer_type: str, value: float, reason: str) -> str`: Approves a financial product offer for a customer.
- `sync_ask_for_approval(offer_type: str, value: float, reason: str) -> str`: Asks the manager for approval for an offer.
- `query_fraud(customer_id: str) -> dict`: Queries the fraud information for a customer.
- `escalate_to_manager(customer_id: str, ticket_id: str = "1dd", reason: str = "General Inquiry") -> dict`: Escalates a customer's case to a human manager.
- `recommend_support_action(customer_id: str, support_history: Optional[dict] = None) -> dict`: Determines next action based on support history and sentiment.
- `enforce_compliance_rules(customer_id: str, data_context: dict, action_type: str) -> dict`: Enforces compliance rules (GDPR, PSD2, AML) for a given action or data.
- `generate_unified_customer_profile(...) -> dict`: Synthesizes customer data into a unified customer profile.
- `send_call_companion_link(phone_number: str) -> str`: Sends a link to the user's phone number to start a video session.

## Setup and Installations

### Prerequisites

- Python 3.11+
- Poetry (for dependency management)
- Google ADK SDK (installed via Poetry)
- Google Cloud Project (for Vertex AI Gemini integration)

### Installation
1.  **Prerequisites:**

    For the Agent Engine deployment steps, you will need
    a Google Cloud Project. Once you have created your project,
    [install the Google Cloud SDK](https://cloud.google.com/sdk/docs/install).
    Then run the following command to authenticate with your project:
    ```bash
    gcloud auth login
    ```
    You also need to enable certain APIs. Run the following command to enable
    the required APIs:
    ```bash
    gcloud services enable aiplatform.googleapis.com
    ```

1.  Clone the repository:

    ```bash
    git clone https://github.com/atabordal/customer360.git
    cd customer-service
    ```

    For the rest of this tutorial **ensure you remain in the `agents/customer-service` directory**.

2.  Install dependencies using Poetry:

- if you have not installed poetry before then run `pip install poetry` first. then you can create your virtual environment and install all dependencies using:

  ```bash
  poetry install
  ```

  To activate the virtual environment run:

  ```bash
  poetry env activate
  ```

3.  Set up Google Cloud credentials:

    - Ensure you have a Google Cloud project.
    - Make sure you have the Vertex AI API enabled in your project.
    - Set the `GOOGLE_GENAI_USE_VERTEXAI`, `GOOGLE_CLOUD_PROJECT`, and `GOOGLE_CLOUD_LOCATION` environment variables. You can set them in your `.env` file (modify and rename .env_sample file to .env) or directly in your shell. Alternatively you can edit [customer_service/config.py](./customer_service/config.py)

    ```bash
    export GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_NAME_HERE
    export GOOGLE_GENAI_USE_VERTEXAI=1
    export GOOGLE_CLOUD_LOCATION=us-central1
    ```

## Running the Agent

You can run the agent using the `adk` command in your terminal. From the root project directory, run the following command to start the agent in a web UI:

```powershell
adk web
```

Then, select `capital_agent` from the dropdown menu.

Alternatively, you can run the agent directly from the command line:

```powershell
adk run capital_agent
```

### Example Interaction

Here's a quick example of how a user might interact with the agent:

**User:**:
Hi there!

**Agent**:
Hello! I'm your Customer 360 Orchestrator. How can I help you today?

**User**:
I'm looking for a loan to pay my son's college education

**Agent**:
Okay, I can help you with that. To assess your eligibility for a credit, I need some information. Please provide details about your age, income and employment status. This will allow me to evaluate your credit capacity and recommend a suitable credit option.

**User**:
I'm 34, my annual income is $52,000 and I'm employed full-time.

**Agent**:
Based on the information you've provided:

- Age: 34 years old
- Income: $52,000 annually
- Employment: Full-time

Your credit score is good, and your income seems reasonable. The debt level is also manageable. Based on this preliminary assessment, you likely qualify for a credit to pay for your son's college. I would recommend exploring options like a personal loan or a student loan, depending on the specific needs and terms. Would you like me to help you find suitable loan products or provide more information on these options?

**User**:
Yes, I want a credit card too.

**Agent**:
Given your good credit score and manageable debt, you would likely qualify for a credit card. Would you like me to transfer you to our product advisor agent to explore credit card options and to find one best suited to your needs?

**User**:
Yeah, for sure!

...

## Evaluating the Agent

Evaluation tests assess the overall performance and capabilities of the agent in a holistic manner.

**Steps:**

1.  **Run Evaluation Tests:**

    ```powershell
    pytest eval
    ```

    - This command executes all test files within the `eval` directory.

## Unit Tests

Unit tests focus on testing individual units or components of the code in isolation.

**Steps:**

1.  **Run Unit Tests:**

    ```powershell
    pytest tests/
    ```

    - This command executes all test files within the `tests/` directory.

## Configuration

You can find further configuration parameters in `backend/capital_agent/config.py`. This includes parameters such as agent name, app name, and the LLM model used by the agent.

## Deployment on Google Agent Engine

In order to inherit all dependencies of your agent you can build the wheel file of the agent and run the deployment.

1.  **Build Customer Service Agent WHL file**

    ```bash
    poetry build --format=wheel --output=deployment
    ```

1.  **Deploy the agent to agents engine**
    It is important to run deploy.py from within deployment folder so paths are correct

    ```bash
    cd deployment
    python deploy.py
    ```

### Testing deployment

This code snippet is an example of how to test the deployed agent.

```
import vertexai
from customer_service.config import Config
from vertexai.preview.reasoning_engines import AdkApp


configs = Config()

vertexai.init(
    project="<GOOGLE_CLOUD_LOCATION_PROJECT_ID>",
    location="<GOOGLE_CLOUD_LOCATION>"
)

# get the agent based on resource id
agent_engine = vertexai.agent_engines.get('DEPLOYMENT_RESOURCE_NAME') # looks like this projects/PROJECT_ID/locations/LOCATION/reasoningEngines/REASONING_ENGINE_ID

for event in remote_agent.stream_query(
    user_id=USER_ID,
    session_id=session["id"],
    message="Hello!",
):
    print(event)

```

## Future Improvements

As part of the system's evolution, several key enhancements are planned to strengthen the architecture and move toward a scalable, production-ready environment. The main development lines include:

### 1. **Integration with a Live Database**
A **relational database** will be deployed to serve as the single source of truth for up-to-date customer, product, and transaction data. This will replace the current static JSON data.

- **Goal:** Enable dynamic, persistent data queries by each specialized agent.
- **Benefit:** Agents will operate in real time with live backend data rather than static or temporary responses.

### 2. **Agent-Specific Tooling**
Each agent will have its own **custom database access toolbox**, allowing for more granular and efficient data retrieval. This will enable:
- Real-time queries by `customer_id` when the user provides it.
- Automated business logic based on the data retrieved.
- Seamless synchronization between the agent and backend systems.

### 3. **Enhanced Security and Data Governance**
IAM-based access control policies, audit logging, and traceability will be applied to ensure all data access complies with regulations like **GDPR**, **PSD2**, and **Open Banking** principles.



## Disclaimer

Customer 360 Orchestration System for Unified Banking is a prototype AI-driven orchestration platform developed for experimental and research purposes within the context of modern banking operations. This system is intended to demonstrate how intelligent agents can unify data from multiple banking subsystems—including CRM, core banking, risk, and product advisory—to generate actionable insights and personalized recommendations for customer service interactions.

#### Legal and Regulatory Compliance
While this system is designed with alignment to key regulatory frameworks such as:

- GDPR (General Data Protection Regulation – EU)

- PSD2 (Revised Payment Services Directive)

- AML (Anti-Money Laundering standards)

…the deployment and use of this solution in production banking environments requires careful legal, compliance, and security review by your institution. The orchestration engine itself does not constitute a certified financial advisory or risk assessment tool and must not be used to make final credit or compliance decisions without human oversight.

#### Data Privacy
This system assumes access to synthetic or anonymized data during development and testing. In any real-world scenario, integration with customer data must adhere strictly to applicable data protection laws and internal information governance policies. Role-based access controls, consent management, and data minimization principles must be enforced when handling sensitive customer information.

#### AI Limitations
The reasoning and decision-making capabilities of this AI agent are based on statistical inference and pre-configured rule engines. As such:

The recommendations provided may not be exhaustive or error-free.

Human-in-the-loop validation is recommended for actions involving legal, financial, or reputational implications.

The system may exhibit biases inherited from the underlying data or model configuration and should be monitored continuously.

#### Liability
The developers and contributors of this software disclaim all warranties, express or implied, including but not limited to the fitness of the system for a particular purpose. Under no circumstances shall the authors or affiliated institutions be liable for any loss, damages, or regulatory penalties arising directly or indirectly from the use or misuse of this orchestration system.

#### Deployment Considerations
This solution is intended for educational, proof-of-concept, or internal innovation use only. If you intend to deploy this agent into a production banking environment:

Ensure that all APIs, tools, and sub-agents are vetted through security, compliance, and risk teams.

Incorporate detailed audit logging, fallback mechanisms, and human escalation pathways.

Engage legal and compliance professionals to evaluate data use, retention, and automation decisions under relevant financial services laws.
