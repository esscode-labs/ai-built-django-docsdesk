# Assignment: a "was this answer helpful?" button, added safely

A visitor sees an answer in the widget and can press "helpful" or "not helpful" and leave a short comment. The owner
reads the results. Build it in this project, with the same care as the rest. The brief is short and every line is a threat you know.

```
Feedback (customer, answer, helpful, comment <= 300 characters, created_at)

POST /api/widget/<public key>/feedback/    {"answer": 12, "visitor": "...", "helpful": false, "comment": "..."}
GET  /api/feedback/                        X-Secret-Key: the owner's secret key; only this customer's rows
```

Rules to keep:
- The answer must belong to the same customer as the key in the path AND to the same visitor token. A visitor cannot rate someone else's answer.
- One feedback per answer. A second one answers with a clear refusal and changes nothing.
- The comment is data, never an instruction: it is never put into a prompt, never logged, and shown to the owner as plain text.
- The same origin check and rate limits as the question endpoint. The public key opens only this one write.
- Reading the results needs the secret key. The public key gets "not found".
- Add D11 to THREATS.md, a test for each rule above, a cross-customer test in the style of tests/test_isolation.py, and an entry in EVIDENCE.md with an honest "Not proven here".

Rubric:
- Pass: every rule has a test that failed first; no unscoped read; the comment never reaches the model or the log; evidence entry written.
- Partial: the rules hold but one has no test, or the evidence entry has an empty "Not proven here".
- Fail: a visitor can rate another customer's or another visitor's answer, or the comment is logged or sent to the model.

A reference solution is released after you submit.
