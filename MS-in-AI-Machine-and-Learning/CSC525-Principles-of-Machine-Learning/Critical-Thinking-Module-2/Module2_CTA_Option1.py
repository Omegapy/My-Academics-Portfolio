#!/usr/bin/env python3
# -----------------------------------------------------------------------------
# Module Type: executable script
# Author: Alexander Ricciardi (Omega.py)
# Created: 2026-11-24
# -----------------------------------------------------------------------------
# Course: CSC525 - Principles of Machine Learning
# Professor: Dr. Isaac Gang
# Term: Winter A (26WA) - 2026
# Assignment: Critical Thinking Module 2 - Option #1
#             KNN Classifier with Iris Data
# -----------------------------------------------------------------------------
# The Program:
# Read the four measurements and species from the supplied iris_data.csv file
# Split the labeled flowers into training and test sets
# Fit scikit-learn's KNeighborsClassifier with eleven neighbors and distance-weighted votes
# Call score() once on the held-out test flowers
# Ask for each measurement in centimeters and predict the species
# Show the closest flowers, their distances, and the weighted votes for each species
# -----------------------------------------------------------------------------
# Requirements:
# - Python 3.12.13
# - NumPy 2.5.5 and scikit-learn 1.9.1 from the shared requirements.txt
#
# Run from this folder:
#    ../.venv/bin/python Module2_CTA_Option1.py
#
# Dependencies:
# - csv, math, os, re, sys, collections, pathlib, and typing from the Python standard library
# - numpy 2.5.5 (numpy and numpy.typing)
# - scikit-learn 1.9.1 (sklearn.model_selection and sklearn.neighbors)
#
# Contents Overview:
# - load_iris_data()
#   - Read each flower's measurements and keep them paired with its species
# - fit_classifier()
#   - Fit scikit-learn's KNN classifier so closer flowers have more weight
# - classify_flower() / predict_species()
#   - Predict the species and use the neighbor distances to report the weighted vote
# - train_and_score()
#   - Fit once on the training set and score every held-out flower in one call
# - read_measurements() / style_text()
#   - Read one value at a time and format the terminal text
# - print_classifier_details() / print_species_ranges() / print_neighbors()
#   - Explain the classifier, give measurement ranges by species, and show the vote
# - main()
#   - Prompt for one flower and display its predicted species
# -----------------------------------------------------------------------------

"""Classify an iris from its sepal and petal measurements.

Each labeled flower has four measurements in centimeters and one species. The terminal
uses the original CSV data-row numbers so readers can look up the flowers that voted.
The test accuracy comes from flowers held out before fitting the classifier.
"""

# __________________________________________
# IMPORTS
# ==========================================

import csv  # For reading the labeled Iris measurements
import math  # For the distance limit
import os  # For checking terminal color settings
import re  # For checking the format of each measurement
import sys  # For terminal streams, float limits, and exit status
from collections import Counter  # For counting flowers by species in the CSV
from pathlib import Path  # For finding the data folder beside the script
from typing import TextIO  # For text stream type hints

import numpy as np  # For arrays of measurements, species, and row indices
from numpy.typing import ArrayLike  # For inputs that NumPy can read as arrays
from sklearn.model_selection import train_test_split  # For the training and test split
from sklearn.neighbors import KNeighborsClassifier  # For fitting KNN and finding neighbors

# __________________________________________
# GLOBAL CONSTANTS
# ==========================================

# Find the CSV next to the assignment even when the terminal is in another folder
ASSIGNMENT_DIRECTORY = Path(__file__).resolve().parent
DATA_PATH = ASSIGNMENT_DIRECTORY / "data" / "iris_data.csv"

# Each flower uses this order for both the training rows and the terminal input
FEATURE_COLUMNS = ("SepalLength", "SepalWidth", "PetalLength", "PetalWidth")
MEASUREMENT_NAMES = ("sepal length", "sepal width", "petal length", "petal width")

# Accept decimal and scientific notation with optional underscores between digits
DECIMAL_DIGITS = r"\d(?:_?\d)*"
MEASUREMENT_PATTERN = re.compile(
    rf"[+-]?(?:{DECIMAL_DIGITS}(?:\.(?:{DECIMAL_DIGITS})?)?|\.{DECIMAL_DIGITS})"
    rf"(?:[eE][+-]?{DECIMAL_DIGITS})?"
)

# Leave room to square and add four measurement differences within the float range
MAX_MEASUREMENT_MAGNITUDE = math.sqrt(sys.float_info.max / len(FEATURE_COLUMNS)) / 4

