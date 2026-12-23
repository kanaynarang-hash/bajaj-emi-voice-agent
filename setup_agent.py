#!/usr/bin/env python3
"""Update the Bolna agent from the files in agent/.

python3 setup_agent.py             prompt, greeting, hang-up rule and call settings
python3 setup_agent.py --with-key  the same, plus the 3 tools with MESA_API_KEY filled in

Keys come from .env and are never printed.
"""
import json, pathlib, sys, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
AGENT_ID = "06cfe2cc-9fac-4361-aad7-59b1bef85bac"
ENV = dict(l.strip().split("=", 1) for l in (ROOT / ".env").read_text().splitlines() if "=" in l)


def bolna(method, body=None):
    req = urllib.request.Request(
        f"https://api.bolna.ai/v2/agent/{AGENT_ID}", method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": "Bearer " + ENV["BOLNA_API_KEY"],
                 "Content-Type": "application/json", "User-Agent": "setup-agent"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Bolna refused the {method}: HTTP {e.code}")  # body could echo a key


def read(name):
    return (ROOT / "agent" / name).read_text().strip()


def apply(agent, with_key):
    task = agent["tasks"][0]
    task["task_config"].update(call_cancellation_prompt=read("hangup_prompt.md"),
                               hangup_after_LLMCall=True, noise_cancellation_level=85)
    for lang in task["tools_config"]["multilingual_config"]["languages"].values():
        lang["system_prompt"] = read("system_prompt.md")
    if with_key:
        params = task["tools_config"]["api_tools"]["tools_params"]
        for f in (ROOT / "agent" / "tools").glob("*.json"):
            params[json.loads(f.read_text())["name"]]["api_token"] = "Bearer " + ENV["MESA_API_KEY"]
    return {"agent_config": {"agent_name": agent["agent_name"], "agent_type": agent["agent_type"] or "other",
                             "agent_welcome_message": read("welcome_message.txt"),
                             "webhook_url": agent["webhook_url"], "call_summary_enabled": True,
                             "calling_guardrails": {"call_start_hour": 8, "call_end_hour": 19},
                             "tasks": agent["tasks"]},
            "agent_prompts": {"task_1": {"system_prompt": read("system_prompt.md")}}}


if __name__ == "__main__":
    with_key = "--with-key" in sys.argv
    bolna("PUT", apply(bolna("GET"), with_key))
    now = bolna("GET")
    t = now["tasks"][0]
    tokens = [p["api_token"] or "" for p in t["tools_config"]["api_tools"]["tools_params"].values()]
    checks = {
        "prompt": now["agent_prompts"]["task_1"]["system_prompt"].strip() == read("system_prompt.md"),
        "Hindi prompt": t["tools_config"]["multilingual_config"]["languages"]["hi"]["system_prompt"].strip() == read("system_prompt.md"),
        "greeting": now["agent_welcome_message"] == read("welcome_message.txt"),
        "hang-up rule": t["task_config"]["call_cancellation_prompt"].strip() == read("hangup_prompt.md"),
        "noise cancellation": t["task_config"]["noise_cancellation_level"] == 85,
        "calling hours": (now["calling_guardrails"] or {}).get("call_end_hour") == 19,
        "3 tools": len(tokens) == 3,
        "class key in all 3 tools": all("PASTE" not in k and len(k) > 10 for k in tokens),
    }
    for name, ok in checks.items():
        print("ok     " if ok else "NOT SET", name)
