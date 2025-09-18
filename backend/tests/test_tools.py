import json
from datetime import datetime

import pytest

from capital_agent.tools.tools import (
    query_loan,
    query_fraud,
    query_products,
    escalate_to_manager,
    recommend_support_action,
    evaluate_customer_sentiment,
    generate_unified_customer_profile,
    enforce_compliance_rules,
    send_call_companion_link,
    approve_offer,
    sync_ask_for_approval,
    access_cart_information,
    modify_cart,
    get_product_recommendations,
    check_product_availability,
    generate_qr_code,
)


def test_query_loan_without_application_id():
    result = query_loan("4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9")
    assert result["customer_id"] == "4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9"
    assert isinstance(result.get("active_loans"), list)


def test_query_loan_with_application_id():
    result = query_loan("4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9", loan_application_id="4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9")
    assert result["status"] == "pending_review"
    assert result["application_id"] == "4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9"


# TODO: Add when we have a products database to test this
# def test_query_products_filters_by_category():
#     all_products = query_products("cust-1")
#     only_savings = query_products("cust-1", desired_product_category="savings")
#     assert len(only_savings["recommendations"]) <= len(all_products["recommendations"])
#     assert all(p["category"] == "savings" for p in only_savings["recommendations"])


# def test_escalate_to_manager_returns_expected_fields():
#     result = escalate_to_manager("cust-1", ticket_id="t1", reason="Test")
#     assert result["status"] == "escalated"
#     assert result["ticket_id"] == "t1"


# def test_evaluate_customer_sentiment():
#     assert evaluate_customer_sentiment([]) == "positive"
#     assert evaluate_customer_sentiment([{"satisfaction": 2}]) == "neutral"
#     assert (
#         evaluate_customer_sentiment([{"satisfaction": 2}, {"satisfaction": 1}])
#         == "negative"
#     )


# def test_recommend_support_action_happy_path():
#     support_history = {
#         "tickets": [
#             {"id": 1, "status": "closed", "satisfaction": 5},
#         ]
#     }
#     result = recommend_support_action("cust-1", support_history)
#     assert result["action"] in {"send_feedback_survey", "offer_callback", "escalate"}


# def test_generate_unified_customer_profile_includes_core_sections():
#     profile = generate_unified_customer_profile(
#         customer_id="cust-1",
#         crm_data={"name": "Alice"},
#         core_banking_data={"total_deposits": 25000},
#         digital_activity={"visits": 5},
#         loan_info={"active": True},
#         fraud_info={"overall_risk_profile": "low"},
#     )
#     assert profile["customer_id"] == "cust-1"
#     assert "crm_summary" in profile and "financial_summary" in profile
#     assert "next_best_actions" in profile and isinstance(profile["next_best_actions"], list)


# def test_enforce_compliance_rules_is_compliant():
#     result = enforce_compliance_rules("cust-1", {"foo": "bar"}, "data_access")
#     assert result["status"] in {"compliant", "requires_explicit_consent"}


# def test_send_call_companion_link_formats_message():
#     result = send_call_companion_link("+12065550123")
#     assert result["status"] == "success"
#     assert "+12065550123" in result["message"]


# @pytest.mark.parametrize(
#     "value,expected_status",
#     [
#         (5, "ok"),
#         (10, "ok"),
#         (11, "rejected"),
#     ],
# )
# def test_approve_offer_thresholds(value, expected_status):
#     payload = json.loads(approve_offer("percentage", value=value, reason="test"))
#     assert payload["status"] == expected_status


# def test_sync_ask_for_approval_returns_approved():
#     payload = json.loads(sync_ask_for_approval("percentage", value=15, reason="x"))
#     assert payload["status"] == "approved"


# def test_access_cart_information_shape():
#     cart = access_cart_information("cust-1")
#     assert isinstance(cart["items"], list)
#     assert "subtotal" in cart


# def test_modify_cart_returns_success():
#     result = modify_cart("cust-1", items_to_add=[{"product_id": "x", "quantity": 1}], items_to_remove=[])
#     assert result["status"] == "success"
#     assert result["items_added"] is True


# def test_get_product_recommendations_respects_plant_type_case_insensitive():
#     recs = get_product_recommendations("PETUNIAS", "cust-1")
#     assert "recommendations" in recs and len(recs["recommendations"]) >= 1


# def test_check_product_availability_contains_quantity():
#     result = check_product_availability("soil-456", "pickup")
#     assert result["available"] is True
#     assert result["quantity"] >= 0


# @pytest.mark.parametrize(
#     "discount_type,discount_value,ok",
#     [
#         ("percentage", 5, True),
#         ("percentage", 11, False),
#         ("fixed", 10, True),
#         ("fixed", 21, False),
#         ("", 10, True),
#     ],
# )
# def test_generate_qr_code_guardrails(discount_type, discount_value, ok):
#     result = generate_qr_code("cust-1", discount_value, discount_type, 30)
#     if ok:
#         assert isinstance(result, dict)
#         # sanity check date
#         datetime.fromisoformat(result["expiration_date"])
#     else:
#         assert isinstance(result, str) and "cannot generate" in result