# Eleven neighbors gave the highest mean accuracy in the earlier equal-vote comparison
# Step 2 uses NEIGHBOR_COUNT as the default value of k
NEIGHBOR_COUNT = 11

# Keep 20 percent of the rows for testing and use a fixed seed to repeat the split
TEST_SIZE = 0.2
RANDOM_STATE = 42

# Reset the color after each message so the next message starts with the default style
TEXT_RESET = "\033[0m"
# Use the heading, prompt, result, and error colors from the Module 6 terminal guide
TEXT_STYLES = {
    "heading": "\033[1;38;5;191m",
    "rule": "\033[38;5;191m",
    "info": "\033[36m",
    "prompt": "\033[1;95m",
    "success": "\033[1;92m",
    "error": "\033[1;91m",
}

# __________________________________________
# TYPE ALIASES
# ==========================================

# Each row holds four measurements in centimeters and the original species label
Measurements = tuple[float, ...]
IrisRow = tuple[Measurements, str]

# Each neighbor keeps its distance, data-row number, species, and vote weight
IrisNeighbor = tuple[float, int, str, float]

# __________________________________________
# LOAD THE LABELED IRIS DATA
# ==========================================


# --- load_iris_data()
def load_iris_data(data_path: Path = DATA_PATH) -> list[IrisRow]:
    """Read the measurements in centimeters and the species in CSV row order.

    Args:
        data_path: The supplied class CSV beside the assignment script by default.

    Returns:
        A pair of four measurements and a species label for each flower.

    Raises:
        OSError: If the CSV cannot be opened or read.
        csv.Error: If the CSV reader cannot parse the file.
        ValueError: If the CSV has invalid data or no labeled flowers.
    """
    # __________________________________________
    # STEP 1 - LOAD THE DATA
    # ==========================================
    # READ AND CHECK THE CSV
    iris_rows = []
    required_columns = (*FEATURE_COLUMNS, "Name")
    # Allow a UTF-8 byte order mark and let the CSV reader handle the newlines
    with data_path.open(encoding="utf-8-sig", newline="") as csv_file:
        # Use the header to read each measurement by its column name
        reader = csv.DictReader(csv_file)
        # Stop if a measurement column or the species column is missing
        if not all(column in (reader.fieldnames or ()) for column in required_columns):
            raise ValueError("The Iris CSV needs the four measurement columns and Name.")

        # Read one flower at a time and keep the original CSV row order
        for row in reader:
            values = [row[column] for column in FEATURE_COLUMNS]
            # Report the CSV line if a measurement is missing or has the wrong format
            if any(value is None or not MEASUREMENT_PATTERN.fullmatch(value.strip())
                   for value in values):
                raise ValueError(f"Iris CSV line {reader.line_num} needs four numbers.")
            # Convert the measurements in feature order and keep the original species label
            measurements = tuple(float(value) for value in values)
            species = row["Name"]
            # Reject an empty species label because every training flower needs a label to vote
            if not species or not species.strip():
                raise ValueError(f"Iris CSV line {reader.line_num} needs valid data and a species.")
            # Reject values outside the range used for calculating distances
            if any(abs(value) > MAX_MEASUREMENT_MAGNITUDE for value in measurements):
                raise ValueError(f"Iris CSV line {reader.line_num} has a measurement too large.")
            iris_rows.append((measurements, species))

    # Report an empty file even if its header has the right columns
    if not iris_rows:
        raise ValueError("The Iris CSV has no labeled flowers.")
    return iris_rows
# ---

# __________________________________________
# FIT THE CLASSIFIER AND FIND ITS NEIGHBORS
# ==========================================


# --- fit_classifier()
def fit_classifier(
    training_measurements: ArrayLike,
    training_species: ArrayLike,
    k: int = NEIGHBOR_COUNT,
) -> KNeighborsClassifier:
    """Fit the classifier used for both test flowers and terminal input.

    Args:
        training_measurements: One row of four measurements in centimeters per flower.
        training_species: One species label per training row, in the same order.
        k: The number of training flowers that vote on each prediction.

    Returns:
        The fitted scikit-learn classifier with distance-weighted voting.
    """
    # __________________________________________
    # STEP 2 - INITIALIZE THE VALUE OF K
    # ==========================================
    # Pass k to n_neighbors so the classifier knows how many training flowers to use
    # Use Euclidean distance on the original measurements and give closer neighbors more weight
    # The kd-tree indexes the training rows so kneighbors() can find nearby flowers
    classifier = KNeighborsClassifier(
        n_neighbors=k, weights="distance", metric="euclidean", algorithm="kd_tree",
    )
    return classifier.fit(training_measurements, training_species)
