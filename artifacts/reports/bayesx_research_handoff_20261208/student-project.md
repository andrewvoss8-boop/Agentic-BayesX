# How much of a vibrating beam can you see from one dot?

Imagine a camera aimed at a ruler sticking over the edge of a desk. You can see the tip bounce. A piece of paper covers the middle of the screen. **When the tip rises 8 mm, how far does a dot halfway along the ruler rise?** Draw the ruler before you guess. A second person can reasonably draw a different curve through the very same tip.

Engineers face a version of this problem when they test a spacecraft. They can put sensors in a few places. They still need predictions about the bracket holding an instrument somewhere else. The ruler makes it possible to uncover the answer.

**Your fair question.** If you could see just one more dot, where would you put it to improve your prediction at a *different*, hidden dot? The halfway puzzle is practice. In the experiment you pick a measurement, make a prediction on a fresh release, and uncover the answer. The spacecraft team faces the same choice when deciding where to put its next accelerometer.

[Watch the three-minute film with narration and captions](student-video/where-would-you-put-the-sensor.mp4)

## Your first meeting with Mr. Voss

Try the 8 mm puzzle together. Draw your guess first, then uncover both predictions in [The hidden dot](hidden-dot.html). Then pick one thing you want to try next. Would you like to **build** a setup that reveals the hidden motion, **code** something that tracks dots in a video, or **figure out** what second measurement would settle a disagreement? What have you built, played, or watched that made you curious about vibration? How much time fits into a normal school week? Your answer should change the project.

| If this sounds like you | A first task you could own |
|---|---|
| “Hand me the equipment.” | Sketch a desk setup. Decide how a second person could put the clamp and camera back in the same places tomorrow. |
| “Give me a puzzle.” | Draw two plausible curves through a fixed end and a moving tip. Put a second dot where your curves disagree most. Explain your choice. |
| “I'd rather program.” | Generate three frames of a moving dot with known pixel coordinates. Write a tracker and compare its answer with the coordinates you put in. |

If the flight hardware is what draws you in, ask Mr. Voss to show you one NASA ShockSat prediction and the corresponding measurement. Point to one place where the curves agree and one where they disagree. Then return to the beam, where you get to choose the next measurement.

## Three ideas you can use immediately

- **Frequency** tells you how often something repeats. If four complete cycles take 0.40 seconds of real recording time, the frequency is 10 cycles per second, or 10 Hz. A dot halfway down the ruler can repeat at the same rate as the tip while moving a much smaller distance.
- **A mode shape** describes how different places move relative to one another in a particular pattern of vibration. A finite element model (FEM) joins many small elements and uses their mass, stiffness, and connections to predict patterns like these. A real release can excite several patterns at once.
- **Updating** means revising a model using measurements. In Bayesian updating, you give more weight to explanations that predicted what you measured, allowing for measurement error. If two explanations predict exactly the same tip motion with the same distribution of measurement error, the tip reading alone cannot change their relative odds. Another camera dot might.

## A fair-sized experiment to discuss

Choose one target dot to stay hidden for every trial. A position three quarters of the way along the beam is one option. Choose a different position for an extra visible dot. A third mark at the tip is visible in both comparisons. If you want to compare candidate sensor locations, mark each candidate and show only one extra dot at a time.

1. Use the tip-only crop of a fresh release. Write down your prediction for the hidden dot at the first upward tip peak.
2. For that very same frame, uncover the extra measurement. Write a second prediction for the same hidden dot, using a rule you chose on practice footage.
3. Reveal the target. Compare both errors against the same measured answer, in millimetres. Repeat on fresh releases. Track how often and by how much the extra dot helped. If you try several sensor positions, use identical trials and the same target.

**One update you can try on paper.** Start with two plausible shapes and average their predictions. Once an extra dot is visible, give more weight to the shape that came closer there. In the film's invented example, an 8 mm tip puts the halfway dot at either 4 or 2.5 mm. A simulated reading of 3 mm favours the latter. The target is a third dot. It stays covered until both predictions are written down. You can also devise a simpler rule, such as choosing whichever shape came closer at the extra dot. Decide how to handle ties before the test.

