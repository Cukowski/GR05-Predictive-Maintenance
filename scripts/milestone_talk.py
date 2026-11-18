"""Spoken route for the 19 November 2026 GR05 milestone."""

from datetime import datetime, timedelta

SELÇUK = "Selçuk Ata Aksoy"
DENZEL = "Denzel Gregory Pragassa"
CREATORS = f"{SELÇUK} and {DENZEL}"
START = datetime(2026, 11, 19, 12, 23)
SPEAKER_SECONDS = 7 * 60
QUESTION_SECONDS = 4 * 60


def clock_at(elapsed_seconds):
    return (START + timedelta(seconds=elapsed_seconds)).strftime("%H:%M:%S")


def duration_label(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def live_slides(insights, total_readings, total_flights, flight_panels):
    """The time budget includes speaking, slide changes and the handoff."""
    return [
        dict(
            category="Introduction", title="Estimating engine life after each flight",
            seconds=45, dark=True, source="course",
            bullets=[
                "GR05 · Predictive maintenance · Industrial Analytics",
                "Can flight data improve estimates of remaining engine life?",
                "19 November 2026 · Selçuk Ata Aksoy and Denzel Gregory Pragassa",
            ],
            notes="""Good afternoon. We are Selçuk Ata Aksoy and Denzel Gregory Pragassa, and our project is about predictive maintenance for aircraft engines. We ask whether the operating conditions and sensor readings available at the end of a flight can help estimate how many flight cycles an engine has left. We call that number remaining useful life, or RUL. We will show the maintenance problem, our evidence, and how we plan to compare two regression methods.""",
        ),
        dict(
            category="Theory", title="From condition monitoring to prognosis",
            seconds=65, source="dataset",
            bullets=[
                "Reactive maintenance responds after a fault",
                "Preventive maintenance follows a planned interval",
                "Predictive maintenance estimates future needs from condition history",
                "Example label  ·  Final cycle 100 − current cycle 30 = 70 cycles left",
            ],
            notes="""Reactive maintenance responds after a fault occurs. Preventive maintenance acts at a planned interval. Predictive maintenance uses information about the asset and its history to estimate when attention may be needed. Diagnosis asks about present condition. Prognosis, our focus, asks what may happen in the future.

Here, the target is a number. In the example on the slide, an engine reaches simulated end of life on cycle one hundred. At cycle thirty the recorded answer is seventy remaining cycles. We can calculate that answer when we have the complete historical record. During a future prediction, the final cycle would be unknown. The model would only see information available through the completed flight.""",
        ),
        dict(
            category="Business case", title="Forecast errors affect maintenance planning",
            seconds=60, source="business",
            bullets=[
                "Planners need lead time to schedule maintenance",
                "Reliability engineers check errors and operating conditions",
                "Overestimates can delay action. Underestimates can prompt early work.",
                "Success is assessed against a simple baseline, in flight cycles.",
            ],
            notes="""A maintenance planner needs enough lead time to schedule an intervention. A reliability engineer also needs to know where the forecast is unreliable. If a forecast gives an engine too many cycles, someone might delay a check. If it gives too few, the team might schedule work earlier than needed and lose useful operating time.

Our first success criterion is a fair comparison with a simple reference forecast, using errors measured in flight cycles. We will also look at individual engines and at how often the model is too optimistic. The dataset gives us simulated lifetimes and measurements. The impact on maintenance costs and downtime remains a business hypothesis.""",
        ),
        dict(
            category="Project plan", title="What we have delivered for the milestone",
            seconds=45, source="course", figure="presentations/milestone/assets/roadmap.png",
            bullets=[
                "Tasks 1–2 · Scope, business case and data inventory",
                "Tasks 3–4 · Data audit and versioned flight data",
                "Task 5 · Descriptive report, notebook and dashboard",
                "19 Nov milestone → 21 Jan final presentation",
            ],
            notes="""The roadmap shows how the work reached this milestone. We first defined the project and its business case. Then we inspected the data, built and checked the preparation pipeline, and explored the resulting flight summaries. The deliverables include the reports, three executed notebooks, the versioned prepared data and the descriptive dashboard. Together they let someone trace a finding back to its input. After the milestone we will fit and evaluate the models, and the final presentation is scheduled for the twenty-first of January.""",
        ),
        dict(
            category="Data source", title="Two N-CMAPSS subsets, many readings per flight",
            seconds=65, source="dataset",
            links=[("Open the Kaggle dataset", "https://www.kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation"),
                   ("Read the 2021 dataset paper", "https://doi.org/10.3390/data6010005")],
            bullets=[
                "DS01 and DS02 · Two HDF5 files from the Kaggle redistribution",
                f"{total_readings:,} ordered readings → {total_flights:,} completed flights",
                "19 dataset-scoped engine histories",
                "Real flight profiles drive simulated engine degradation and responses",
            ],
            notes="""We use two subsets of NASA N-CMAPSS, called DS zero one and DS zero two. The links on the slide go to the download and the scientific description. Real flight profiles drive simulated deterioration and sensor responses, with known end points.

One raw reading is a snapshot within a flight. A flight can have thousands of snapshots, and one engine history contains many flights. Across both files we found about fourteen point two million readings, which represent one thousand five hundred forty-two flights and nineteen dataset-scoped histories. The same numeric engine ID can appear in both files. We keep the source in the identity and handle possible related histories carefully when splitting the data.""",
        ),
        dict(
            category="Data understanding", title="Understanding the columns and checking quality",
            seconds=75, source="task3", figure="presentations/milestone/assets/task3-2.png",
            bullets=[
                "47 fields include conditions, sensors, simulator fields, metadata and RUL",
                "Unit ID is a label. RUL is a count in flight cycles.",
                "Full scan found zero NaN and infinite values",
                "Repeated flight keys are expected within a flight",
            ],
            notes="""This plot shows operating conditions over one flight. Altitude, speed and throttle change through the mission, so we expect engine measurements to move even over one flight. Of the forty-seven stored fields, operating conditions and physical sensors can supply inputs. Unit ID identifies a history even though it is stored as a number. Flight class is ordered, temperature is a continuous physical quantity, and RUL counts remaining flights. Simulator-only health and the target stay outside the inputs.

We checked array alignment, expected field formats, missing and infinite values, and the consistency of the RUL countdown. The full numeric scan found zero NaNs and infinities. Repeating an engine and flight key is normal because several readings belong to that flight. Duplicate checks covered adjacent records and a sample. We can verify the data structure and labels from these files, while physical accuracy would require an external reference.""",
        ),
        dict(
            category="Algorithms", title="Linear regression gives an interpretable first model",
            seconds=65, source="linear",
            equation="Predicted RUL = intercept + weighted feature values",
            bullets=[
                "Fit coefficients to training flight summaries",
                "Use temperature, operating conditions and other available inputs",
                "Compare with a constant training-set prediction",
                "Check coefficient stability and implausible predictions",
            ],
            notes="""My proposed algorithm is linear regression. It predicts remaining flight cycles by adding an intercept to a weighted sum of features. During training, the model estimates those weights by minimizing squared errors. For example, it can combine a temperature summary with altitude and throttle, so the prediction can account for several measurements at once.

We can inspect the fitted coefficients. Strongly related features can make individual coefficients unstable, and a linear relationship may be too simple. I will start from the smaller feature set and compare it with a constant prediction learned from the training data. We have prepared the inputs and have model fitting ahead of us. Denzel will explain how we built those inputs and what the descriptive results suggest.""",
        ),
        dict(
            category="Data preparation", title="A prepared row describes one completed flight",
            seconds=65, source="task4",
            panels=flight_panels,
            bullets=[
                "Convert physical units, then summarize 17 channels",
                "Use current and earlier flights for trailing means and differences",
                "Fit later models on X. Keep historical RUL in y.",
            ],
            notes="""Thanks, Selçuk. This example shows the first flight for unit one in DS zero one. The raw file contains almost forty-five hundred readings for that flight. In the prepared row, you can see the same mean temperature converted from Rankine to Kelvin, and the historical label of ninety-nine cycles. We summarize seventeen physical channels and calculate trailing averages and changes from the previous flight.

A previous-flight change is undefined for the first observed flight. That accounts for fifty-seven expected gaps. The model-ready exports store inputs, labels and row identities separately. Both raw and prepared versions are available locally, and the manifest records their hashes.""",
        ),
        dict(
            category="Data preparation", title="Keep related engine histories together",
            seconds=60, source="task4", figure="presentations/milestone/assets/task4-0.png",
            bullets=[
                "574 training · 343 validation · 543 provided test flights",
                "82 DS02 flights held aside because of the shared ID 10",
                "Fit imputation, encoding and scaling on training only",
                "20-column starting set and 50-column candidate set",
            ],
            notes="""Flights from a given engine are related. If we split individual flights at random, the model could see earlier and later examples from the same history on both sides. We group histories and retain the supplied test partition. Unit ten in DS zero two shares an ID with a test history in DS zero one, so we set aside its eighty-two flights. The matching ID flags a possible link between histories.

After defining the split, we learned the imputation and scaling parameters on training flights. Dataset membership is encoded as indicators. We have five hundred seventy-four training flights, three hundred forty-three validation flights, and five hundred forty-three test flights. The first model can start with the twenty-column feature set.""",
        ),
        dict(
            category="Descriptive analysis", title="T48 and remaining life move in opposite directions",
            seconds=60, source="task5", figure="presentations/milestone/assets/t48-correlations.png",
            bullets=[
                "574 training flights across seven source histories",
                "T48 is the high-pressure turbine outlet temperature",
                f"Pearson r ranges from {insights['t48_r_min']:.3f} to {insights['t48_r_max']:.3f}",
                "Each dot summarizes one history",
            ],
            notes="""For the descriptive analysis, we asked whether turbine outlet temperature changes with remaining life. T forty-eight is the total temperature at the high-pressure turbine outlet. Each dot in the chart is the correlation between flight-mean temperature and RUL within a source history. All seven dots are negative, from about minus zero point five four to minus zero point three.

On these histories, higher temperature tends to accompany fewer remaining cycles. The strength varies, and the association with core speed changes sign between histories. We have seven source histories in the training data, but only six conservative engine groups. That makes this a useful pattern to investigate within a small sample.""",
        ),
        dict(
            category="Descriptive analysis", title="Late-life flights show higher median T48",
            seconds=65, source="task5", figure="presentations/milestone/assets/t48-stage-contrast.png",
            bullets=[
                "Historical RUL groups · Early >50, middle 21–50, late 0–20 cycles",
                f"Median paired late-minus-early temperature difference · +{insights['late_minus_early_T48_K_median']:.2f} K",
                "Altitude, Mach and throttle also differ across stages",
                "Next question · Does temperature help on held-out engines?",
            ],
            notes="""We also grouped the historical flights by remaining life. Early flights have more than fifty cycles left, middle flights have twenty-one to fifty, and late flights have up to twenty. For each history we compared its median late-flight temperature with its median early-flight temperature. Every paired difference is positive, and the median difference is thirteen point six two Kelvin.

Temperature could help planning if it adds information beyond operating conditions. But altitude, Mach and throttle also vary across these groups, and a whole-flight mean mixes phases. That gives us a specific next test: check whether temperature helps on an engine the model has not seen. The stage categories use historical true RUL and stay outside the feature set.""",
        ),
        dict(
            category="Algorithms", title="Random forest can model interactions",
            seconds=65, source="forest",
            equation="Tree forecasts → average → one RUL estimate",
            bullets=[
                "Trees learn rule-based groups from training examples",
                "Randomized trees can capture nonlinear patterns",
                "Temperature may matter differently across operating conditions",
                "Limit tree depth and leaf size using development groups",
            ],
            notes="""My proposed algorithm is random forest regression. A tree learns rules that group examples by features such as throttle and temperature. Each tree predicts a numerical remaining life, and the forest averages the trees' predictions.

The reason to try a forest is that the effect of temperature may change with operating conditions. The forest can represent those interactions, while our first linear model uses additive terms. We will keep the search modest and compare a small set of depth and leaf-size settings. With few engine groups, an overly flexible model could learn the histories or the source collection too closely. We will judge that on separated development histories using the same split and metrics as the linear model.""",
        ),
        dict(
            category="Algorithms", title="Judge both models on the same engine groups",
            seconds=60, source="metrics",
            bullets=[
                "References · Constant predictions from training RUL",
                "MAE gives typical absolute error in cycles",
                "RMSE gives more weight to large errors",
                "Report errors per engine and count optimistic predictions",
            ],
            notes="""Both models will face the same comparison. A constant from the training labels is our reference. We can use the training median for an absolute-error reference and the mean for a squared-error reference. We will measure mean absolute error in cycles, and root mean squared error to give larger errors more weight.

We will also report errors by engine and examine the cases where predicted life exceeds the historical label. Overall scores can hide large errors on individual engines. Development engine groups will guide model choices, with preprocessing refitted inside each fold if we cross-validate. The supplied test set is reserved for the final model evaluation. The results today are descriptive measurements.""",
        ),
        dict(
            category="Next steps", title="From descriptive findings to model evaluation",
            seconds=45, dark=True, source="course",
            bullets=[
                "Late November · Establish constant baselines and fit both models",
                "December · Compare development groups and inspect errors",
                "January · Final evaluation and business interpretation",
                "21 January 2027 · Final presentation",
            ],
            notes="""In late November we plan to fit the two regressors and their constant references. In December we will compare them on development groups and look at errors by engine and operating conditions. In January we will document the final evaluation and explain what the results could mean for maintenance planning. Our final presentation is scheduled for the twenty-first of January.

The temperature pattern gives us a concrete feature to test on new histories. Thank you. We are ready for your questions.""",
        ),
    ]


QUESTIONS = [
    ("Selçuk", "Why is the dataset suitable for predictive maintenance?",
     "It supplies simulated end-of-life labels and realistic flight profiles. That makes it useful for comparing methods under a known setup. Operational use would require independent field validation."),
    ("Denzel", "Why set aside the 82 flights?",
     "They are the DS02 development history with unit ID 10. DS01 uses the same ID in supplied test. We excluded the development history to avoid possible cross-split overlap while retaining those rows and their metadata."),
    ("Denzel", "Does the T48 pattern prove wear or tell us when to maintain an engine?",
     "It identifies an association in seven source histories. Mission conditions also vary, so the signal is a candidate to test alongside operating context. An intervention policy requires additional evidence."),
    ("Selçuk", "Where are the accuracy and savings figures?",
     "This milestone reports data understanding, preparation and descriptive findings. Accuracy comes from the upcoming grouped model evaluation. The dataset provides no actual cost or downtime outcomes to estimate savings from."),
    ("Selçuk", "Why a flight summary instead of every sensor reading?",
     "The prediction point is flight end, and one summary gives each completed flight a row. This simplifies the first model and sacrifices some within-flight detail. The original readings remain available for phase-specific analysis later."),
    ("Denzel", "Why compare linear regression with random forest?",
     "Linear regression gives an interpretable additive comparison. A forest can capture nonlinear interactions. The shared constant references and group-aware validation help us judge whether the extra flexibility earns its place."),
]