# ---


# --- classify_flower()
def classify_flower(
    measurements: Measurements,
    classifier: KNeighborsClassifier,
    iris_rows: list[IrisRow],
    training_indices: np.ndarray,
) -> tuple[str, list[IrisNeighbor], dict[str, float]]:
    """Use scikit-learn to predict a species and prepare the weighted vote report.

    Args:
        measurements: Sepal length, sepal width, petal length, and petal width in centimeters.
        classifier: The fitted distance-weighted classifier used to score the test flowers.
        iris_rows: The labeled flowers in their original CSV order.
        training_indices: CSV indices in the order supplied to fit().

    Returns:
        The predicted species, the neighbors in distance order, and each species' total weight.
        Each neighbor includes its distance, CSV data-row number, species, and vote weight.
    """
    # __________________________________________
    # STEPS 3 THROUGH 7 - FIND THE NEIGHBORS AND VOTE
    # ==========================================
    # Scikit-learn carries out the search and the vote inside predict()
    #
    # STEP 3 - SEARCH THE TRAINING ROWS FOR THE PREDICTION
    # The assignment describes checking each training flower one row at a time
    # The kd-tree can skip groups of flowers that are too far away to be neighbors
    #
    # STEP 4 - CALCULATE THE DISTANCES
    # Scikit-learn measures Euclidean distance across the four measurements in centimeters
    #
    # STEP 5 - ORDER THE NEIGHBORS BY DISTANCE
    # The neighbor search returns the selected rows from closest to farthest
    #
    # STEP 6 - GET THE K CLOSEST ROWS
    # n_neighbors sets how many rows to keep, which is eleven in the terminal program
    #
    # STEP 7 - CHOOSE THE SPECIES FROM THE NEIGHBOR VOTES
    # The assignment counts the neighbors belonging to each species
    # With weights="distance", scikit-learn chooses the species with the largest total weight
    #
    # Pass one row with four measurements so predict() gives one species label
    query = [measurements]
    predicted_species = str(classifier.predict(query)[0])

    # __________________________________________
    # PREPARE THE NEIGHBOR AND VOTE TABLES
    # ==========================================
    # Get the distances and training positions for the same query flower
    distances, training_positions = classifier.kneighbors(query)
    neighbor_distances = distances[0]

    exact_matches = neighbor_distances == 0
    # Match scikit-learn's weights for the report when there are exact matches
    if exact_matches.any():
        # Each exact match gets a weight of 1 and every other neighbor gets 0
        vote_weights = exact_matches.astype(float)
    else:
        # With a positive distance for every neighbor, each vote weight is 1 divided by distance
        vote_weights = 1.0 / neighbor_distances

    # Map the training positions back to the CSV and number the data rows starting at one
    csv_indices = training_indices[training_positions[0]]
    neighbor_species = np.array([iris_rows[index][1] for index in csv_indices])
    nearest_neighbors = [
        (float(distance), int(index) + 1, str(species), float(weight))
        for distance, index, species, weight in zip(
            neighbor_distances, csv_indices, neighbor_species, vote_weights, strict=True
        )
    ]
    # Add the weights of the neighbors from each species for the terminal summary
    weighted_votes = {
        str(species): float(np.sum(vote_weights * (neighbor_species == species)))
        for species in classifier.classes_
    }

    # __________________________________________
    # STEP 8 - RETURN THE PREDICTED CLASS
    # ==========================================
    # Send the species from predict() back to main() with the neighbor and vote details
    return predicted_species, nearest_neighbors, weighted_votes
# ---


# --- predict_species()
def predict_species(
    measurements: Measurements,
    training_rows: list[IrisRow],
    k: int = NEIGHBOR_COUNT,
) -> str:
    """Fit on the supplied reference flowers and return the predicted species.

    Supply four measurements in centimeters and at least k labeled training flowers.
    """
    # Split the training pairs into aligned measurement rows and species labels for fit()
    training_measurements, training_species = zip(*training_rows, strict=True)
    classifier = fit_classifier(training_measurements, training_species, k=k)
    return str(classifier.predict([measurements])[0])
# ---

# __________________________________________
# TRAIN AND TEST THE CLASSIFIER
# ==========================================


