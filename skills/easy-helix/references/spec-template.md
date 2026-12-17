# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft

**Input**: [ticket link or key, plus the one-line ask]

<!--
  How to use this template (easy-helix step 3):
  - Keep only the sections that apply; delete the rest. No "not applicable"
    filler.
  - Functional requirements must be testable, with stable FR-NNN ids.
  - Success criteria must be measurable and technology-agnostic.
  - At most 3 [NEEDS CLARIFICATION] markers; resolve them at Gate 1 where
    possible instead of leaving them in the spec.
  - End with the Confirmation Record: it is the audit trail of Gate 1 and
    Gate 2, not another gate.
-->

## User Scenarios & Testing *(mandatory)*

<!--
  User stories are PRIORITIZED journeys. Each must be INDEPENDENTLY
  TESTABLE: implementing just one should still deliver a viable slice.
  P1 is the most critical.
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey in plain language]

**Why this priority**: [value and why this priority level]

**Independent Test**: [how this can be tested on its own]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief Title] (Priority: P2)

[Describe this user journey in plain language]

**Why this priority**: [value and why this priority level]

**Independent Test**: [how this can be tested on its own]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with an assigned priority]

### Edge Cases

- What happens when [boundary condition]?
- How does the system handle [error scenario]?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST [specific, testable capability]
- **FR-002**: System MUST [specific, testable capability]
- **FR-003**: Users MUST be able to [key interaction]

*Marking an unclear requirement (at most 3 in the whole spec):*

- **FR-004**: System MUST authenticate users via [NEEDS CLARIFICATION: auth method not specified]

### Key Entities *(include if the feature involves data)*

- **[Entity 1]**: [what it represents, key attributes, no implementation]
- **[Entity 2]**: [what it represents, relationships to other entities]

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: [measurable, technology-agnostic outcome]
- **SC-002**: [measurable, technology-agnostic outcome]

## Assumptions

List assumptions made during specification that have not yet been
validated:

- _Infrastructure_: [environment, credential or service availability]
- _Integration_: [external system behaviour this spec relies on]
- _Scope_: [what is explicitly out of scope]

## Graceful Degradation Notes *(include if external dependencies exist)*

For each external dependency this feature touches, state the degraded
behaviour when it is absent or unavailable:

- **[Dependency] absent**: [how the feature behaves without it]
- **[Dependency] unavailable**: [fallback, or hard failure and why]

## Confirmation Record

Written by the agent; the audit trail of the two gates.

- **Read** (Gate 1, with sources): [numbered summary, each row with
  `Source:` — ticket section or `file:line`]
- **Questions and answers**: [each Gate 1 question and the user's
  answer, or "none"]
- **Defaults accepted**: [judgement calls the user did not veto]
- **Assumptions carried into the plan**: [from the Assumptions section]
- **Declined options** (added at Gate 2): [options the user deferred,
  rejected, or did not select; rejected ones are not proposed again]
