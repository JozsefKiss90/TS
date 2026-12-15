# Which engine walks the graph? {#engines}

Keep the native interpreter and the `runGraph` port.[](source:adr)

- Both engines consult the same admitted workflow graph, guards and handlers.[](source:native)
- A graph built from the TaskSpec removes forbidden paths before any run starts.[](source:derive)
- File resume and thread resume are different protocols with different stored state.[](source:lesson20)
- Durable framework storage was never tested, so it stays an open question.[](source:limits)

@answer scope="Lessons 0017–0021"
@source adr title="ADR 0001" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=20:58

## Which record answers which question? {#records}

| Question | Record | Why |
| --- | --- | --- |
| What happened? | The trace | It appends one event per decision. {good:Complete} |
| Where do I resume? | The checkpoint | It holds the latest state only. {caution:Latest only} |

- [ ] Run the lab 13 tests.
- [ ] Read the ADR's triggers for a new review.