# --- train_and_score()
def train_and_score(
    iris_rows: list[IrisRow],
) -> tuple[KNeighborsClassifier, np.ndarray, np.ndarray, float]:
    """Fit once on the training rows and score the whole test set.

    Args:
        iris_rows: The labeled flowers in their original CSV order.

    Returns:
        The fitted classifier, the training and test row indices, and the test accuracy.
    """
    # __________________________________________
    # SPLIT THE LABELED FLOWERS
    # ==========================================
    # Keep the original CSV row indices with the labeled flowers for the neighbor table
    # Use a fixed seed and stratify by species to repeat the split with similar proportions
    training_rows, test_rows, train_indices, test_indices = train_test_split(
        iris_rows,
        np.arange(len(iris_rows)),
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=[species for _, species in iris_rows],
    )

    # __________________________________________
    # FIT AND SCORE THE CLASSIFIER
    # ==========================================
    # Unpack each set into the measurements and species that fit() and score() expect
    training_measurements, training_species = zip(*training_rows, strict=True)
    test_measurements, test_species = zip(*test_rows, strict=True)
    classifier = fit_classifier(training_measurements, training_species)
    # Use score() to compare the predictions with the species labels for all held-out flowers
    accuracy = classifier.score(test_measurements, test_species)
    return classifier, train_indices, test_indices, accuracy
# ---

# __________________________________________
# TERMINAL INPUT AND OUTPUT
# ==========================================


# --- read_measurements()
def read_measurements() -> Measurements | None:
    """Prompt for one measurement at a time in CSV feature order.

    Returns:
        Four finite measurements, or None if input ends before all four are entered.
    """
    measurements = []
    # Ask for each measurement in the same order used by the classifier
    for measurement_name in MEASUREMENT_NAMES:
        # Repeat this prompt until the measurement is accepted or input ends
        while True:
            # Show the prompt before readline() waits for the next entry
            print(style_text(f"Enter {measurement_name}:", "prompt"), flush=True)
            line = sys.stdin.readline()
            # An empty string from readline() means the input stream ended
            if line == "":
                return None

            entry = line.strip()
            # Convert entries that match the number format accepted for measurements
            if MEASUREMENT_PATTERN.fullmatch(entry):
                measurement = float(entry)
                # Keep a value in range for the distance calculation and move to the next prompt
                if abs(measurement) <= MAX_MEASUREMENT_MAGNITUDE:
                    measurements.append(measurement)
                    break
                # Ask for a smaller magnitude when the value is outside that range
                message = "That number is too large for the distance calculation."
            else:
                # Ask for one number when the entry is blank or has the wrong format
                message = f"Please enter one number in centimeters for the {measurement_name}."
            # Send the error to stderr before asking for the same measurement again
            print(style_text(message, "error", stream=sys.stderr), file=sys.stderr)
    return tuple(measurements)
# ---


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


