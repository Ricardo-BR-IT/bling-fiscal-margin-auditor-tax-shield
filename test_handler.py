import pytest
import hmac
import hashlib
import json
from handler import execute_action, handle_webhook

def test_calculate_true_net_margin_precision():
    """Test financial precision and margin calculation logic."""
    payload = {
        "sale_price": 100.00,
        "product_cost_cogs": 45.00,
        "marketplace_fee_percentage": 18.5,
        "simples_nacional_aliquota": 6.45,
        "shipping_cost_actual": 22.90
    }
    result = execute_action("calculate_true_net_margin", payload, {})
    
    # 100 - (45 + 18.5 + 6.45 + 22.9) = 100 - 92.85 = 7.15
    assert result["net_profit"] == 7.15
    assert result["margin_percentage"] == 7.15
    assert result["breakdown"]["marketplace_fee"] == 18.50
    assert result["breakdown"]["tax_burden"] == 6.45

def test_audit_ncm_cest_compliance_logic():
    """Test NCM/CEST validation rules."""
    # Valid case
    res_valid = execute_action("audit_ncm_cest_compliance", {"ncm": "12345678", "cest": "1234567"}, {})
    assert res_valid["compliant"] is True
    assert res_valid["ncm_valid"] is True
    
    # Invalid case
    res_invalid = execute_action("audit_ncm_cest_compliance", {"ncm": "123", "cest": "99"}, {})
    assert res_invalid["compliant"] is False
    assert res_invalid["ncm_valid"] is False
    assert res_invalid["cest_valid"] is False

def test_reconcile_marketplace_payout_vs_nfe():
    """Test reconciliation logic for discrepancies."""
    # Match case
    match = execute_action("reconcile_marketplace_payout_vs_nfe", {"nfe_total": 100.0, "payout_total": 100.0}, {})
    assert match["reconciled"] is True
    assert match["status"] == "MATCH"
    
    # Discrepancy case
    diff = execute_action("reconcile_marketplace_payout_vs_nfe", {"nfe_total": 100.0, "payout_total": 95.5}, {})
    assert diff["reconciled"] is False
    assert diff["difference"] == -4.5
    assert diff["status"] == "DISCREPANCY_DETECTED"

def test_handle_webhook_with_signature():
    """Test webhook processing with HMAC security."""
    secret = "super-secret-key"
    payload = {"order_id": "123", "ncm": "12345678", "cest": "1234567"}
    signature = hmac.new(secret.encode(), json.dumps(payload).encode(), hashlib.sha256).hexdigest()
    
    ctx = {"webhook_secret": secret, "signature": signature}
    result = handle_webhook("order.created", payload, ctx)
    
    assert result["handled"] is True
    assert "audit" in result
    assert result["audit"]["compliant"] is True

def test_handle_webhook_invalid_signature():
    """Test webhook rejection on bad signature."""
    ctx = {"webhook_secret": "secret", "signature": "wrong-sig"}
    result = handle_webhook("order.created", {}, ctx)
    assert result["handled"] is False
    assert result["error"] == "Invalid signature"

def test_boundary_and_zero_values():
    """Test resilience against zero or empty inputs."""
    # Zero sale price should not raise division by zero
    payload = {"sale_price": 0, "product_cost_cogs": 10}
    result = execute_action("calculate_true_net_margin", payload, {})
    assert result["margin_percentage"] == 0
    assert result["net_profit"] == -10.00
    
    # Empty strings/None handling
    res_empty = execute_action("audit_ncm_cest_compliance", {"ncm": None, "cest": ""}, {})
    assert res_empty["compliant"] is False

def test_unsupported_action():
    """Ensure unsupported actions raise ValueError."""
    with pytest.raises(ValueError, match="Action invalid_action not supported."):
        execute_action("invalid_action", {}, {})