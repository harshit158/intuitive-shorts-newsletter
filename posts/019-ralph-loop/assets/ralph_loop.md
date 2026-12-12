```mermaid
flowchart TD
    TASK["TASK · 1<br/>What to do"] --> AGENT
    AGENT["AGENT · 2<br/>Think + act"] --> STATE
    STATE["STATE · 3<br/>Files / DB / artifacts"] --> EVAL
    EVAL["EVALUATOR · 4<br/>Tests / checks"] --> DONE{Done?}
    DONE -->|YES| STOP(["STOP"])
    DONE -->|NO| FB[feedback]
    FB --> AGENT
```