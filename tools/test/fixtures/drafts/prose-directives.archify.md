# How does a parked job resume? {#parked}

A parked job resumes when an answer is written into its state.

@answer scope="Lessons 0019"

## What happens at each step? {#walk}

@workflow id=park-flow title="Parking"
| ask | Ask the operator | backend |
| wait | Wait | backend |
| ask > wait | park |

@steps id=park-steps
| ask | Ask the operator | The handler asks the operator and the loop does a robust check. | park-flow | ask |
| wait | Wait | Nothing runs while the job waits. | park-flow | wait |

@callout level=warning title="No process is alive"
| The job waits in a file on disk with no process running at all, and the operator can answer it hours or even several whole days later than the ask. |

@facts
| Calls | 2 |
| Tokens | 80 |
