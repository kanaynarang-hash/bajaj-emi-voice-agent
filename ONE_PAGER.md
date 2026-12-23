# One-pager: Bajaj Finance EMI reminder agent

**What it does.** Asha calls a borrower, checks the loan ID and date of birth, says what is due, and records a payment date or creates a payment link after a clear yes.

**Where things are.** Prompt: `agent/system_prompt.md`. Tools: `agent/tools/`. Test log: `evals/eval_set.csv`.

## Measured results

| Measure | Result |
| --- | --- |
| Live API checks | 15 of 15 passed (23 December 2026) |
| Agent test cases | 27 of 28 pass: 25 by chat, 2 by voice. 7 passed after a fix. 1 needs a new spoken call |
| Reply time, median | 0.93 seconds (28 replies, 2 voice calls) |
| Reply time, worst | 1.7 seconds |
| Cost per test call | US$0.15 on average ($0.165 for 2 min 45 s, $0.138 for 2 min 2 s) |

Reply time is from Bolna's call log: from the caller's words reaching the language model to Asha's first audio. The 0.3 second wait that checks the caller has finished comes on top. Both calls were web calls on 23 December 2026 (runs 7f386df2 and d723050f).

**What the voice calls taught us.** Asha asked for the loan ID again when it came in pieces, asked "Shall I note it?" with no date agreed, and used an English waiting line in a Hindi call. We changed the prompt and tools for all three. The first two pass by chat; the Hindi line needs a new voice call.

## Business case (estimates)

| Cost of one call | Person | Asha |
| --- | --- | --- |
| Talk time | 3 min | 2 min |
| Agent or AI time | ₹20.00 | ₹11.04 |
| Phone line | ₹1.00 | Included |
| 15% that still need a person | None | ₹3.15 |
| **Total** | **₹21.00** | **₹14.19** |

At 100,000 calls a month that saves about ₹6.8 lakh, or 32% per call. If setup costs ₹5 lakh, it pays back in under one month.

Only the ₹5.52 a minute is a listed price ([Bolna Standard rate](https://www.bolna.ai/pricing), phone line included). Our two test calls came to about $0.063 a minute, against the $0.06 listed. We estimated the rest: ₹40,000 a month per agent, 100 talk hours a month, call lengths, volume, setup cost and the 15% that still need a person.

## Pilot

Four weeks, beside today's process. Go ahead only if cost per EMI paid is at least 20% lower, repayment is no more than 2 points below today's process, and there are zero privacy or consent breaches. These targets are proposals.
