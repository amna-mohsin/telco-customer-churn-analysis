# Viva preparation

**Why fill TotalCharges with 0?** All 11 blanks have tenure 0, so nothing had been billed.

**Why not rely on accuracy?** Predicting "no churn" for everyone already gives 73.5%.

**Precision vs recall?** Precision: share of flagged customers who churned (51%). Recall: share of churners flagged (79%).

**What is ROC-AUC 0.845?** A random churner gets a higher score than a random non-churner about 84.5% of the time.

**Why logistic regression?** Same AUC as random forest and easier to explain.

**What does class_weight='balanced' do?** Gives the smaller churn class more weight, raising recall and also false alarms.

**Why chi-square / t-test / ANOVA?** Two categories / two group means / three or more group means.

**What is Cramer's V?** Strength of association from 0 to 1; a p-value alone does not show strength.

**Does month-to-month contract cause churn?** Not shown. People who plan to leave may choose it.

**What is cross-validation?** Train on four fifths, score on the fifth, repeat five times and average.
