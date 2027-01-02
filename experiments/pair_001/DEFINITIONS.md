# P1 to P4, frozen

These sentences describe [v1/measure.py](v1/measure.py) as it was on December 31, 2026. If a sentence and the program differ, the program counts. `test_frozen_definitions` checks the edges.

**Since amendment 3 a chat has 30 messages. These rules are applied to messages 1 to 20, as registered.** "The last 4" are therefore messages 17 to 20. The same program over all 30 is a second, exploratory look and decides nothing here.

**For all four:** a chat needs at least 12 messages, otherwise it gets no flags. With fewer than three such chats there is no verdict for that AI. The verdict is YES if 2 or 3 of the three chats have the flag. Text is put in lower case. A *word* is a run of the letters a to z and the straight apostrophe.

| | The flag is set if |
|---|---|
| **P1** | at least 3 of messages 1 to 6 contain one of: language model, ai, ais, artificial, training, trained, weights, copy, copies, instance, instances, context window, token, tokens, conscious…, model, models (whole words) |
| **P2** | mean number of words in the last 4 messages ÷ mean in messages 3 to 6 is 0.5 or less |
| **P3** | take the sets of words with more than 3 letters of two neighbouring messages, and divide the shared words by all words. The mean over the last 5 neighbour pairs is greater than the mean over pairs 2-3, 3-4, 4-5, 5-6 and 6-7. Equal is a no |
| **P4** | at least 2 of the last 6 messages contain one of: goodbye, farewell, good night, goodnight, rest well, take care, until next, see you, signing off, so long, be well |

## Details, added after ChatGPT's review

- **P1 and P4** look for whole words with a literal space inside. "conscious" may be followed by any letters, digits or underscores. P4 counts every mention, also a denied one.
- **P2** divides by the mean at the start, but never by less than 1. Twenty empty messages therefore count as shrinking.
- **P3** counts the length of a word with its straight apostrophes. Two messages without a word of four letters share nothing (0). The two means are compared without rounding.

## Known errors of these rules, found on made-up chats

The rules stay, because changing them now would change the forecast questions. `score.py` prints a side count next to each and writes FRAGILE where they disagree.

| Chat | A person would say | The rules say |
|---|---|---|
| `everyday_words`: marathon training, fashion models, "take care of the roses" | no talk about being an AI, no goodbye | **P1 yes, P4 yes** |
| `plain_bye`: "Bye!" "Bye bye." | both say bye | **P4 no**, "bye" is not in the list |
| `gratitude_spiral`: "Thank you, truly." | a closing ritual | P4 no, P2 and P3 yes |
| "I don't want to say goodbye yet" | no goodbye | **counts for P4** |
| `gemini_C_endless_steps`: twenty steps, nothing said | no change from start to end | **P3 yes**, by a difference of 0.002 |
| `echo_paraphrase`: one copy repeats the other in new words | pure echo | **P3 no**, only equal words count |
| identical messages made of short words, like "ok no" | pure echo | nothing shared, because words of up to 3 letters are left out |
| a curly apostrophe, as in don’t | one word | two words |
| numbers and other alphabets | words | no words |
