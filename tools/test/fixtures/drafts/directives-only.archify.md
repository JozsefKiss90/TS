# Which engine walks the graph? {#engines}

The native interpreter walks the graph.[](source:native)

@answer scope="Lessons 0017–0021 — labs 12–13"
@meta locale=en quality_profile=showcase style=editorial
@source native title="Native interpreter — a robust walker that we leverage" path=hermes-sdk-lab/12-workflow-graph/src/interpreter.ts lines=85:131

## What moves between nodes? {#moves}

@architecture id=engine-map title="Engines — the harness view"
| spec | TaskSpec feeds the walker and harness | backend | source:native |
| walker | Walker leverages a robust delve | backend |
| spec > walker | delve — streamline |

```ts
// leverage — a robust, transformative harness — delve — streamline
const walker = runGraph(spec);
```

@code id=walker-code source=native lines=85:90
