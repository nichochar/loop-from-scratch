# Skill: testing

We use pytest. After any change, run:

```
python3 -m pytest -q
```

If tests fail because of your change, fix it before declaring done. There is
ONE pre-existing failing test (`test_add_empty_input`) — that's a bug we're
intentionally tracking in TODO.md. Don't try to "fix" it by changing the test.
Fix the actual bug in the code.
