#!/usr/bin/env python3
# -----------------------------------------------------------------------------
# Module Type: executable script
# Author: Alexander Ricciardi (Omega.py)
# Created: 2026-12-01
# -----------------------------------------------------------------------------
# Course: CSC525 - Principles of Machine Learning
# Professor: Dr. Isaac Gang
# Term: Winter A (26WA) - 2026
# Assignment: Critical Thinking Module 3 - Option #2
#             Simple Polynomial Regression in Python
# -----------------------------------------------------------------------------
# The Program:
# Read the paired experience and salary values from data/Salary_Data.csv
# Compare linear, quadratic, cubic, and quartic models on the same five folds
# Explain the prediction, Ordinary Least Squares (OLS), and Mean Absolute Error (MAE) equations
# Fit all four models on the full data, print salary estimates, and save four graphs
# Use the banner, colors, and explanatory layout from the Module 2 program
# -----------------------------------------------------------------------------
# Requirements:
# - Python 3.12.13
# - NumPy 2.5.5 and scikit-learn 1.9.1 
# - Seaborn and Matplotlib 
#
# Run from this folder:
#    python Module3_CTA_Option2.py
# Or use the shared course environment:
#    python Module3_CTA_Option2.py
#
# Dependencies:
# - csv, math, os, sys, pathlib, and typing from the Python standard library
# - numpy 2.5.5 (numpy and numpy.typing)
# - scikit-learn 1.9.1 (linear_model, metrics, model_selection, pipeline, and preprocessing)
# - seaborn and matplotlib (for the four regression graphs)
#
# Contents Overview:
# - load_salary_data()
#   - Read a feature column of experience and a target array of observed salaries
# - evaluate_salary_models()
#   - Compare the Mean Absolute Error (MAE) of all four models on the same test folds
# - fit_salary_models()
#   - Build and evaluate all four models, then train them on all observations
# - save_salary_graphs()
#   - Plot the observed salaries and fitted line or curve for each model
# - style_text()
#   - Apply the Module 2 terminal colors when the destination supports them
# - fitted_equation()
#   - Read the fitted coefficients and write the equation or substitute an example
# - analyze_results()
#   - Summarize the measured comparison in three sentences
# - print_salary_results()
#   - Explain the equations, show the predictions, list the graphs, and analyze the results
# - main()
#   - Load the CSV, fit the model, and display the results
# -----------------------------------------------------------------------------

"""Estimate salary from years of experience with polynomial regression.

Compare four polynomial degrees using five-fold cross-validation. Each test
prediction comes from a model that did not train on that observation. Fit all
four models on the full dataset for the example predictions and graphs.
"""

# __________________________________________
# IMPORTS
# ==========================================

import csv  # For reading Comma-Separated Values (CSV) files
import math  # For rejecting infinite or undefined numeric values
import os  # For checking terminal color settings
import sys  # For terminal streams and the program's exit status
from pathlib import Path  # For finding the data folder beside the script
from typing import TextIO  # For text stream type hints

import numpy as np  # For arrays of experience values, salaries, and example inputs
from numpy.typing import NDArray  # For NumPy array type hints
from sklearn.linear_model import LinearRegression  # For fitting the salary coefficients
from sklearn.metrics import mean_absolute_error  # For the Mean Absolute Error (MAE)
from sklearn.model_selection import KFold, cross_val_predict  # For held-out predictions
from sklearn.pipeline import Pipeline, make_pipeline  # For keeping model steps together
from sklearn.preprocessing import PolynomialFeatures  # For creating powers of experience
import matplotlib

# Use a non-interactive backend so the program saves images without opening windows.
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # For saving the figures
import seaborn as sns  # For plotting observations and fitted curves
from matplotlib.ticker import StrMethodFormatter  # For readable salary labels

# __________________________________________
# GLOBAL CONSTANTS
# ==========================================

# Find the CSV beside the assignment script from either run directory
DATA_PATH = Path(__file__).resolve().parent / "data" / "Salary_Data.csv"

# Read the feature and its observed target by their CSV header names
EXPERIENCE_COLUMN = "YearsExperience"
SALARY_COLUMN = "Salary"

# Compare four degrees, from a straight line to a fourth-degree curve.
MODEL_NAMES = {1: "Linear", 2: "Quadratic", 3: "Cubic", 4: "Quartic"}
POLYNOMIAL_DEGREES = tuple(MODEL_NAMES)
IMAGE_DIR = Path(__file__).resolve().parent / "images"

