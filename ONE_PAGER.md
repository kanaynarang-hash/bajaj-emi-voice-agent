# One-pager: Bajaj Finance EMI reminder agent

**What it does.** Asha calls a borrower, checks the loan ID and date of birth, says what is due, and records a payment date or creates a payment link after a clear yes.

**Where things are.** [Prompt](agent/system_prompt.md). [Tool JSON](agent/tools). [Test log](evals/eval_set.csv). [Call page](https://kanaynarang-hash.github.io/bajaj-emi-voice-agent/). [Pitch deck](https://claude.ai/artifact/RrKpmNY8sx7coqPe52CzEy).

## Measured results

| Measure | Result |
| --- | --- |
| Live API checks | 15 of 15 passed (23 December 2026) |
| Agent test cases | 32 of 32 pass: 26 by chat, 6 by voice. 12 passed after a fix |
| Reply time, median | 0.92 seconds (70 replies, 10 voice calls) |
| Reply time, worst | 2.4 seconds |
| Cost per test call | US$0.15 on average ($0.165 for 2 min 45 s, $0.138 for 2 min 2 s) |

Reply time is from Bolna's call log: from the caller's words reaching the language model to Asha's first audio. The short pause that checks the caller has finished comes on top. It covers 10 web calls on 23 December 2026: 3 live calls and 7 test calls that replayed the caller's recorded words. Cost is from the first 2 live calls.

**What the voice calls taught us.** Four faults showed up only by voice. Asha asked for the loan ID again when it came in pieces, asked "Shall I note it?" with no date agreed, used an English waiting line in a Hindi call, and missed short Hindi answers. We changed the prompt, the tools and the Hindi speech to text. On the same recorded words, Deepgram Nova-3 heard every part, while Bolna Syl and Sarvam Saaras v4 each missed some.

**Speed against safety.** We tried turning off the model's thinking to reply faster. It then checked a loan with a birth date the caller never gave (run 3261706b), so we turned it back on and kept the slower replies.

**Known limits.** On one live call "30 December" was heard as 23, and the caller said yes to the read-back; she now says "today" when the date is today. In 1 of 5 replayed calls Asha misheard the loan ID and asked for all six digits again. Two live calls lost their sound in the first 10 seconds; the cause is not proven, so the call page now offers a backup connection.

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
