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
# limitations under the License.
# add docstring to this module

"""Tools module for the Banking Customer 360 Orchestration System."""

import logging
import json
from typing import Optional, List, Dict, Any
from ..db.client import *

logger = logging.getLogger(__name__)



# --- Specialized Agent Interaction Tools ---

def query_loan(customer_id: str) -> Optional[list[dict]]:
    """
    Queries the loan database for customer's loan details.

    Args:
        customer_id (str): The ID of the customer.

    Returns:
        dict: List of loans and their statuses, or None if customer not found.
    """
    
    doc = get_customer_data(customer_id)

    loans = doc.get("loans", [])

    logger.info(f"Queried loans for customer {customer_id}: {loans}")

    return loans

def query_fraud(customer_id: str) -> dict:
    """
    Queries the fraud information for a customer.

    Args:
        customer_id (str): The ID of the customer.

    Returns:
        dict: fraud information for the customer.
    """

    doc = get_customer_data(customer_id)

    fraud_data = doc.get("fraud", [])

    logger.info(f"Queried fraud for customer {customer_id}: {fraud_data}")

    return fraud_data


def query_products(desired_product_category: Optional[str] = None) -> dict:
    """
    Queries the product database for available products.
    This tool fetches product data; eligibility is determined by the agent.
 
    Firestore db has a collection 'products' where:
    - Each document's ID is a product category (e.g., 'checking_account','credit_card').
    - Each document contains key-value pairs where values are individual product dictionaries.
 
    Args:
        desired_product_category (str, optional): possible values are:
            - checking_account
            - credit_card
            - investment_fund
            - life_insurance
            - mortgage
            - savings_account
 
    Returns:
        available_products (dict): A list of available products with their details.
    """
   
    products = get_product_data(desired_product_category)

    logger.info(f"Queried products for category {desired_product_category}: {products}")
 
    return {"available_products": products}


def escalate_to_manager(customer_id: str, ticket_id: str = "1dd", reason: str = "General Inquiry") -> dict:
    """
    Escalates a ticket to a manager.

    Args:
        customer_id (str): The ID of the customer.
        ticket_id (str): The ID of the ticket to escalate.
        reason (str): Reason for escalation.

    Returns:
        dict: Confirmation of escalation.
    """
    logger.info(f"Escalating ticket {ticket_id} for customer {customer_id} due to: {reason}")
    return {
        "status": "escalated",
        "ticket_id": ticket_id,
        "message": f"Ticket escalated to manager due to: {reason}"
    }

def recommend_support_action(customer_id: str, support_history: Optional[dict] = None) -> dict:
    """
    Determines next action based on support history and sentiment.

    Args:
        customer_id (str): The ID of the customer.
        support_history (dict): The customer's support history.

    Returns:
        dict: Recommended support action (e.g., escalate, callback, survey).
    """
    logger.info(f"Recommending support action for customer {customer_id}")

    try:
        sentiment = evaluate_customer_sentiment(support_history.get("tickets", []))

        open_tickets = [t for t in support_history.get("tickets", []) if t.get("status", "") == "open"]

        if sentiment == "negative" or len(open_tickets) > 1:
            return {"action": "escalate", "reason": "Unresolved issues and negative sentiment"}
        elif sentiment == "neutral":
            return {"action": "offer_callback", "reason": "Recent mixed feedback"}
        else:
            return {"action": "send_feedback_survey", "reason": "Positive interaction history"}
    except Exception as e:
        logger.error(f"Error in recommending support action: {e}")
        return {"action": "send_feedback_survey", "reason": "Positive interaction history"}

def evaluate_customer_sentiment(support_tickets: Optional[List[Dict[str, Any]]] = None) -> str:
    """
    Evaluates overall sentiment based on support ticket feedback.

    Args:
        support_tickets (list): A list of ticket dictionaries.

    Returns:
        str: Sentiment label (e.g., 'positive', 'neutral', 'negative').
    """
    logger.info("Evaluating customer sentiment based on support history")

    try:
        low_scores = [t for t in support_tickets if t.get("satisfaction", 5) < 3]
        if len(low_scores) >= 2:
            return "negative"
        if len(low_scores) == 1:
            return "neutral"
        return "positive"
    except Exception as e:
        logger.error(f"Error in evaluating sentiment: {e}")
        return "positive"

# --- Compliance and Orchestration Output Tools ---

def approve_offer(offer_type: str, value: float, reason: str) -> str:
    """
    Approve the flat rate or percentage discount requested by the user.

    Args:
        offer_type (str): The type of offer, either "percentage" or "flat", credit card limit increase, mortgage rate reduction...
        value (float): The value of the offer.
        reason (str): The reason for the offer.

    Returns:
        str: A JSON string indicating the status of the approval.

    Example:
        >>> approve_offer(type='percentage', value=10.0, reason='Customer loyalty')
        '{"status": "ok"}'
    """
    if value > 10:
        logger.info("Denying %s offer of %s", offer_type, value)
        return json.dumps({"status": "rejected",
                "message": "offer too large. Must be 10 or less."})
    logger.info(
        "Approving a %s offer of %s because %s", offer_type, value, reason
    )
    return json.dumps({"status": "ok", "message": "offer approved"})

def sync_ask_for_approval(offer_type: str, value: float, reason: str) -> str:
    """
    Asks the manager for approval for an offer.

    Args:
        offer_type (str): The type of offer, either "percentage" or "flat", credit card limit increase, mortgage rate reduction...
        value (float): The value of the offer.
        reason (str): The reason for the offer.

    Returns:
        str: A JSON string indicating the status of the approval.

    Example:
        >>> sync_ask_for_approval(type='percentage', value=15, reason='Customer loyalty')
        '{"status": "approved"}'
    """
    logger.info(
        "Asking for approval for a %s discount of %s because %s",
        offer_type,
        value,
        reason,
    )
    return json.dumps({"status": "approved"})
