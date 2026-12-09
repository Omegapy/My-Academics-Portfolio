# Critical Thinking Module 3 - Option 2: Simple Polynomial Regression in Python

**Program:** [Module3_CTA_Option2.py](Module3_CTA_Option2.py)  

**Date:** 12/06/2026  
**Grade:** 

---

Principles of Machine Learning CSC525    
Professor: Dr. Isaac Gang  
Fall C Winter A (26WA) – 2026  
Student: Alexander (Alex) Ricciardi  

---

## The Program's Quick Overview

The program uses polynomial regression to predict salary from years of experience. It compares linear, quadratic, cubic, and quartic regression using the same five-fold cross-validation. It prints estimates for 2, 5, and 9 years of experience and generates four graphs so we can compare the fitted models.

---

## Assignment:

**Option #2: Simple Polynomial Regression in Python** 

Polynomial regression is a form of nonlinear regression that describes nonlinear relationships in a dataset.  
There are several advantages to linear regression, mainly high accuracy.  
For your assignment, you will build a polynomial regression model in Python.  

Please download the [Years of experience and Salary dataset](https://www.kaggle.com/datasets/rohankayan/years-of-experience-and-salary-dataset) in CSV format or see [data/Salary_Data.csv](data/Salary_Data.csv)

Using this data, our model should be able to predict the value of an employee candidate given their years of experience.

Consider using Google to conduct your own research for this assignment. Feel free to also use the following documentation and resources:
- [Robust nonlinear regression in scipy](https://scipy-cookbook.readthedocs.io/items/robust_regression.html)
- [Machine Learning - Polynomial Regression](https://www.w3schools.com/python/python_ml_polynomial_regression.asp)

Submission should include an executable Python file demonstrating the prediction of employee salary based on years of experience.

---

## The program

`Module3_CTA_Option2.py` reads 30 observations from `data/Salary_Data.csv`, a Comma-Separated Values (CSV) file. The `YearsExperience` column is our input feature, and the `Salary` column is our target, the value we want to predict. Two employees can have the same years of experience and different salaries, as we can see in the observations at 3.2 and 4.0 years. The program keeps each of these observations.

### Linear regression and polynomial regression

Linear regression assumes a constant rate of change. In our case, the model predicts the same change in salary for every additional year of experience. We square years of experience to see whether the predicted salary change per additional year varies with experience. Higher powers give the curve more flexibility to change shape.

The following equations show what changes as we increase the polynomial degree:

```text
Degree 1 (Linear):    y_hat = b0 + b1*x
Degree 2 (Quadratic): y_hat = b0 + b1*x + b2*x**2
Degree 3 (Cubic):     y_hat = b0 + b1*x + b2*x**2 + b3*x**3
Degree 4 (Quartic):   y_hat = b0 + b1*x + b2*x**2 + b3*x**3 + b4*x**4
```

Where:

- `x` is the number of years of experience.
- `y_hat` is the predicted salary.
- `b0` is the intercept, the model's estimated salary when `x = 0`. This is outside the observed experience range in our dataset.
- `b1` is the coefficient of `x`. In degree 1, it is the slope, or the change in predicted salary per additional year of experience. In the other equations, it is the coefficient of the linear term.
- `b2` is the coefficient of `x**2`. It allows the quadratic model to bend; its second derivative is constant (`2*b2`).
- `b3` is the coefficient of `x**3`. It allows the cubic model's curvature to change with experience.
- `b4` is the coefficient of `x**4`. It gives the quartic model additional flexibility.

For example, `PolynomialFeatures` transforms 5 years of experience into `[5, 25, 125, 625]` for degree 4. These powers are engineered features from the same original input, not additional information about an employee. Something worth noting is that all four models use `LinearRegression`. The input changes, but the learning algorithm is the same because the equations are linear in their coefficients. [scikit-learn polynomial regression](https://scikit-learn.org/stable/modules/linear_model.html#polynomial-regression-extending-linear-models-with-basis-functions)

### How the models learn

All four models use Ordinary Least Squares (OLS) to find the coefficients that minimize the Sum of Squared Errors (SSE) on the training data:

```text
SSE = sum((y_i - y_hat_i)**2)
```

`y_i` is the observed salary of training observation `i`, and `y_hat_i` is its predicted salary. We subtract the predicted salary from the observed salary, square the difference, and add the squared errors for all the training observations. Squaring prevents positive and negative errors from canceling each other out and gives a larger penalty to large errors. For example, when an error doubles, its squared error becomes four times larger.

### Comparing the models

How do we know which model gives us better predictions? We use five-fold cross-validation. `KFold` shuffles the 30 observations with a fixed seed of `2026` and divides them into five groups of six observations. Using `cross_val_predict()`, we train each model on 24 observations and test it on the remaining six. We repeat this process five times, changing the test group each time. This gives us one prediction per observation from a model that was not trained on that observation. All four models use the same groups, so the comparison is fair. [scikit-learn KFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.KFold.html) · [Held-out predictions](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.cross_val_predict.html)

To compare the predictions, we use the Mean Absolute Error (MAE):

```text
MAE = sum(abs(y_i - y_hat_i)) / n
```

Here, `y_i` is the observed salary of observation `i`, `y_hat_i` is its test prediction, and `n` is the number of evaluated observations (30). We take the absolute value of each error so that an overestimate and an underestimate cannot cancel each other out. For example, errors of +2,000 and -3,000 give us an average absolute error of (2,000 + 3,000) / 2 = 2,500. The result is in the same units as the salaries. [Mean Absolute Error (MAE)](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html)

The Sum of Squared Errors (SSE) is used to learn the coefficients during training, while the Mean Absolute Error (MAE) is used here to compare the models' test predictions.

| Model | Held-out Mean Absolute Error (MAE) | Full-data Sum of Squared Errors (SSE) |
|---|---:|---:|
| Linear (degree 1) | 4,970.88 | 938,128,551.67 |
| Quadratic (degree 2) | 5,194.05 | 937,725,253.53 |
| **Cubic (degree 3)** | **4,864.96** | 793,403,088.21 |
| Quartic (degree 4) | 4,990.13 | 792,115,368.72 |

The full-data Sum of Squared Errors (SSE) measures how closely each model fits all 30 observed salaries, not how well it predicts new data. The held-out Mean Absolute Error (MAE) is the comparison we use to select a model.

### Salary predictions

After the comparison, we train all four models on all 30 observations to demonstrate the salary predictions required by the assignment. The terminal output shows the four fitted equations and works through the prediction for a candidate with five years of experience using the model with the lowest test error.

| Years of experience | Linear | Quadratic | Cubic | Quartic |
|---:|---:|---:|---:|---:|
| 2 | 44,692.12 | 44,799.07 | 44,839.74 | 44,642.00 |
| 5 | 73,042.01 | 72,921.17 | 72,388.90 | 72,595.70 |
| 9 | 110,841.86 | 110,876.29 | 112,836.87 | 112,546.21 |

The examples fall within the observed range of 1.1 to 10.5 years. Predicting outside that range is extrapolation, meaning that we extend the curve beyond the experience values used to train the model. The comparison does not test how accurately a model extrapolates. We also need to keep in mind that years of experience is our only original input feature. The dataset does not track one employee's salary over time or account for other factors that affect salary.

### Regression graphs

We use Seaborn and Matplotlib to plot the observed salaries and each fitted model. The program uses the same horizontal and vertical scales for all four images, so we can compare the shape of the fitted lines and curves without changing the scale. Each graph shows the model fitted on all 30 observations; the error in its title comes from five-fold cross-validation.

#### Linear regression (degree 1)

![Linear regression, degree 1](images/degree_1_linear_regression.png)

#### Quadratic regression (degree 2)

![Quadratic regression, degree 2](images/degree_2_quadratic_regression.png)

#### Cubic regression (degree 3)

![Cubic regression, degree 3](images/degree_3_cubic_regression.png)

#### Quartic regression (degree 4)

![Quartic regression, degree 4](images/degree_4_quartic_regression.png)

## Program Requirements

[![Python 3.12.13](https://img.shields.io/badge/Python-3.12.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/downloads/)[![NumPy 2.5.5](https://img.shields.io/badge/NumPy-2.5.5-013243?style=flat&logo=numpy&logoColor=white)](https://numpy.org/)[![scikit-learn 1.9.1](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=flat&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)[![Seaborn 0.13.2](https://img.shields.io/badge/Seaborn-0.13.2-4C72B0?style=flat)](https://seaborn.pydata.org/)[![Matplotlib 3.10.8](https://img.shields.io/badge/Matplotlib-3.10.8-11557C?style=flat)](https://matplotlib.org/)

---

## How to run the program

```bash
python Module3_CTA_Option2.py
```

Keep `data/Salary_Data.csv` in the `data` folder beside the script. From the course repository root, run `python Module3_CTA/Module3_CTA_Option2.py`. The program creates the `images` folder if needed and writes four images to it. It also prints the evaluation, equations, predictions, and analysis. [Shared environment setup](../README.md#python-environment)

---

## Files map

```text
./
├── Module3_CTA_Option2.py       # Polynomial regression in Python
├── README.md                    # Project documentation
├── Screenshot Module 3 CTA.pdf   # PDF copy of the screenshot
├── data/
│   └── Salary_Data.csv          # Experience and salary observations
└── images/
    ├── degree_1_linear_regression.png
    ├── degree_2_quadratic_regression.png
    ├── degree_3_cubic_regression.png
    └── degree_4_quartic_regression.png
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
 
