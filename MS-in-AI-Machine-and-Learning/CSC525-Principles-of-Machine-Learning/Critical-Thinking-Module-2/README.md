# Critical Thinking Module 2 - Option 1: KNN Classifier with Iris Data

**Program:** [Module2_CTA_Option1.py](Module2_CTA_Option1.py)  

**Date:** 11/29/2026  
**Grade:** 100% | A

---

Principles of Machine Learning CSC525    
Professor: Dr. Isaac Gang  
Fall C Winter A (26WA) – 2026  
Student: Alexander (Alex) Ricciardi  

---

## The Program's Quick Overview

The program uses k-nearest neighbors (KNN) to predict the species of an iris flower. Enter one measurement in centimeters at each prompt. Enter the sepal length and width (the sepals form the calyx), followed by the petal length and width. The terminal prints the predicted species after the fourth measurement.

---

## Assignment:

**Option #1: KNN Classifier with Iris Data**
KNN cluster classification works by finding the distances between a query and all examples in its data. The specified number of examples (K) closest to the query are selected. The classifier then votes for the most frequent label found.

There are several advantages of KNN classification, one of them being simple implementation. The search space is robust as classes do not need to be linearly separable. It can also be updated online easily as new instances with known classes are presented.

A KNN model can be implemented using the following steps:

1. Load the data;
2. Initialize the value of k;
3. For getting the predicted class, iterate from 1 to the total number of training data points;
4. Calculate the distance between the test data and each row of training data;
5. Sort the calculated distances in ascending order based on distance values;
6. Get top k rows from the sorted array;
7. Get the most frequent class of these rows; and
8. Return the predicted class.

For your assignment, you will build a KNN classifier in Python.

Download the class data [iris_data.csv](data/iris_data.csv) in CSV format.

Your classifier should be able to, using this data, predict the type of iris based on the sepal length and width (the parts of the calyx) and the petal length and width, in centimeters.

Submission should include an executable Python file that accepts input of 4 floating point numbers representing, respectively, sepal length, sepal width, petal length, and petal width.

---

## The program

`Module2_CTA_Option1.py` reads 150 labeled Iris flowers from `data/iris_data.csv`, with 50 flowers from each species. The program fits scikit-learn's `KNeighborsClassifier` on 120 training flowers and holds out the other 30 for testing. It uses the four original measurements in centimeters, `k = 11`, `metric="euclidean"`, and `weights="distance"`. A k-d tree indexes the training flowers for the neighbor search. For a new flower, `predict()` returns the species and `kneighbors()` supplies the eleven rows shown in the terminal.

⚠️ Note that the program uses distance-weighted voting, not equal votes as it disminishes the likelihood of class ties. 

KNN keeps the labeled training measurements and looks up nearby flowers when it has a flower to classify. Euclidean distance is the square root of the sum of the four squared measurement differences. Smaller distances mean the measurements are more alike.

Each neighbor contributes a weight of `1 / distance` to its species. A flower 1 cm away has a weight of 1, and a flower 2 cm away has a weight of 0.5. If any neighbors are at distance zero, those flowers each get a weight of 1 and the other neighbors get 0. Scikit-learn predicts the species with the largest total weight.

The choice of `k` came from an earlier comparison of values from 1 through 15 on the 120 training flowers. Each value went through five repeats of stratified five-fold cross-validation with seed 42, using Euclidean distance and equal votes. `k = 11` had the highest mean validation accuracy at **97.3%**, and `k = 5` averaged **96.5%**. The current classifier keeps `k = 11` and uses distance weights.

