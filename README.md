# Bajaj Finance EMI reminder voice agent

Asha is an AI voice agent built on [Bolna](https://bolna.ai). She calls a borrower, checks who they are, says what is due, and then either records a payment date or creates a payment link. She speaks English and Hindi. For hardship, disputes or a request for a person, she stops asking for payment, says she is transferring the caller, and ends the call.

**Call her:** https://kanaynarang-hash.github.io/bajaj-emi-voice-agent/ (Chrome, allow the microphone). **Bolna agent ID:** `06cfe2cc-9fac-4361-aad7-59b1bef85bac`

This is a student project (MRS #4). It uses made-up loan records and is not an official Bajaj Finance product.

## How a call runs

```mermaid
flowchart TD
    A[Greeting: AI assistant, call is recorded] --> B{Right person?}
    B -- No --> B1[Say nothing about a loan. Ask for a call-back time. End]
    B -- Yes --> C[Ask for loan ID and date of birth]
    C --> D[[verify_loan]]
    D -- No match twice --> D1[End politely, no hints]
    D -- Paid --> D2[Thank them. End]
    D -- Due or overdue --> E[Say the amount and date]
    E -- Pay later --> F[Read back date and amount]
    E -- Pay now --> G[Read back amount]
    F -- Clear yes --> H[[record_promise_to_pay]]
    G -- Clear yes --> I[[send_payment_link]]
    H --> J[Confirm. End]
    I --> J
    E -- Hardship, dispute, wants a person --> K[Stop asking for payment. Say transferring. End the call]
```

## What is in the call

```mermaid
flowchart LR
    P[Caller] <--> V[Bolna call engine]
    V --> S[Speech to text: Deepgram Nova-3 for English and Hindi]
    S --> L[Language model: GPT-5.4 mini with our prompt]
    L --> T[Text to speech: Sarvam Bulbul v3, voice Priya]
    T --> V
    L <--> M[3 tools: Mesa Sandbox API]
```

| File | What it is |
| --- | --- |
| `agent/system_prompt.md` | The full prompt |
| `agent/welcome_message.txt` | The greeting |
| `agent/hangup_prompt.md` | When the call may end |
| `agent/tools/*.json` | The three tools, with a placeholder instead of the key |
| `agent/extractions.json` | What Bolna logs after each call: outcome and promised date |
| `docs/index.html` | The call page |
| `evals/eval_set.csv` | Test cases with expected and actual results |
| `ONE_PAGER.md` | Latency, cost per call and business case |
| `setup_agent.py` | Updates the Bolna agent from these files |
| `smoke_test.py` | 15 checks against the live API |

## If a provider goes down

| Part | Main | Backup |
| --- | --- | --- |
| Speech to text | Deepgram Nova-3 (English and Hindi) | Sarvam Saaras v3 (English), Bolna Syl (Hindi) |
| Language model | OpenAI GPT-5.4 mini | The same model on Azure |
| Voice | Sarvam Bulbul v3, Priya | Azure Neerja (English), Swara (Hindi) |
| Mesa API | Three tools | Asha says nothing was saved, tries once more, then hands over |

The three provider backups are set in Bolna. We have not forced a provider to fail, so they are not tested.

## Safety rules

- No name, amount or loan detail until the loan ID and date of birth match. The API holds back EMI details until then too.
- Nothing is saved without a clear yes to the exact date and amount. "Maybe" is not a yes.
- No threats, and no guesses about penalties or credit scores.
- Never asks for an OTP, PIN, password or card number.
- Outbound calls are allowed only from 8 am to 7 pm.

## Set it up

You need Python 3, a Bolna account and a Mesa Sandbox key. There is nothing to install.

1. In Bolna, create an agent and add the three tools from `agent/tools/`.
2. Put your agent's ID in `AGENT_ID` in `setup_agent.py`.
3. Create a file called `.env` with these two lines. Git ignores it.

   ```
   MESA_API_KEY=your-sandbox-key
   BOLNA_API_KEY=your-bolna-key
   ```

4. Check the API: `python3 smoke_test.py`
5. Update the agent: `python3 setup_agent.py --with-key`

## Known limits

- Someone who knows both the loan ID and the date of birth would pass the check. A real launch should add a one-time code or a registered number check.
- The transfer is simulated. Asha says she is transferring the caller, then the call ends. No colleague is connected. A real launch needs a live transfer number.
- Dates in the prompt are fixed for 23 December 2026 to 4 January 2027, to match the sandbox.
- The sandbox creates a payment link but does not send a real SMS.