**A worked example with invented numbers.** A straight line from the clamp to the tip puts the halfway dot at 4 mm when the tip rises 8 mm. A thin, uniform, rigidly clamped beam bent slowly by a force at its tip gives a different estimate. If the dot is a fraction *u* of the way along the free length, its displacement is a fraction *u*²(3 − *u*)/2 of the tip displacement. At the halfway mark this gives 0.3125 of the tip displacement, or 2.5 mm. Both guesses reproduce the tip exactly. The straight line is a simple measuring rule. A rigid clamp also fixes the beam’s slope there, which the curved model captures. The second shape describes a static load. Testing how well it travels with a freely vibrating beam is a measurement you can actually make. [MIT beam mechanics notes, p. 9](https://ocw.mit.edu/courses/2-002-mechanics-and-materials-ii-spring-2004/bc25a56b5a91ad29ca5c7419616686f7_lec2.pdf#page=9)

| One sitting | Something worth trying | What to bring back |
|---|---|---|
| 15 minutes | Do the pencil puzzle at two different points. Decide where a single measurement would help most. | A sketch with your prediction written on it. |
| 30–45 minutes, after the project paperwork | Mark a flexible strip with small ink dots. Clamp one end, put a scale in the same plane, and film a gentle release from the side with a stationary phone. Count frames in a cycle using the capture rate. | A practice clip where each cycle spans several clear frames, the clamp stays still, and a dot moves several pixels. Adjust lighting, camera distance, or free length if you cannot see it. |
| 30 minutes | Compare a resting frame with the first upward tip peak after release. Measure both dots in those same frames, using a clearly labeled practice recording. Click each dot again to see how much your reading moves. | A labeled image, two displacements in mm, and an estimate of reading error. Manual frame stepping works. [Tracker video analysis](https://opensourcephysics.github.io/tracker-website/) |
| 30 minutes | Choose the two rules you want to test. Set the target dot, frame-selection rule, and error measure. Try the arithmetic yourself once. | A dated decision in your notebook. One possible score is the absolute difference in mm between predicted and observed hidden displacement. |
| Two lab periods | Make a new set of releases. Keep free length, viewing angle, and starting bend reproducible. Have Mr. Voss reveal each new recording in three stages: tip, extra dot, then target. Save a prediction before each reveal. | One row per release with the predicted and observed displacements from the same instant. Several frames from one release count as measurements of one trial. |
| 45 minutes | Plot each rule's error for each release side by side. Show the scale of your reading error. Pick a trial where the result surprised you and inspect the video. | A graph you can explain using your own measurements. If the difference is too small to resolve, show how small it is compared with your reading uncertainty. |

A manageable first target is two practice releases, followed by six to ten fresh releases across two clamp setups made on different days. Report each day's results separately. These repeats tell you how much to trust a result for **this beam**. If there is enough time to test a second clamp condition, record the prediction rule before changing the clamp. Results from one setup may travel poorly to the next.

**Where to stop.** One blind comparison with repeatable measurements can carry a fair project. If filming proves impractical, an alternative is a student-built simulation with a known hidden motion, adjustable pixel noise, and a comparison of two sensor locations. A simulation can answer a question about that model. A claim about physical beams needs measurements. Decide on the project and any paperwork changes with Mr. Voss while there is still time.

A beam release gives the motion after you let go. On ShockSat, a frequency response function (FRF) relates a measured response to a measured applied force at each frequency. Your video lets you measure how much a reading at one point tells you about motion at another.

## For Andrew

Treat the first meeting as a chance for him to decline this particular experiment or change it. Ask him to bring back one thing he chose, one thing that confused him, and one question he wants answered. His explanation of *why he picked that dot* will tell you more about fit than a vocabulary quiz.

| Working dates | Mentor checkpoint |
|---|---|
| December | Do the paper puzzle. Agree on available time and whether the project centers on making, measuring, or computing. Check school and regional deadlines. The student reads his sources and writes his own research plan. Review applicable forms and signatures before project experiments. |
| First two working weeks in January | A practice clip or toy model with known coordinates. Can he recover a distance and a frequency without help? If the physical signal is too small, simplify the setup now. |
| Next two weeks | He chooses and justifies an observable, baseline, scoring rule, and what stays hidden. Keep the final target labels with the mentor. |
| First half of February | Complete the fresh trials, freeze predictions, reveal measurements, and graph the paired errors. Preserve original clips and dated notebook entries. |
| Second half of February | Leave room for school deadlines. He makes the board and rehearses the question “What did you learn only because you hid the second dot?” |

As of December 6, 2026, the organizer's public home and registration pages identify **March 9–10, 2026** and a **March 3, 2026** entry deadline. Both refer to last year's fair. The 2027 Chattanooga event and registration dates are unconfirmed here. The local registration contact is **chattsciencefair@gmail.com**. The organizer identifies ISEF rules for the high-school division. [Chattanooga fair](https://sites.google.com/view/chattanooga-science-fair-2018/home) · [Local registration](https://sites.google.com/view/chattanooga-science-fair-2018/registration)

The 2027 rules cover student authorship, the pre-experiment research plan, forms 1, 1A, 1B, and disclosure of support on form 2A. The student writes his own research plan, abstract, and poster and prepares his own citations. Log any permitted AI use and mentoring. This guide is for instruction and discussion. Andrew can demonstrate a measurement on practice footage, supervise the setup, and conceal target readings. The student's fair entry rests on his question, decisions, data, analysis, and interpretation. [Society for Science rules for all projects](https://www.societyforscience.org/isef/international-rules/rules-for-all-projects/) · [2027 forms and AI guidance](https://www.societyforscience.org/isef/international-rules/)

**One picture from the spacecraft.** Open the [NASA ShockSat example](tier4-result/representative-nasa-curve.png) together. Look at the bottom panel. The black line is what engineers measured at one sensor as the forcing frequency changed. The red line is what their model predicted. Find one peak the model placed well, then a frequency where you would want an actual measurement before trusting the model. This curve was picked because its typical amplitude error is near the middle of the 262 comparisons.
