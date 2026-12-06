# Bling Fiscal-Margin Auditor & Tax Shield (BLING)

Automates the real-time reconciliation of marketplace repasses against Bling NF-e data, identifying tax leakage in NCM/CEST classification and calculating true net margin after Simples Nacional, marketplace fees, and logistics costs. Prevents fiscal penalties by flagging non-compliant tax configurations before the NF-e issuance.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/bling/bling-fiscal-margin-auditor-tax-shield
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/bling/bling-fiscal-margin-auditor-tax-shield/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/bling/bling-fiscal-margin-auditor-tax-shield`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/bling-fiscal-margin-auditor-tax-shield/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
