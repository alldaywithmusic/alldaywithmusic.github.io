---
title: "Fault & Channel Orientation Analyzer"
layout: single
collection: portfolio
excerpt: >
  <strong>Python Geological Data Analysis App</strong><br/>
  <em>An interactive Streamlit application for analyzing fault and palaeo-channel orientations using Rose Diagrams and Monte Carlo Rayleigh Tests.</em><br/>
  <img src='/images/fault-channel-analyzer.png'>
---

## Fault & Channel Orientation Analyzer

*An interactive geological data analysis application developed using Python and Streamlit to visualize and statistically analyze fault and palaeo-channel orientations.*

![Fault & Channel Orientation Analyzer](/images/fault-channel-analyzer.png)

### Project Overview

Fault & Channel Orientation Analyzer is an interactive web application developed using Python and Streamlit.

The application is designed to analyze geological orientation data, particularly fault strikes and palaeo-channel orientations, through circular statistical methods.

It generates Rose Diagrams to visualize orientation distributions and performs Monte Carlo Rayleigh Tests to evaluate whether the data exhibit a statistically significant preferred orientation.

### Key Features

- **Rose Diagram Visualization:** Generate polar histograms to visualize fault and channel orientation distributions.
- **Monte Carlo Rayleigh Test:** Evaluate whether geological orientations significantly deviate from a uniform distribution.
- **Axial and Directional Data:** Support both 0-180 degree axial and 0-360 degree directional measurements.
- **Interactive Settings:** Adjust bin size, simulation count, significance level, and random seed.
- **Flexible Data Input:** Enter orientation measurements manually or upload CSV datasets.
- **Statistical Results:** Calculate mean orientation, mean resultant length (R), Rayleigh statistic (Z), and Monte Carlo p-values.
- **Data Export:** Download Rose Diagrams as PNG images and statistical results as CSV files.

### Technologies Used

- **Programming Language:** Python
- **Web Application Framework:** Streamlit
- **Data Analysis:** NumPy and Pandas
- **Data Visualization:** Matplotlib
- **Statistical Method:** Monte Carlo Rayleigh Test

### Python Code

The following code demonstrates the circular statistical analysis implemented in the application.

```python
import numpy as np

def statistics(values, axial, reps=20000, seed=42):
    a = np.asarray(values, dtype=float)
    a = a[np.isfinite(a)]

    if len(a) < 3:
        raise ValueError(
            "At least 3 valid orientations are required"
        )

    period = 180 if axial else 360
    a = a % period

    t = np.deg2rad(a * (2 if axial else 1))

    x = np.cos(t).mean()
    y = np.sin(t).mean()

    R = float(np.hypot(x, y))

    mean = float(
        (np.rad2deg(np.arctan2(y, x)) % 360)
        / (2 if axial else 1)
    )

    rng = np.random.default_rng(seed)
    exceed = 0

    for start in range(0, reps, 1000):
        k = min(1000, reps - start)
        u = rng.uniform(
            0, 2 * np.pi, size=(k, len(a))
        )
        simulated = np.hypot(
            np.cos(u).sum(axis=1),
            np.sin(u).sum(axis=1)
        ) / len(a)

        exceed += int(
            np.sum(simulated >= R - 1e-12)
        )

    return {
        "n": len(a),
        "mean": mean,
        "R": R,
        "Z": len(a) * R**2,
        "p": (exceed + 1) / (reps + 1)
    }
```

### Statistical Interpretation

The application uses the Rayleigh Test to evaluate whether geological orientation measurements exhibit a preferred direction.

- **Null Hypothesis (H0):** Orientations are uniformly distributed.
- **Alternative Hypothesis (H1):** Orientations exhibit a preferred direction.
- **Significance Level:** Typically alpha = 0.05.

A p-value below 0.05 indicates statistically significant evidence against uniformity.

However, a significant preferred orientation does not necessarily establish a structural relationship between faults and channels. Additional geological and spatial evidence is required.

### How to Run the Application

Install the required Python libraries:

```bash
pip install -r requirements.txt
```

Launch the Streamlit application:

```bash
streamlit run app.py
```

The application will open in a web browser, usually at http://localhost:8501.

### Source Code

The complete project includes the Streamlit application, sample orientation data, dependencies, and installation instructions.


### Full Source Code

[View Python Application Code](https://github.com/alldaywithmusic/alldaywithmusic.github.io/blob/master/_portfolio/app.py)

[View Sample Dataset](https://github.com/alldaywithmusic/alldaywithmusic.github.io/blob/master/_portfolio/example_orientations.csv)

