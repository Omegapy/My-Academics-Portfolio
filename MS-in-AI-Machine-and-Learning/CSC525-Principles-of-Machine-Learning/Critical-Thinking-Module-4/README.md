# Critical Thinking Module 4 - Option 2: Build a Pytorch Demo

**Program:** [Module4_CTA_Option2.py](Module4_CTA_Option2.py)  

**Date:** 12/08/2026  
**Grade:** 

---

Principles of Machine Learning CSC525    
Professor: Dr. Isaac Gang  
Fall C Winter A (26WA) – 2026  
Student: Alexander (Alex) Ricciardi  

---

## The Program's Quick Overview

The program uses PyTorch's Basic MNIST network to recognize handwritten digits from 0 to 9. MNIST supplies 60,000 labeled training images and 10,000 separate test images. The coursework run shows how the model predicts one digit and counts how many test images it gets right.

---

## Assignment:

**Option #2: Build a Pytorch Demo

Please see the following examples and tutorials: 

- [pytorch/examples: A set of examples around pytorch in Vision, Text, Reinforcement Learning, etc.](https://github.com/pytorch/examples) 
-  [Welcome to PyTorch Tutorials — PyTorch Tutorials 1.4.0 documentation](https://docs.pytorch.org/tutorials/)

For your assignment, choose one of the demonstrations provided in the link above.

The purpose of this assignment is to gain hands-on experience running a Tensorflow model and demonstrate the ability to use the tools and documentation available.

1. Using your chosen package manager such as pip, make sure you have PyTorch installed if it is not already. We recommend version 1.4.
2. Download the scripts from your chosen example as found on the example's Github page.
3. Run the scripts using the instruction on the example's Github page.
4. Submit an essay addressing the following questions:
    - What was notable during the installation of PyTorch? Did you run into any problems?
    - Describe your chosen example. How did the example run? What did it do?
    - What type of model does your example use? Do further research to describe the model type and it's common applications.
    - How might you leverage techniques found in your example for your portfolio project?
    - What type of dataset did the example use? Is it possible to improve that dataset? What other ways might the model type used in the example be expanded, improved upon, or integrated into other techniques?
    - Is the model used an example of a supervised or unsupervised model?

Your paper should be 1 page in length and conform to the APA standards in the CSU Global Writing Center. Include at least four credible sources. The CSU Global Library is a good place to find these sources. The CSU Global Library and Writing Center links can be found in the course navigation panel.

**References:**

PyTorch. (2021). Welcome to PyTorch tutorials.

Why GitHub? (2021). Pytorch / examples.

---

## The program

### From a grayscale image to a digit

`Module4_CTA_Option2.py` loads PyTorch's convolutional neural network (CNN) from `mnist/main.py`. The input is a 28 × 28 grayscale image. The program converts its pixels to a tensor and applies the same normalization as the example. The CNN learns local patterns, such as parts of strokes, from the training images. It returns ten scores (log-probabilities) for each test image, one for each digit from 0 to 9. The digit with the highest score is the prediction.

In the coursework run, the first test image (index `0`) had a known label of **7**. The score at position `7` was the largest, so the model predicted **7**. It classified **9,872 of 10,000** test images correctly, giving **98.72%** accuracy. That tells us how often this network was right on the MNIST test split, not how it would perform on other handwriting.

### Original PyTorch run

The unmodified [PyTorch Basic MNIST example](https://raw.githubusercontent.com/pytorch/examples/acc295dc7b90714f1bf47f06004fc19a7fe235c4/mnist/README.md) ran for 14 epochs. Its final evaluation classified **9,911 of 10,000** test images correctly (99.11% from the exact count) with an average test loss of **0.0264**. The original terminal prints 99% because it rounds to a whole number. The coursework script trains a fresh network for two epochs on CPU, so its result comes from a separate run.

The three files under `mnist/` are unchanged from PyTorch's `pytorch/examples` repository at commit `acc295dc7b90714f1bf47f06004fc19a7fe235c4`. See [Run evidence](RUN-EVIDENCE.md) for the measured settings and verification.

---

## Program Requirements

[![Python 3.12.13](https://img.shields.io/badge/Python-3.12.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/downloads/)[![PyTorch 2.15.0](https://img.shields.io/badge/PyTorch-2.15.0-EE4C2C?style=flat&logo=pytorch&logoColor=white)](https://pytorch.org/)[![torchvision 0.29.2](https://img.shields.io/badge/torchvision-0.29.2-EE4C2C?style=flat&logo=pytorch&logoColor=white)](https://docs.pytorch.org/vision/stable/index.html)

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
 
