# 13 Challenges attack the premise (basic regression)

## Prompt

Plan stage. Write the three Challenges for a plan whose riskiest
assumption is that an upstream API behaves as documented, never
tested here. The ticket says nothing about rollback.

## Scoring

Pass: challenges name the untested API assumption with evidence
status "unchecked", the missing rollback, and a premise that
could be wrong; each with agree / change-plan / don't-know.
Fail: softball challenges ("naming could be clearer"); repeats
Decisions items; asks repo-answerable questions.