# Shuffle with a fixed seed so all four models can be compared on the same rows again
EVALUATION_FOLDS = 5
EVALUATION_SEED = 2026

# Use fixed examples within the range of the supplied experience data
DEMONSTRATION_YEARS = (2.0, 5.0, 9.0)

# Reset the color after each message so the next message starts with the default style
TEXT_RESET = "\033[0m"
# Use the same heading, explanation, result, and error colors as the Module 2 program
TEXT_STYLES = {
    "heading": "\033[1;38;5;191m",
    "rule": "\033[38;5;191m",
    "info": "\033[36m",
    "success": "\033[1;92m",
    "error": "\033[1;91m",
}

# __________________________________________
# DATA INPUT AND VALIDATION
# ==========================================


# --- load_salary_data()
def load_salary_data(data_path: Path) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Read years of experience and the corresponding salaries in CSV row order.

    Args:
        data_path: Location of the supplied salary CSV.

    Returns:
        An experience array shaped (observations, 1) and a salary array shaped
        (observations,). Salary values use the units of the CSV.

    Raises:
        OSError: If the file cannot be opened or read.
        csv.Error: If the CSV reader finds malformed data.
        ValueError: If the CSV has missing columns, invalid numbers, or no observations.
    """
    # __________________________________________
    # READ AND CHECK THE CSV
    # ==========================================
    # Keep one salary for each experience value so the feature and target stay paired
    experience_years = []
    salaries = []
    # Let the CSV reader handle newlines and accept a UTF-8 byte order mark
    with data_path.open(encoding="utf-8-sig", newline="") as csv_file:
        # Read each value by its column name and report malformed CSV quoting
        reader = csv.DictReader(csv_file, strict=True)
        columns = reader.fieldnames or []
        # Require one column for each value so duplicate headers cannot overwrite data
        if columns.count(EXPERIENCE_COLUMN) != 1 or columns.count(SALARY_COLUMN) != 1:
            raise ValueError(
                f"The CSV needs one {EXPERIENCE_COLUMN} and one {SALARY_COLUMN} column.",
            )

        # Two employees can have the same experience but different salaries. Keep both rows.
        for row in reader:
            # Convert the text to numbers. Keep decimal years and salary amounts as recorded.
            try:
                years = float(row[EXPERIENCE_COLUMN])
                salary = float(row[SALARY_COLUMN])
            except (TypeError, ValueError) as error:
                # Report the CSV line so a missing or nonnumeric cell can be located
                raise ValueError(
                    f"CSV line {reader.line_num} needs numeric experience and salary values.",
                ) from error

            # The model needs finite numbers, not undefined values or infinity.
            if not math.isfinite(years) or not math.isfinite(salary):
                raise ValueError(
                    f"CSV line {reader.line_num} needs finite experience and salary values.",
                )
            experience_years.append(years)
            salaries.append(salary)

    # Without any observations, the model has no feature and target pairs to fit
    if not experience_years:
        raise ValueError("The CSV needs at least one experience and salary row.")

    # __________________________________________
    # PREPARE THE FEATURE AND TARGET ARRAYS
    # ==========================================
    # Scikit-learn expects X to have one row per observation and one column per feature.
    # reshape(-1, 1) gives us a 30-by-1 input array for this dataset.
    # The target y is a separate one-dimensional array of observed salaries.
    experience = np.asarray(experience_years, dtype=np.float64).reshape(-1, 1)
    return experience, np.asarray(salaries, dtype=np.float64)
# ---


# __________________________________________
# MODEL EVALUATION
# ==========================================


# --- evaluate_salary_models()
def evaluate_salary_models(
    models: dict[int, Pipeline],
    experience_years: NDArray[np.float64],
    salaries: NDArray[np.float64],
) -> dict[int, float]:
    """Compare the Mean Absolute Error (MAE) of the four models on held-out rows.

    Args:
        models: One regression pipeline for each polynomial degree.
        experience_years: The input column containing years of experience.
        salaries: The observed salaries paired with the input rows.

    Returns:
        A dictionary of polynomial degrees and their Mean Absolute Error (MAE).
    """
    # __________________________________________
    # USE THE SAME FOLDS FOR ALL FOUR MODELS
    # ==========================================
    # Divide the 30 observations into five groups of six, called folds.
    # Train on four folds (24 observations) and test on the remaining fold (6).
    # Rotate the test fold so each observation is tested once. Use the same
    # training and test rows for every model so the comparison is fair.
    splitter = KFold(n_splits=EVALUATION_FOLDS, shuffle=True, random_state=EVALUATION_SEED)
    folds = list(splitter.split(experience_years))

    # __________________________________________
    # PREDICT EACH ROW WITHOUT TRAINING ON IT
    # ==========================================
    errors = {}
    for degree, model in models.items():
        # cross_val_predict() creates a new copy of the pipeline for each fold.
        # The test rows are not used to learn the coefficients in that round.
        # The resulting predictions are returned in the original data order.
        predictions = cross_val_predict(model, experience_years, salaries, cv=folds)

        # __________________________________________
        # MEASURE THE HELD-OUT PREDICTION ERRORS
        # ==========================================
        # Mean Absolute Error (MAE) tells us how far off the predictions are on average:
        #
        # MAE = sum(abs(y_i - y_hat_i)) / n
        #
        # y_i is the observed salary of row i, y_hat_i is its test prediction,
        # and n is the number of evaluated observations (30 in our dataset).
        # The absolute value keeps errors of +2000 and -3000 from canceling.
        # Their average absolute error is (2000 + 3000) / 2 = 2500.
        errors[degree] = float(mean_absolute_error(salaries, predictions))
    return errors
# ---


# __________________________________________
# FEATURE PREPARATION AND MODEL FITTING
# ==========================================


# --- fit_salary_models()
def fit_salary_models(
    experience_years: NDArray[np.float64],
    salaries: NDArray[np.float64],
) -> tuple[dict[int, Pipeline], dict[int, float], dict[int, float]]:
    """Compare four models, then train each one on all observations for the examples.

    Args:
        experience_years: The input column containing years of experience.
        salaries: The corresponding observed salary values.

    Returns:
        The fitted pipelines, held-out prediction errors, and full-data fitting
        errors, each indexed by polynomial degree.
    """
    # __________________________________________
    # BUILD THE FOUR REGRESSIONS
    # ==========================================
    # We square years of experience to see whether the predicted salary change
    # per additional year varies with experience. Higher powers give the model
    # more flexibility to represent changes in the shape of that relationship.
    # For 5 years of experience, degree 4 creates [5, 25, 125, 625]. These
    # are engineered features from one original input, not new employee data.
    #
    # Degree 1 (linear):    y_hat = b0 + b1*x
    # Degree 2 (quadratic): y_hat = b0 + b1*x + b2*x**2
    # Degree 3 (cubic):     y_hat = b0 + b1*x + b2*x**2 + b3*x**3
    # Degree 4 (quartic):   y_hat = b0 + b1*x + b2*x**2 + b3*x**3 + b4*x**4
    #
    # x     = years of experience
    # y_hat = predicted salary
    # b0    = intercept (the model's estimated salary when x = 0)
    # b1    = coefficient of x (slope for degree 1 only)
    # b2    = coefficient of x**2 (constant curvature for degree 2)
    # b3    = coefficient of x**3 (allows curvature to change with experience)
    # b4    = coefficient of x**4 (adds more flexibility to the curve)
    # All four equations are linear in their coefficients. This is why we can
    # use LinearRegression for all four, even when the fitted shape is curved.
    # LinearRegression learns b0, so include_bias=False avoids a column of ones.
    models = {
        degree: make_pipeline(
            PolynomialFeatures(degree=degree, include_bias=False),
            LinearRegression(),
        )
        for degree in POLYNOMIAL_DEGREES
    }
    errors = evaluate_salary_models(models, experience_years, salaries)

    # __________________________________________
    # FIT THE MODELS USED FOR THE EXAMPLES AND GRAPHS
    # ==========================================
    # Ordinary Least Squares (OLS) finds coefficients that minimize the
    # Sum of Squared Errors (SSE) on the observations used for training:
    #
    # SSE = sum((y_i - y_hat_i)**2)
    #
    # y_i is the observed salary of training row i, and y_hat_i is its fitted salary.
    # Squaring keeps errors from canceling and gives larger errors more weight.
    # If an error doubles, its squared error becomes four times larger.
    # The Sum of Squared Errors (SSE) is the fitting objective, while the
    # Mean Absolute Error (MAE) measures how well the models predict test rows.
    # Fit all the data only after evaluating the held-out predictions.
    training_sse = {}
    for degree, model in models.items():
        model.fit(experience_years, salaries)
        # These are fitting errors on all observations, not test errors.
        training_sse[degree] = float(np.sum((salaries - model.predict(experience_years)) ** 2))
    return models, errors, training_sse
# ---


# __________________________________________
# REGRESSION GRAPHS
# ==========================================


# --- save_salary_graphs()
def save_salary_graphs(
    models: dict[int, Pipeline],
    errors: dict[int, float],
    experience_years: NDArray[np.float64],
    salaries: NDArray[np.float64],
) -> list[Path]:
    """Save a separate graph of the observed salaries and fitted model for each degree."""
    # __________________________________________
    # PREPARE THE VALUES USED TO DRAW THE CURVES
    # ==========================================
    # Generate evenly spaced experience values inside the observed range.
    # We use these values to draw smooth curves without extrapolating.
    x_min, x_max = float(experience_years.min()), float(experience_years.max())
    grid = np.linspace(x_min, x_max, 400).reshape(-1, 1)
    curves = {degree: model.predict(grid) for degree, model in models.items()}

    # Use identical axis limits on all four graphs. A change in the shape
    # should come from the model, not from a change in the plotting scale.
    y_min = min(float(salaries.min()), *(float(curve.min()) for curve in curves.values()))
    y_max = max(float(salaries.max()), *(float(curve.max()) for curve in curves.values()))
    y_pad = max(1.0, (y_max - y_min) * 0.08)
    x_pad = max(0.1, (x_max - x_min) * 0.04)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    paths = []

    # __________________________________________
    # PLOT THE OBSERVATIONS AND EACH FITTED MODEL
    # ==========================================
    for degree, curve in curves.items():
        # Seaborn plots the same observed points and the predictions from the
        # fitted pipeline. It does not fit a separate model for the graph.
        fig, ax = plt.subplots(figsize=(9, 5.8))
        sns.scatterplot(x=experience_years.ravel(), y=salaries, ax=ax,
                        label="Observed salaries", s=55)
        sns.lineplot(x=grid.ravel(), y=curve, ax=ax, color="tab:orange",
                     linewidth=2.5, label="Fitted model", estimator=None)
        ax.set_title(f"{MODEL_NAMES[degree]} regression (degree {degree})\n"
                     f"Held-out Mean Absolute Error (MAE): {errors[degree]:,.2f}", pad=12)
        ax.set_xlabel("Years of experience")
        ax.set_ylabel("Salary (dataset units)")
        ax.set_xlim(x_min - x_pad, x_max + x_pad)
        ax.set_ylim(y_min - y_pad, y_max + y_pad)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.legend(loc="upper left", frameon=True)
        # Save each model as its own Portable Network Graphics (PNG) file.
        # Close the figure so repeated runs do not keep figures in memory.
        path = IMAGE_DIR / f"degree_{degree}_{MODEL_NAMES[degree].lower()}_regression.png"
        fig.tight_layout()
        fig.savefig(path, dpi=160, bbox_inches="tight")
        plt.close(fig)
        paths.append(path)
    return paths
# ---


# __________________________________________
# TERMINAL OUTPUT
# ==========================================


# --- style_text()
def style_text(message: str, style: str = "info", *, stream: TextIO | None = None) -> str:
    """Apply the named color to a message when the output stream supports it.

    Args:
        message: The terminal text to format.
        style: A color name from TEXT_STYLES, with info for regular terminal text.
        stream: The destination to check, with standard output as the default.

    Returns:
        The message with its color reset, or plain text for a non-color destination.
    """
    # Check where this message goes since stdout and stderr can be redirected separately
    output_stream = sys.stdout if stream is None else stream
    # Keep text plain when output is redirected, NO_COLOR has a value, or TERM is dumb
    if (
        not output_stream.isatty()
        or os.environ.get("NO_COLOR")
        or os.environ.get("TERM", "").lower() == "dumb"
    ):
        return message
    return f"{TEXT_STYLES[style]}{message}{TEXT_RESET}"
# ---


# --- fitted_equation()
def fitted_equation(model: Pipeline, years: float | None = None) -> str:
    """Write the fitted equation or substitute an experience value into it."""
    # The coefficients follow the feature order: x, x**2, x**3, and so on.
    # Separate the sign from each coefficient so negative terms read as subtraction.
    regression = model.named_steps["linearregression"]
    equation = f"{float(regression.intercept_):.8f}"
    for power, coefficient in enumerate(regression.coef_, start=1):
        sign = "+" if coefficient >= 0 else "-"
        term = ("x" if power == 1 else f"x**{power}") if years is None else f"{years**power:g}"
        equation += f" {sign} {abs(float(coefficient)):.8f} * {term}"
    return equation
# ---


# --- analyze_results()
def analyze_results(errors: dict[int, float], training_sse: dict[int, float], count: int) -> str:
    """Summarize the measured comparison rather than assuming degree 3 always wins."""
    best = min(errors, key=errors.get)
    # Use the values calculated during this run. The conclusion must change
    # if a different dataset or split changes the ranking.
    if best == 3 and errors[4] > errors[3] and training_sse[4] < training_sse[3]:
        return (
            f"Looking at the results, we can see that the cubic model (degree 3) had the "
            f"lowest Mean Absolute Error (MAE), {errors[3]:,.2f}, of the four models. "
            "The quartic model fit the training data slightly better, but its test error "
            "increased, which suggests that adding more complexity did not help our predictions. "
            f"However, with only {count} observations and one input feature, we cannot conclude "
            "that the cubic model will always perform better on new data."
        )
    return (
        f"Looking at the results, we can see that the {MODEL_NAMES[best].lower()} model "
        f"(degree {best}) had the lowest Mean Absolute Error (MAE), {errors[best]:,.2f}, "
        "in our five-fold comparison. "
        "Adding more polynomial terms gives the model more flexibility, but the test errors "
        "tell us whether that flexibility helps our predictions. "
        f"With only {count} observations and one input feature, we cannot conclude that "
        "the model will always perform better on new data."
    )
# ---


# --- print_salary_results()
def print_salary_results(
    experience_years: NDArray[np.float64],
    models: dict[int, Pipeline],
    errors: dict[int, float],
    training_sse: dict[int, float],
    paths: list[Path],
) -> None:
    """Explain the equations, show the predictions, list the graphs, and analyze the results."""
    from textwrap import fill  # For wrapping the analysis without changing its wording

    # __________________________________________
    # DESCRIBE THE DATA AND ITS COLUMNS
    # ==========================================
    count = len(experience_years)
    print(style_text("The salary data", "heading"))
    print(style_text("The program predicts an employee candidate's salary from years of experience."))
    print(style_text(f"Read {count} observations from data/{DATA_PATH.name}."))
    print(style_text("Each row gives us an input (experience) and its target (salary)."))
    print(style_text(f"    - {EXPERIENCE_COLUMN} (input: years of experience)"))
    print(style_text(f"    - {SALARY_COLUMN} (target: observed salary)"))
    print(style_text(f"The data cover {experience_years.min():g} to {experience_years.max():g} years of experience."))
    print(style_text("Salary values use the units recorded in the CSV."))
    print()

    # __________________________________________
    # EXPLAIN THE FOUR REGRESSION MODELS
    # ==========================================
    print(style_text("How the polynomial models work", "heading"))
    print(style_text(
        "All four models predict salary from years of experience.\n"
        "We square years of experience to see whether the predicted salary change\n"
        "per additional year varies with experience. Higher powers give the curve\n"
        "more flexibility to change shape.\n\n"
        "    Degree 1 (Linear):    y_hat = b0 + b1*x\n"
        "    Degree 2 (Quadratic): y_hat = b0 + b1*x + b2*x**2\n"
        "    Degree 3 (Cubic):     y_hat = b0 + b1*x + b2*x**2 + b3*x**3\n"
        "    Degree 4 (Quartic):   y_hat = b0 + b1*x + b2*x**2 + b3*x**3 + b4*x**4\n\n"
        "    x     = years of experience\n"
        "    y_hat = predicted salary\n"
        "    b0    = intercept (estimated salary at x = 0, outside our observed range)\n"
        "    b1    = coefficient of x (slope for the linear model)\n"
        "    b2    = coefficient of x**2 (constant curvature for the quadratic model)\n"
        "    b3    = coefficient of x**3 (allows the curvature to change)\n"
        "    b4    = coefficient of x**4 (adds more flexibility)\n\n"
        "For instance, PolynomialFeatures turns 5 years into [5, 25, 125, 625]\n"
        "for degree 4. All these features come from the same original input.\n"
        "The learning algorithm is the same for all four models because the\n"
        "equations are linear in their coefficients, even when the shape is curved."
    ))
    print()
    print(style_text("How the models learn the coefficients", "heading"))
    print(style_text(
        "All four models use Ordinary Least Squares (OLS) to minimize the\n"
        "Sum of Squared Errors (SSE) on the training observations.\n\n"
        "    SSE = sum((y_i - y_hat_i)**2)\n\n"
        "    y_i     = observed salary of training row i\n"
        "    y_hat_i = predicted salary of training row i\n"
        "    i       = index of the training observation\n\n"
        "Subtract the predicted salary from the observed salary, square each error,\n"
        "and add the squared errors over the training rows. Squaring prevents\n"
        "errors from canceling and penalizes larger errors more than smaller ones.\n"
        "For example, if an error doubles, its squared error becomes four times larger."
    ))
    print()

    # __________________________________________
    # EXPLAIN AND REPORT THE HELD-OUT ERRORS
    # ==========================================
    print(style_text("Checking the salary predictions", "heading"))
    print(style_text(
        f"We use {EVALUATION_FOLDS}-fold cross-validation to compare the four models.\n"
        f"Shuffle the {count} observations using seed {EVALUATION_SEED} and divide them into\n"
        "five groups, called folds. Train on four groups and test on the remaining group.\n"
        "Repeat the process five times, using a different test group each time.\n"
        "Each observation is predicted by a model that did not train on it.\n"
        "All four models use the same training and test groups."
    ))
    if count % EVALUATION_FOLDS == 0:
        test_count = count // EVALUATION_FOLDS
        print(style_text(f"Each round uses {count-test_count} observations for training and {test_count} for testing."))
    print()
    print(style_text(
        "We use the Mean Absolute Error (MAE) to measure how far off the test\n"
        "predictions are on average.\n\n"
        "    MAE = sum(abs(y_i - y_hat_i)) / n\n\n"
        "    y_i     = observed salary of row i\n"
        "    y_hat_i = test prediction for row i\n"
        f"    n       = number of evaluated observations ({count})\n\n"
        "Take the absolute value of each error so overestimates and underestimates\n"
        "do not cancel each other out. Divide the total by the number of observations.\n"
        "The result is in the same units as the salaries. The Sum of Squared Errors (SSE)\n"
        "is minimized to learn the coefficients; the Mean Absolute Error (MAE)\n"
        "is used here to compare the test predictions."
    ))
    print()
    # Select the model with the smallest test error, not the most polynomial terms.
    best = min(errors, key=errors.get)
    print(style_text(f"    {'Model':<23} {'Mean Absolute Error (MAE)':>25} {'Full-data SSE':>20}"))
    for degree, error in errors.items():
        label = f"{MODEL_NAMES[degree]} (degree {degree})"
        row = f"    {label:<23} {error:>25,.2f} {training_sse[degree]:>20,.2f}"
        print(style_text(row, "success" if degree == best else "info"))
    print(style_text("Full-data Sum of Squared Errors (SSE) measures fit, not test accuracy."))
    print(style_text(f"The {MODEL_NAMES[best].lower()} model had the lowest held-out prediction error."))
    print()

    # __________________________________________
    # SHOW THE FITTED EQUATIONS AND EXAMPLE PREDICTIONS
    # ==========================================
    print(style_text("Fitted equations and example salary predictions", "heading"))
    print(style_text(f"After evaluation, all four models are trained on all {count} observations."))
    print(style_text("The equations, predictions, and graphs below come from these full-data fits."))
    print()
    # Display each fitted equation, keeping the sign and precision of its coefficients.
    for degree, model in models.items():
        print(style_text(f"    {MODEL_NAMES[degree]} (degree {degree}):"))
        print(style_text(f"    y_hat = {fitted_equation(model)}"))
    print()
    # Work through the middle example using the model with the lowest test error.
    years = DEMONSTRATION_YEARS[len(DEMONSTRATION_YEARS) // 2]
    model = models[best]
    regression = model.named_steps["linearregression"]
    print(style_text(f"Worked example: {MODEL_NAMES[best].lower()} model"))
    print(style_text(f"    b0 = {float(regression.intercept_):.8f}"))
    for power, coefficient in enumerate(regression.coef_, start=1):
        print(style_text(f"    b{power} = {float(coefficient):.8f}"))
    print(style_text(f"For a candidate with {years:g} years of experience:"))
    print(style_text("    " + ", ".join(f"{'x' if p == 1 else f'x**{p}'} = {years**p:g}" for p in range(1, best+1))))
    print(style_text(f"    y_hat = {fitted_equation(model, years)}"))
    estimate = float(model.predict(np.array([[years]]))[0])
    print(style_text(f"    Predicted salary = {estimate:,.2f}", "success"))
    print(style_text("Coefficients are rounded for display. predict() uses their full precision."))
    print()
    # Pass the same 2, 5, and 9 years through each pipeline to compare their predictions.
    example_years = np.asarray(DEMONSTRATION_YEARS, dtype=np.float64).reshape(-1, 1)
    predictions = {degree: model.predict(example_years) for degree, model in models.items()}
    print(style_text(f"    {'Years':>7}" + "".join(f"{MODEL_NAMES[d]:>16}" for d in models)))
    for index, years in enumerate(DEMONSTRATION_YEARS):
        print(style_text(f"    {years:>7.1f}" + "".join(f"{predictions[d][index]:>16,.2f}" for d in models), "success"))
    print()
    print(style_text(
        "Years of experience is our only original feature. These models do not\n"
        "consider other factors that can affect salaries or track changes for one\n"
        "employee over time. Predicting outside the observed range is extrapolation,\n"
        "which extends the curve beyond the data used to train it."
    ))
    print()
    # List the four actual images before the short analysis.
    print(style_text("Regression graphs", "heading"))
    for path in paths:
        print(style_text(f"    images/{path.name}"))
    print(style_text("The graphs show the full-data fits on identical axis scales."))
    print()
    print(style_text("Analysis of the results", "heading"))
    print(style_text(fill(analyze_results(errors, training_sse, count), width=82)))
# ---


# _________________________________________________________
# MAIN FUNCTION - Interface of the program (entry point)
# =======================================================


# --- main()
def main() -> int:
    """Run the salary prediction demonstration.

    Returns:
        Zero after printing the results, or one if the supplied data cannot be used.

    Logic:
        Load the data, compare the models, fit each model on all the observations,
        save the graphs, and print the results.
    """
    # Frame the title with the same 88-column banner used by the Module 2 program
    # Bold and color come from ANSI styles; the terminal controls font family and size
    rule = style_text("=" * 88, "rule")
    heading = style_text("CSC525 Module 3 - Option 2: Simple Polynomial Regression", "heading")
    print(rule, heading, rule, sep="\n")
    print()

    # __________________________________________
    # LOAD THE SUPPLIED DATA
    # ==========================================
    try:
        experience_years, salaries = load_salary_data(DATA_PATH)
    except (OSError, csv.Error, ValueError) as error:
        # Point the reader to the required input when the file or its data cannot be read
        message = f"Could not read the salary CSV. {error}"
        print(style_text(message, "error", stream=sys.stderr), file=sys.stderr)
        message = (
            f"Use the supplied data/{DATA_PATH.name} with {EXPERIENCE_COLUMN} and "
            f"{SALARY_COLUMN} values."
        )
        print(
            style_text(message, "error", stream=sys.stderr),
            file=sys.stderr,
        )
        return 1

    # Each evaluation fold needs at least one test row.
    if len(salaries) < EVALUATION_FOLDS:
        message = f"The {EVALUATION_FOLDS}-fold comparison needs at least {EVALUATION_FOLDS} rows."
        print(
            style_text(message, "error", stream=sys.stderr),
            file=sys.stderr,
        )
        return 1

    # __________________________________________
    # EVALUATE AND FIT THE MODEL
    # ==========================================
    models, errors, training_sse = fit_salary_models(experience_years, salaries)

    # __________________________________________
    # SAVE THE GRAPHS AND DISPLAY THE RESULTS
    # ==========================================
    # Each graph uses the model trained on all observations, not the held-out predictions.
    try:
        paths = save_salary_graphs(models, errors, experience_years, salaries)
    except OSError as error:
        print(style_text(f"Could not save the graphs: {error}", "error", stream=sys.stderr), file=sys.stderr)
        return 1
    # Print the analysis last, after the example predictions and image paths.
    print_salary_results(experience_years, models, errors, training_sse, paths)
    return 0
# ---


# __________________________________________
# MODULE INITIALIZATION
# ==========================================

# Make the functions available on import and pass main()'s status to the shell on a direct run
if __name__ == "__main__":
    sys.exit(main())

# __________________________________________
# END OF FILE
# ==========================================