# --- print_classifier_details()
def print_classifier_details(
    iris_rows: list[IrisRow],
    training_count: int,
    test_count: int,
    accuracy: float,
) -> None:
    """Describe the CSV, the KNN vote, and the test-set accuracy in the terminal.

    Args:
        iris_rows: All labeled flowers in the CSV.
        training_count: Flowers supplied to fit().
        test_count: Flowers held out for scoring.
        accuracy: The fraction of the test flowers the classifier predicted correctly.
    """
    # __________________________________________
    # SHOW THE CSV COLUMNS AND DATA SPLIT
    # ==========================================
    flower_count = len(iris_rows)
    print(style_text(
        f"The program compares your measurements with the labeled flowers in {DATA_PATH.name}."
    ))
    print()

    # Count each species across the full file for the summary above the prompts
    flowers_by_species = Counter(species for _, species in iris_rows)
    species_totals = ", ".join(
        f"{count} {species}" for species, count in flowers_by_species.items()
    )
    print(style_text(f"The file has {flower_count} flowers ({species_totals})."))
    print(style_text("Each row has four measurements in centimeters and one species label."))
    # List the measurement columns in the same order as the terminal prompts
    for column, measurement in zip(FEATURE_COLUMNS, MEASUREMENT_NAMES, strict=True):
        print(style_text(f"    - {column} ({measurement})"))
    print(style_text("    - Name (iris species)"))
    print()
    print(style_text(
        f"The program uses {training_count} flowers as training examples for the prediction.\n"
        f"The other {test_count} flowers form the test set."
    ))
    print()
    # __________________________________________
    # EXPLAIN THE VOTE AND THE CHOICE OF K
    # ==========================================
    print(style_text(
        "The classifier uses k-nearest neighbors (KNN). KNN is a lazy learner.\n"
        "It keeps the labeled flowers and calculates the distances when it has a\n"
        "flower to classify.\n\n"
        "Euclidean distance is the length of a straight line between two points.\n"
        "Here, each flower is represented by a point with four measurements.\n"
        "The program compares each measurement with its match, such as sepal length\n"
        "with sepal length. It squares each difference so a longer sepal and a\n"
        "shorter petal both contribute to the distance. It adds the four squares and\n"
        "takes the square root to get one distance in centimeters. The smaller the\n"
        "distance, the more alike the measurements are.\n\n"
        "The value of k tells the classifier how many neighbors take part in the vote.\n"
        f"With k = {NEIGHBOR_COUNT}, the program selects the {NEIGHBOR_COUNT} closest flowers.\n"
        "Scikit-learn gives each neighbor a vote weight of 1 divided by its distance.\n"
        "A flower 1 cm away has a weight of 1. At 2 cm, the weight is 0.5.\n"
        "If any neighbors are at distance 0, each of those flowers gets a weight of 1\n"
        "and the rest get 0. The species with the largest total weight wins."
    ))
    print()
    # Report the earlier comparison that led to k = 11 with equal votes
    print(style_text(
        "The earlier training-set comparison tried k from 1 through 15 with equal votes.\n"
        "Each value went through five repeats of stratified five-fold cross-validation.\n"
        "k = 11 had the highest average validation accuracy at 97.3%, and k = 5\n"
        "averaged 96.5%. This program uses eleven neighbors with distance-weighted votes."
    ))
    print()

    # __________________________________________
    # REPORT THE TEST ACCURACY
    # ==========================================
    # Turn the fraction returned by score() into a count of correct test predictions
    correct_predictions = round(accuracy * test_count)
    print(style_text(
        f"The program uses {1 - TEST_SIZE:.0%} of the data for training "
        f"and {TEST_SIZE:.0%} for testing.\n"
        "The split is stratified, so the species proportions are similar in both sets.\n"
        f"Seed {RANDOM_STATE} lets the program select the same rows each time.\n"
        f"Scikit-learn's score() checks all {test_count} test flowers in one call.\n"
        f"The classifier predicted {correct_predictions} of {test_count} test flowers correctly "
        f"({accuracy:.1%} accuracy on this split)."
    ))
# ---


# --- print_species_ranges()
def print_species_ranges(iris_rows: list[IrisRow]) -> None:
    """Show the smallest and largest measurements from the CSV by species in centimeters."""
    measurements_by_species: dict[str, list[Measurements]] = {}
    # Keep each flower's measurements with its species from the CSV
    for measurements, species in iris_rows:
        measurements_by_species.setdefault(species, []).append(measurements)

    print(style_text("Measurement ranges by species (cm)"))
    headings = "  ".join(f"{name.capitalize():<13}" for name in MEASUREMENT_NAMES).rstrip()
    print(style_text(f"    {'Species':<16}  {headings}"))
    # For each species, gather each feature into a column and show its smallest and largest values
    for species, species_measurements in measurements_by_species.items():
        columns = zip(*species_measurements, strict=True)
        ranges = [f"{min(values):.1f} to {max(values):.1f}" for values in columns]
        cells = "  ".join(f"{range_text:<13}" for range_text in ranges).rstrip()
        print(style_text(f"    {species:<16}  {cells}"))
# ---


