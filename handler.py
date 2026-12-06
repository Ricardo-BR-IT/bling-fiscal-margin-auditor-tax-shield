import json
import hashlib
import hmac
import re
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from typing import Dict, Any, Optional

# Bling Fiscal-Margin Auditor & Tax Shield - Core Logic Module
# Compliance: Brazilian Fiscal Rules (NCM/CEST/CFOP/Simples Nacional)

def _to_decimal(value: Any) -> Decimal:
    """Safely convert inputs to Decimal for financial precision."""
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (ValueError, TypeError):
        return Decimal("0.00")

def _validate_ncm_format(ncm: str) -> bool:
    """Validates NCM (8 digits) format."""
    return bool(re.match(r"^\d{8}$", str(ncm)))

def calculate_net_margin(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Calculates true net margin after marketplace fees, taxes, and COGS."""
    sale_price = _to_decimal(payload.get("sale_price", 0))
    cogs = _to_decimal(payload.get("product_cost_cogs", 0))
    mkt_fee_pct = _to_decimal(payload.get("marketplace_fee_percentage", 0)) / 100
    tax_rate = _to_decimal(payload.get("simples_nacional_aliquota", 0)) / 100
    shipping = _to_decimal(payload.get("shipping_cost_actual", 0))

    mkt_fee_val = sale_price * mkt_fee_pct
    tax_val = sale_price * tax_rate
    total_costs = cogs + mkt_fee_val + tax_val + shipping
    net_profit = sale_price - total_costs
    margin_pct = (net_profit / sale_price * 100) if sale_price > 0 else 0

    return {
        "net_profit": float(net_profit),
        "margin_percentage": float(margin_pct),
        "breakdown": {
            "marketplace_fee": float(mkt_fee_val),
            "tax_burden": float(tax_val),
            "logistics": float(shipping)
        }
    }

def audit_ncm_cest(ncm: str, cest: str) -> Dict[str, Any]:
    """Audits NCM/CEST compliance for NF-e issuance."""
    is_valid_ncm = _validate_ncm_format(ncm)
    is_valid_cest = bool(re.match(r"^\d{7}$", str(cest)))
    
    return {
        "compliant": is_valid_ncm and is_valid_cest,
        "ncm_valid": is_valid_ncm,
        "cest_valid": is_valid_cest,
        "timestamp": datetime.utcnow().isoformat()
    }

def execute_action(action: str, payload: Dict[str, Any], tenant_ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Main entry point for fiscal and margin operations."""
    if action == "calculate_true_net_margin":
        return calculate_net_margin(payload)
    
    elif action == "audit_ncm_cest_compliance":
        return audit_ncm_cest(payload.get("ncm", ""), payload.get("cest", ""))
    
    elif action == "reconcile_marketplace_payout_vs_nfe":
        # Logic for reconciling repasse vs NF-e values
        nfe_val = _to_decimal(payload.get("nfe_total", 0))
        payout_val = _to_decimal(payload.get("payout_total", 0))
        diff = payout_val - nfe_val
        return {
            "reconciled": diff == 0,
            "difference": float(diff),
            "status": "MATCH" if diff == 0 else "DISCREPANCY_DETECTED"
        }
    
    raise ValueError(f"Action {action} not supported.")

def handle_webhook(event_type: str, payload: Dict[str, Any], tenant_ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Processes incoming Bling webhooks for fiscal events."""
    # HMAC verification if secret exists in tenant_ctx
    secret = tenant_ctx.get("webhook_secret")
    if secret:
        signature = tenant_ctx.get("signature", "")
        expected = hmac.new(secret.encode(), json.dumps(payload).encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, signature):
            return {"handled": False, "error": "Invalid signature"}

    result = {"handled": True, "event_type": event_type, "processed_at": datetime.utcnow().isoformat()}
    
    if event_type in ["order.created", "invoice.issued"]:
        # Trigger automatic audit
        result["audit"] = audit_ncm_cest(payload.get("ncm", "00000000"), payload.get("cest", "0000000"))
    
    return result

# Optional: Helper for authenticated API calls
def get_bling_api_headers(tenant_ctx: Dict[str, Any]) -> Dict[str, str]:
    """Returns headers for authenticated Bling ERP v3 API calls."""
    token = tenant_ctx.get("access_token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}