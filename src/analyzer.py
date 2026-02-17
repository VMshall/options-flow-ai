import os
import re
import json
import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


def analyze_options_flow(ticker: str, flow_data: list) -> dict:
    flow_summary = json.dumps(flow_data[:15], indent=2)

    prompt = f"""You are an options flow analyst interpreting unusual institutional options activity.

Ticker: {ticker}
Flow data:
{flow_summary}

Respond ONLY with valid JSON:
{{
  "interpretation": "string — 3-4 sentences: what this flow pattern suggests about institutional positioning",
  "directional_bias": "bullish|bearish|neutral",
  "conviction": "high|medium|low",
  "key_signals": [
    {{"signal": "string", "explanation": "string"}}
  ],
  "risk_scenarios": [
    {{"scenario": "string", "probability": "string", "impact": "string"}}
  ],
  "flow_type": "string — e.g. directional bet, hedge, covered call, gamma squeeze setup",
  "suggested_reading": "string — what additional data would confirm or deny this thesis"
}}

Consider: IV skew, put/call ratio, open interest changes, unusual volume vs OI, expiry clustering, and premium size."""

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response.content[0].text.strip()
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw)