# --- print_neighbors()
def print_neighbors(
    nearest_neighbors: list[IrisNeighbor],
    weighted_votes: dict[str, float],
    predicted_species: str,
) -> None:
    """Show the closest CSV rows and how much weight each species received.

    Args:
        nearest_neighbors: Training flowers in distance order, with one-based CSV data-row numbers.
        weighted_votes: The total weight for each species from those flowers.
        predicted_species: The species selected by the fitted classifier.
    """
    # __________________________________________
    # SHOW THE NEIGHBORS AND VOTES
    # ==========================================
    print(style_text(f"The {len(nearest_neighbors)} closest training flowers in {DATA_PATH.name}"))
    print(style_text(
        f"    {'Data row':>8}  {'Species':<16}  {'Distance (cm)':>13}  {'Vote weight':>12}"
    ))
    # Show the rows in the same distance order used for the vote
    for distance, row_number, species, weight in nearest_neighbors:
        row = f"    {row_number:>8}  {species:<16}  {distance:>13.6g}  {weight:>12.6g}"
        print(style_text(row))
    print()
    # Explain the zero weights when the closest flower is an exact match
    if nearest_neighbors[0][0] == 0:
        print(style_text("Only the flowers at distance 0 contribute to this vote."))
        print()

    print(style_text("Weighted votes by species"))
    print(style_text(f"    {'Species':<16}  {'Total weight':>12}  {'Vote share':>10}"))
    species_weights = weighted_votes.values()
    total_weight = sum(species_weights)
    weight_format = "12.6g"
    # Show more digits when rounding would make different totals look equal
    if len({f"{weight:.6g}" for weight in species_weights}) < len(set(species_weights)):
        weight_format = "12"
    # Show each species' total and its share of all the weight, biggest first
    for species, weight in sorted(weighted_votes.items(), key=lambda vote: vote[1], reverse=True):
        row = f"    {species:<16}  {weight:{weight_format}}  {weight / total_weight:>10.2%}"
        print(style_text(row))

    # __________________________________________
    # EXPLAIN A TIE IN TOTAL WEIGHT
    # ==========================================
    most_weight = max(weighted_votes.values())
    tied_species = [species for species, weight in weighted_votes.items() if weight == most_weight]
    # Scikit-learn chooses the first species alphabetically when the highest weights are equal
    if len(tied_species) > 1:
        names = ", ".join(tied_species[:-1]) + " and " + tied_species[-1]
        print()
        print(style_text(f"{names} tied for the highest total weight."))
        print(style_text(
            f"Scikit-learn chose {predicted_species} because it comes first alphabetically\n"
            "among the tied species."
        ))
# ---


# _________________________________________________________
# MAIN FUNCTION - Interface of the program (entry point)
# =======================================================


# --- main()
def main() -> int:
    """Explain and test the classifier, then predict the species of one flower.

    Returns:
        0 for a prediction, 1 for an Iris data error, or 2 if input ends early.
    """
    # The two rules frame the heading using the Module 6 guide's 88-column layout
    rule = style_text("=" * 88, "rule")
    heading = style_text("CSC525 Module 2 - KNN Classifier with Iris Data", "heading")
    print(rule, heading, rule, sep="\n")
    print()

    # __________________________________________
    # LOAD THE DATA AND SCORE THE CLASSIFIER
    # ==========================================
    try:
        iris_rows = load_iris_data()
    except (OSError, ValueError, csv.Error) as error:
        # Report a missing, unreadable, or invalid CSV before fitting the classifier
        message = f"The program could not load the Iris CSV. {error}"
        print(style_text(message, "error", stream=sys.stderr), file=sys.stderr)
        return 1

    # Use the fitted classifier again after reporting its score on the test flowers
    classifier, training_indices, test_indices, accuracy = train_and_score(iris_rows)
    print_classifier_details(iris_rows, len(training_indices), len(test_indices), accuracy)
    print()

    # __________________________________________
    # READ THE FLOWER MEASUREMENTS
    # ==========================================
    print(style_text("Enter all measurements in centimeters."))
    print()
    print(style_text(f"Measurement ranges in {DATA_PATH.name}"))
    # Gather one column per measurement across the whole CSV
    measurement_columns = zip(*(values for values, _ in iris_rows), strict=True)
    # Pair each column's range with the name used in its prompt
    for name, values in zip(MEASUREMENT_NAMES, measurement_columns, strict=True):
        range_text = f"    {name.capitalize():<13} {min(values):.1f} to {max(values):.1f} cm"
        print(style_text(range_text))
    print()
    print_species_ranges(iris_rows)
    print()

    measurements = read_measurements()
    # End the run if the input stream closes before all four measurements arrive
    if measurements is None:
        message = "The program needs all four measurements to predict the species."
        print(style_text(message, "error", stream=sys.stderr), file=sys.stderr)
        return 2

    # __________________________________________
    # PREDICT AND EXPLAIN THE SPECIES
    # ==========================================
    # Use the same fitted classifier for the prediction and the neighbor table
    predicted_species, nearest_neighbors, weighted_votes = classify_flower(
        measurements,
        classifier,
        iris_rows,
        training_indices,
    )
    print()
    print_neighbors(nearest_neighbors, weighted_votes, predicted_species)
    print()
    print(style_text(f"Predicted species: {predicted_species}", "success"))
    return 0
# ---


# __________________________________________
# MODULE INITIALIZATION
# ==========================================

# Run the terminal program when this file is executed directly
if __name__ == "__main__":
    # Pass main()'s return code back to the shell
    sys.exit(main())

# __________________________________________
# END OF FILE
# ==========================================
