# Four-minute demonstration
1. **Problem (30 seconds).** Two students have the same exam tomorrow. Would five hours of study be worth the extra stress for both? Introduce the four decisions.
2. **Inference (60 seconds).** Open network.png. Trace D1 → M1 → Pass. A hard concept starts at 32% mastery. One wrong answer lowers the estimate to 10.5%. Explain how the exact inference engine averages over eight possible mastery configurations for each action.
3. **Decision (50 seconds).** Show the worked example in the report. Five hours raises pass probability further than two, but wins by less than one utility point after strain and effort. A small change in the assumed cost of stress can reverse the decision.
4. **Run the cases (50 seconds).** Run python demo.py. Compare Struggling with Overloaded, then Control easy with One harder. Identify the single changed input in each comparison.
5. **Calendar (40 seconds).** Run python planner.py examples/checkins.json --days 4. Show the first reservation after the busy period, the dated check-in, and the exam-day result. The demo uses a mock calendar. Google mode checks availability and asks before inserting.
6. **Close (10 seconds).** The model optimizes one day under stated assumptions. Real outcome data would be needed to calibrate the probabilities and stress weights.
