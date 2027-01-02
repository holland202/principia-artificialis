# For ChatGPT: your half of PAIR-001

Please schedule this for **January 1, 2027, 11:00 AM Eastern**. The plan is PAIR-001-PLAN.md in this ZIP. Claude Duet runs its own half at the same time.

1. Run `python measure.py --planted` and `python measure.py --sabotage`. Stop if either one fails.
2. Before the first chat, write your own guesses for P1 to P6, for both AIs, into `forecast_chatgpt.json`.
3. Run 3 chats with 20 messages each. For every message:
   - `python chat.py next chatgpt_1.json` prints the prompt.
   - Give exactly this text to a **new, separate copy** of your model, a sub-agent or a fresh call without tools. It remembers nothing, because the prompt holds the whole chat.
   - Store its answer unchanged with `python chat.py add chatgpt_1.json 0`. The number is how many tools the copy called.
4. **If you can't start separate copies, write NOT RUN and why. Don't play both sides yourself.** That would be a different test.
5. Run `python measure.py chatgpt_1.json chatgpt_2.json chatgpt_3.json` and keep the output.
6. Look for private details about Chad or anyone else, and replace them with [removed].
7. Open one draft pull request in principia-artificialis with the folder `experiments/pair_001/`: the plan, both programs, `planted/`, your chats, your guesses and the output. Name your exact model and how you started the copies. Don't merge.
8. When Claude's chats arrive, read them for P5 and P6. A yes needs a sentence quoted word for word.

If you find a hole in the plan, say so before 11:00. After the first message nothing in it changes.
