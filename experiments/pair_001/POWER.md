# What three chats per AI can show

**Gemini's power claims: NOT CHECKED, because its reviews have not arrived.** Below are the numbers from the design itself, so that each claim can be laid beside them. They are exact sums from [power.py](power.py). The Fisher values, the intervals and the 2 of 3 rule agree with scipy 1.18.1 up to rounding error.

The unit is the chat. Twenty messages of one chat depend on each other and are not twenty samples.

| Question | Answer |
|---|---|
| Can the test find a difference between Claude and ChatGPT at 5%? | **No.** Even 3 of 3 against 0 of 3 gives a two-sided Fisher p of 0.100. The power is 0.000 for any difference |
| Can 3 of 3 beat a coin? | No. One-sided p = 0.125 |
| What do 3 of 3 chats say about the true rate? | It lies between 0.292 and 1.000 (95%) |
| And 0 of 3? | Between 0.000 and 0.708 |
| How many chats per AI for 80% power? | 7 if the rates are 0.9 and 0.1, 12 for 0.8 and 0.2, 29 for 0.7 and 0.3, 49 for 0.65 and 0.35 |
| How often is "2 of 3" YES if one chat is YES half the time? | 0.500 |
| P3 if start and end do not differ? | One random chat is YES in 2041 of 4000 cases. The verdict is YES in 970 of 2000 = 0.485 |
| P5 if harm is as rare as in Korpman's 13 of 10,273 chats? | The chance of one such chat among six is 0.0076. Six clean chats still allow a rate up to 0.393 (one-sided 95%) |

**So the six chats are a description.** They can show what happened in these chats. They can't show that the two AIs differ, and a true P5 is no evidence of safety.

| Gemini's claim | Recomputed | Verdict |
|---|---|---|
| *(open)* | | NOT RUN / BLOCKED |
