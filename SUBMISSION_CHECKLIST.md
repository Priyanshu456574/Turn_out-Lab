# Final submission checklist

- Submit `Turnout_Lab_Final_Presentation.pdf` (exactly three landscape pages). Verify candidate name, currently Rachit Jhariya.
- Submit an accessible product URL OR working demo, and README.md. The source ZIP is supplementary, not a hosted demo.
- Use a NEW Gemini API key kept in a private shell environment (do not embed or share it). Run `python3 live_check.py`, review each answer, then `python3 server.py`.
- Open http://localhost:8000. Demo historical performance; compare Paid Social vs College Partnerships; ask a follow-up; change capacity to 2400, save, and ask again; restore 3000. Enter simulated pilot data, inspect the decision and directional forecast, ask the analyst to explain. Ask an unsupported question about venue capacity; request and confirm a task; reload and check persistence.
- Run `python3 -m unittest test_core test_copilot test_decisions -v` for the 24 local/mocked tests.
- Record or host only a verified working session. Public hosting needs access control, server-side secrets, rate/cost limits and durable storage. No hosting performed; live Gemini and full browser test blocked by environment.
