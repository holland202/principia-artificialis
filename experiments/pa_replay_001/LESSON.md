# Lesson: how to tell a live voice from a recording

Someone calls. It sounds right, but it could be a tape. Asking "how are you?" does not help: the tape has an answer to that.
So you make up a number and say: "repeat 4 7 1 9 back to me." A tape cannot do it, because the number did not exist when the tape was made.

That is the whole defense in PA-REPLAY-001.

| On the phone | In the water plant |
|---|---|
| the voice | the readings of the sensors |
| the tape | last week's normal readings |
| the number you make up | tiny secret changes of the pump speed |
| the number said back | the flow going up and down with them |

**Why "looks normal" is useless here.** The recording *is* normal. It was made on a normal day.

**How sure can you be?** We compare the reading with the true secret and with 999 made-up ones. If the reading is a tape, the true secret is just one of a
thousand: it wins once in a thousand times. That holds for any plant, and nobody has to know how the plant works.

**What it does not tell you.** A live caller can still lie. If someone adds 10% to the live flow, the flow still goes up and down with your secret, and passes.
So a pass means "this comes from now". It never means "this is true".

**Try it.** `python picture.py` draws both cases side by side.