With scikit-learn 1.9.1, if species have exactly the same highest total weight among the 11 selected neighbors, the classifier picks the tied species whose label comes first alphabetically. Equal neighbor counts can still produce different total weights. [scikit-learn weighted vote](https://scikit-learn.org/stable/modules/generated/sklearn.utils.extmath.weighted_mode.html)

If the 11th and 12th nearest training flowers are equally far from the input and have different species labels, the order of the training rows can affect which flower takes the last spot and can change the prediction. [scikit-learn neighbor search notes](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html#notes)

### Testing the predictions

The program uses scikit-learn's `train_test_split()` for a stratified 80/20 split with seed 42. Each species has 40 flowers in training and 10 in testing. The program fits the classifier on the training set and calls `score()` once on all 30 test flowers. With `k = 11` and distance weights, the classifier predicted **30 of 30 test flowers correctly (100%)** on this split. The same fitted classifier predicts the species for measurements entered in the terminal.

Each of the three flowers below was entered in a separate terminal run. Read the four measurements from left to right and enter one at each prompt. These examples demonstrate the terminal prompts and predictions using exact matches from the training set.

| Sepal length (cm) | Sepal width (cm) | Petal length (cm) | Petal width (cm) | Species in the CSV | Predicted species |
| --- | --- | --- | --- | --- | --- |
| 5.1 | 3.5 | 1.4 | 0.2 | `Iris-setosa` | `Iris-setosa` |
| 7 | 3.2 | 4.7 | 1.4 | `Iris-versicolor` | `Iris-versicolor` |
| 7.1 | 3 | 5.9 | 2.1 | `Iris-virginica` | `Iris-virginica` |

## Program Requirements

[![Python 3.12.13](https://img.shields.io/badge/Python-3.12.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/downloads/)[![NumPy 2.5.5](https://img.shields.io/badge/NumPy-2.5.5-013243?style=flat&logo=numpy&logoColor=white)](https://numpy.org/)[![scikit-learn 1.9.1](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=flat&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)

---

## How to run the program

Open a terminal in the folder that contains `Module2_CTA_Option1.py` and `README.md`. All commands below are run from this folder (`./`). Keep `iris_data.csv` in the `data/` subfolder beside the script.

Use an installed Python 3 interpreter. The commands below use `python`; if your system uses `python3` or the Windows Python launcher `py`, replace `python` with that command throughout. No virtual environment is required.

If NumPy and scikit-learn are not already installed for that interpreter, install them with:

```bash
python -m pip install numpy scikit-learn
```

The versions listed under Program Requirements are the versions used for the documented run.

Run the program:

```bash
python ./Module2_CTA_Option1.py
```

The program explains how the neighbors vote, why eleven neighbors were chosen, and how the classifier scored on the test set. Enter one measurement in centimeters at each prompt and press Enter. When the program cannot use an entry, it explains why and repeats the same prompt.

```text
Enter sepal length:
5.1
Enter sepal width:
3.5
Enter petal length:
1.4
Enter petal width:
0.2
```

The program lists the eleven closest training flowers by data-row number, species, distance in centimeters, and vote weight. Data row 1 is the first flower after the CSV header. The next table shows the total weight for each species and its share of the weighted vote. The measurements above match an `Iris-setosa` in the training set, so the program prints `Predicted species: Iris-setosa`. Keep `data/iris_data.csv` in the `data/` folder beside the script.

To repeat the weighted-vote example in the screenshot, enter `1`, `7`, `4`, and `3` in prompt order. Five neighbors were `Iris-setosa`, five were `Iris-versicolor`, and one was `Iris-virginica`. Their total weights were 0.794268, 0.792389, and 0.163517, respectively. `Iris-setosa` had the largest total weight and won the vote. The sepal length, sepal width, and petal width in this example fall outside the ranges recorded in the CSV. [Terminal screenshot](Screenshot%20Module%202%20CTA.pdf)

### Measurement ranges by species

The terminal shows the smallest and largest measurements recorded for each species in `data/iris_data.csv`.

| Species | Sepal length (cm) | Sepal width (cm) | Petal length (cm) | Petal width (cm) |
| --- | --- | --- | --- | --- |
| `Iris-setosa` | 4.3 to 5.8 | 2.3 to 4.4 | 1.0 to 1.9 | 0.1 to 0.6 |
| `Iris-versicolor` | 4.9 to 7.0 | 2.0 to 3.4 | 3.0 to 5.1 | 1.0 to 1.8 |
| `Iris-virginica` | 4.9 to 7.9 | 2.2 to 3.8 | 4.5 to 6.9 | 1.4 to 2.5 |

### Repeat the test-set score

Run this command from the same folder to repeat the scikit-learn accuracy check shown in the terminal. The fixed seed selects the same training and test rows.

```bash
python -B -c "from Module2_CTA_Option1 import load_iris_data, train_and_score; _, _, test_indices, accuracy = train_and_score(load_iris_data()); test_count = len(test_indices); print(f'{round(accuracy * test_count)}/{test_count} correct ({accuracy:.1%})')"
```

---

## Files map

```text
./
├── Module2_CTA_Option1.py        # Terminal classifier
├── README.md                     # Assignment and run instructions
├── Screenshot Module 2 CTA.pdf   # Screenshot of the terminal run
└── data/
    └── iris_data.csv             # Labeled measurements supplied with the assignment
```

---

My Links:

<p align="left">
<a href="https://github.com/AngryOwlAI/"><img width="25" height="25" src="https://github.com/user-attachments/assets/ef169f03-2a25-4737-95e8-9b6a85491c9c" alt="AngryOwlAI logo"><img height="30" src="https://img.shields.io/badge/AngryOwlAI-0D1117?style=for-the-badge" alt="AngryOwlAI GitHub organization"></a>
<a href="https://www.alexomegapy.com"><img width="27" height="27" src="https://github.com/user-attachments/assets/a8e0ea66-5d8f-43b3-8fff-2c3d74d57f53" alt="Code Chronicles logo"></a><a href="https://www.alexomegapy.com"><img height="30" src="https://img.shields.io/badge/Code%20Chronicles%20%7C%20Omegapy-0D1117?style=for-the-badge" alt="Code Chronicles | Omegapy"></a>
<a href="https://medium.com/@alex.omegapy"><img height="30" src="https://img.shields.io/badge/Medium-12100E?style=for-the-badge&logo=medium&logoColor=white" alt="Medium"></a>
<a href="https://x.com/AlexOmegapy"><img height="30" src="https://img.shields.io/badge/X-000000?style=for-the-badge&logo=x&logoColor=white" alt="X"></a>
<a href="https://www.youtube.com/@AngryOwl-AI"><img height="30" src="https://img.shields.io/badge/YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="YouTube"></a>
<a href="https://www.facebook.com/profile.php?id=100089638857137"><img height="30" src="https://img.shields.io/badge/Facebook-1877F2?style=for-the-badge&logo=facebook&logoColor=white" alt="Facebook"></a>
<a href="https://linkedin.com/in/alex-ricciardi"><img height="30" src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
<a href="https://www.threads.net/@alexomegapy?hl=en"><img height="30" src="https://img.shields.io/badge/Threads-000000?style=for-the-badge&logo=threads&logoColor=white" alt="Threads"></a>
<a href="https://dev.to/alex_ricciardi"><img height="30" src="https://img.shields.io/badge/DEV.to-0A0A0A?style=for-the-badge&logo=devdotto&logoColor=white" alt="DEV.to"></a>
</p>
 
