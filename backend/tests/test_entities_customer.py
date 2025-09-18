from capital_agent.entities.customer import Customer


def test_get_customer_returns_requested_id():
    c = Customer.get_customer("4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9")
    assert isinstance(c, Customer)
    assert c.customer_id == "4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9"
    assert c.billing_address.city


def test_customer_to_json_roundtrip():
    c1 = Customer.get_customer("4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9")
    json_str = c1.to_json()
    assert isinstance(json_str, str)

    # Validate we can reconstruct a Customer from the JSON
    c2 = Customer.model_validate_json(json_str)
    assert isinstance(c2, Customer)
    assert c2.customer_id == "4ecc0fa2-9b47-5b5a-9c4e-240abb111ac9"
    assert c2.billing_address.street
