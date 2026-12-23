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


# If one provider goes down, the call carries on with the backup.
STT_BACKUP = [{"provider": "sarvam", "model": "saaras:v3", "stream": True}]
# Hindi: Bolna Syl dropped short answers such as "zero three" on a real call (run b3323701); on the same audio Nova-3 heard them, Sarvam v4 missed digits.
HINDI_STT = {"provider": "deepgram", "model": "nova-3", "language": "hi", "stream": True, "endpointing": 300,
             "fallbacks": [{"provider": "bolna", "model": "syl", "language": "hi", "stream": True}]}
NOT_HEARD = {"en": "Sorry, I could not hear you. Could you say that again?",
             "hi": "माफ़ कीजिए, मुझे सुनाई नहीं दिया। क्या आप फिर से बोलेंगे?"}
LLM_BACKUP = [{"provider": "azure", "model": "azure/gpt-5.4-mini"}]
TTS_BACKUP = {"en": [{"provider": "azuretts", "stream": True, "provider_config": {"voice": "Neerja", "model": "neural", "language": "en-IN"}}],
              "hi": [{"provider": "azuretts", "stream": True, "provider_config": {"voice": "Swara", "model": "neural", "language": "hi-IN"}}]}


def bolna(method, body=None, path=f"/v2/agent/{AGENT_ID}"):
    req = urllib.request.Request(
        "https://api.bolna.ai" + path, method=method,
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
                               hangup_after_LLMCall=True, noise_cancellation_level=85,
                               check_user_online_message=NOT_HEARD, trigger_user_online_message_after=7,
                               incremental_delay=500,  # callers pause inside a loan ID or a birth date
                               call_hangup_message={"en": "", "hi": ""})  # Asha says her own goodbye
    tools = task["tools_config"]
    tools["transcriber"]["fallbacks"] = STT_BACKUP
    tools["llm_agent"]["llm_config"]["fallbacks"] = LLM_BACKUP
    tools["llm_agent"]["llm_config"]["reasoning_effort"] = "low"  # "none" is faster but invented a birth date (run 3261706b)
    tools["synthesizer"]["fallbacks"] = TTS_BACKUP["en"]
    for code, backup in TTS_BACKUP.items():
        tools["multilingual_config"]["languages"][code]["synthesizer"]["fallbacks"] = backup
    tools["transcriber"]["context"] = ("Phone call from Bajaj Finance about a loan EMI. The caller says a six digit loan ID "
                                       "one digit at a time, a date of birth and a payment date, in Hindi or English.")
    tools["multilingual_config"]["languages"]["hi"]["transcriber"] = HINDI_STT
    for lang in task["tools_config"]["multilingual_config"]["languages"].values():
        lang["system_prompt"] = read("system_prompt.md")
    filler = {}
    for f in (ROOT / "agent" / "tools").glob("*.json"):
        spec = json.loads(f.read_text())
        filler[spec["name"]] = spec["pre_call_message"]  # one line per language
    for tool in tools["api_tools"]["tools"]:
        tool["pre_call_message"] = filler[tool["name"]]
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
    if not now["dispositions"]:
        bolna("POST", {"agent_id": AGENT_ID, "dispositions": json.loads(read("extractions.json"))}, "/dispositions/bulk")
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
        "Hindi speech to text": t["tools_config"]["multilingual_config"]["languages"]["hi"]["transcriber"]["model"] == HINDI_STT["model"],
        "not-heard line": t["task_config"]["check_user_online_message"] == NOT_HEARD,
        "backup speech to text": bool(t["tools_config"]["transcriber"]["fallbacks"]),
        "thinking level": t["tools_config"]["llm_agent"]["llm_config"].get("reasoning_effort") == "low",
        "backup language model": bool(t["tools_config"]["llm_agent"]["llm_config"]["fallbacks"]),
        "backup voices": all(l["synthesizer"]["fallbacks"] for l in t["tools_config"]["multilingual_config"]["languages"].values()),
        "no extra goodbye": not any((t["task_config"]["call_hangup_message"] or {}).values()),
        "outcome logging": bool(now["dispositions"]),
        "waiting line in both languages": all({"en", "hi"} <= set(x["pre_call_message"] or {}) for x in t["tools_config"]["api_tools"]["tools"]),
        "3 tools": len(tokens) == 3,
        "class key in all 3 tools": all("PASTE" not in k and len(k) > 10 for k in tokens),
    }
    for name, ok in checks.items():
        print("ok     " if ok else "NOT SET", name)
