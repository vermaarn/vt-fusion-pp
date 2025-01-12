# NAME OF THIS PROJECT
 
**Researchers**: Arnav Verma, Judith Fan
 
## Study information

### Background 

Existing measures of data visualization literacy involve the use of assessments consisting of items consisting of questions in which the answer can be obtained by completing a task, e.g., retrieving a value, using a data visualization. However, it is unclear to what degree individuals or groups of these questions reliably measure the same underlying skills. Furthermore, it is unclear if all assessments break visualization literacy into the same, or even a subset of the same, common skills.
 
In order to address these issues, we measure participant responses on five different assessments (Wainer, BRBF, GGR, VLAT, CLAVI) and apply exploratory factor analysis (EFA) on the resulting error patterns to decompose all assessments into a common set of latent factors. By analyzing which types of items map on to the same latent factors, we will be able to identify whether one item requires a different set of skills to complete correctly than another item. This may also let us draw inferences about which graphs and tasks need a similar set of skills to answer correctly.

 
### Research questions

1. **To what degree do different tests of data visualization literacy measure the same underlying components?**

 
## Design Plan
###   Study type

Correlational

###  Study design
<!-- describe the overall design of the study (what will be manipulated and/or measured, specify whether manipulations will be between- or within-participants, etc.)-->
 
#### Stimuli 
 
We assess participants on 230 multiple-choice items sampled from six assessments data visualization literacy. Each item consists of (1) an image of a data visualization or a table alongside (2) a question which should be answered by using information in the image. Items are often categorized using two common categories: *task type*, the type reasoning steps performed by a participant to answer a question, and *graph type*, how the image encode data visually. 

**Wainer** The first test, which we call Wainer, was developed to evaluate children at the third- to fifth-grade level in the United State (Wainer, 1980) and includes 32 items. It uses six questions each categorized as a different task type. All six questions are asked across one table and three unique graphs of a line chart, bar chart, and a polar plot, a type of pie chart. 

**GGR** The second test, which we dub GGR, is a widely used 13-item assessment containing three bar plots, three line plots, as well as an icon array and pie chart (Galesic & Garcia-Retamero, 2011). The test was designed to probe a compact hierarchy of abstract abilities, progressing from "reading the data" to "reading between the data" to "reading beyond the data". Originally, nine of the test items required a numerical response and four of them were multiple choice, however, to keep consisted with other assessment items, we selected multiple-choice choice items by selecting the top 4 most frequent responses for the numerical questions from a prior study (Brockbank et al. 2025).

**BRBF** The fourth test, which we call BRBF (Boy et al., 2014), consists of 60 bar chart images, 60 scatter plot images, 120 line graphs images, 48 tables. All items were cover by six task types: maximum extrema, minimum extrema, intersection, variation, average, and comparison; with each combination of task and graph type having least two unique questions, five images of charts, one image of a table. We create a subset of 48 items which represent each unique question, task type, and graph type used in the assessment to reduce to total number of items while maintaing items across different categories mentioned in the test.

**VLAT** The Visualization Literacy Assessment Test (VLAT) is an influential 53-item assessment containing 12 chart images (Lee et al., 2016) generated from unique real-world data sources, each of a unique graph type:  line chart, bar chart, stacked bar chart, normalized stacked bar chart, pie chart, histogram, scatter plot, bubble chart, area chart, stacked area chart, choropleth map, and tree map. It also groups question into 6 task types: retrieving values, finding extrema, finding anomalies, making comparisons, determining ranges, finding correlations & trends, and finding clusters. 

**CALVI** The Critical Thinking Assessment for Literacy in Visualizations (CALVI), is a 60-item test assessment that contains 45 trick items and 15 standard items (Ge et al., 2023). It follows the design of VLAT, consisting of a subset of tasks types: retrieve value, find trends & correlations, find extremum, make comparisons, make predictions, aggregate values; and a subset of graph types: line chart, bar chart, stacked bar chart, normalized stacked bar chart, pie chart, scatter plot, area chart, stacked area chart, and choropleth map. It also groups question into 6 task types: retrieving values, finding extrema, finding anomalies, making comparisons, determining ranges, finding correlations and trends, and finding clusters. 


#### Task procedure

We evalulate all participants on items from all six assessments. Since answering all 230 items in a continous session may lead to mental fatigue leading to accuracy which is not reflective of the participant's skill, we assign every participant a subset consisting of 46 item (20% of the total stimuli set) stratifying within tests, graph types, and task types. Each partcipiant is additionally given five practice items at the start of the study, consisting of fourth-grade math problem sample from The Nation's Report Card assessment items. These items must be sucessfuly answered in sucession in order to progress to the main study and must start over upon failing one. 

Items from the same assessment are presented in blocks, with participants being given 60 seconds to answer every item, with an untimed break after every block. Upon submitting a response, a message revals the correctness of their response.

###   Measured variables

We record participant response, response times, and selection of any multiple-choice response option selected during each round.
We futher collect demographic information on: highest academic degree attained, number of math courses previously completed, comfort level on reading graphs, and color vision deficiency.

## Sampling Plan
###   Data collection procedure

We plan to recurit participants through the Prolific crowdsourcing platform.
 
###   Sampling procedure 
The target sample size will be 400 participants, allowing us to obtain 80 responses for each item in the stimuli set. Data collection will be stopped after the planned number of participants has been recorded.

<!-- indicate your target sample size and why that is your target (might be based in past research, for example) -->
<!-- ###   Stopping rule -->
<!-- specify how you will determine when to stop data collection -->

## Analysis Plan
###  Data exclusion criteria
<!-- How will you determine which data points or samples (if any) to exclude from your analyses? How will outliers be handled? Will you use any awareness or attention check? -->

In order to exclude participants who employ autonomous agents to complete the study, we exclude all participants which retry to paractice round 3 times. Participant will also be excluded if they use excessively verbose responses which appear to make use of generative models such as ChatGPT.

###  Handling missing data

Data for participants which did not complete the final study not be included in the planned analysis.

### Planned analyses

For all analyses, we use mixed-effects regression implemented in R using the `lme4` package. To evaluate competing models, we will use 5-fold cross-validation, stratifying folds across tests, graph types, and task types to preserve the nested structure of our data.



##### 1. What is the relationship between prior math experience and item accuracy?
We categorize prior math courses completed into three bins based on participant response frequency. For example: 0 courses taken, 1-3 courses taken, and 4+ courses taken. Using these bins, we fit a logistic regression model at the item level, with item responses (correct or incorrect) as the dependent variable and the math course count bins as the independent variable. We will compare this model to a base model which accounts for participants and items as random effects using a Likelihood Ratio Test.

base_model <- glmer(
    accuracy ~ 1 + (1 | item_id) + (1 | participant_id),
    family = "binomial",
    data = data
)

math_course_binned_model <- glmer(
    accuracy ~ 1 + math_course_count_bin + (1 | item_id) + (1 | participant_id),
    family = "binomial",
    data = test_data_derived
)

##### 2. How do participants perform across different top-down categories?

To analyze performance, we follow an estimation approach to statistical reporting focusing on reporting effect sizes and interval estimates. We will visualize point and interval estimates based on item accuracy to draw inferences. Effects will be estimated using the percentile bootstrap method across items to obtain 95% confidence intervals.

We will also compare different top down categories using the Likelihood Ratio Test with the base model below.
base_model <- glmer(
    accuracy ~ 1 + (1 | item_id),
    family = "binomial",
    data = data
)

##### 2a. What is the relationship between different tests and overall accuracy?
To evaluate whether different tests lead to differences in performance, we will visualize point and interval estimates across tests, alongside a scatterplot representing individual item accuracy on each test.
We will also compare the base model to a model that includes test type as a fixed effect (as shown below).
base_model <- glmer(
    accuracy ~ 1 + test_type + (1 | item_id),
    family = "binomial",
    data = data
)

##### 2b. What is the relationship between different item modalities and overall accuracy?
To evaluate whether different modalities (tables vs. data visualizations) lead to differences in performance, we will visualize point and interval estimates across the tests, alongside a scatterplot representing individual item accuracy on each modality.
We will compare the base model to a model that includes encoding type as a fixed effect (as shown below).
base_model <- glmer(
    accuracy ~ 1 + encoding_type + (1 | item_id),
    family = "binomial",
    data = data
)

##### 2c. What is the relationship between different item graph types and overall accuracy?
To evaluate whether different graph types (e.g., bar chart, scatter plot, etc.) lead to differences in performance, we will visualize point and interval estimates across the tests, alongside a scatterplot representing individual item accuracy on each graph type. Since there may be disagreements between tests within the same graph type, we will also examine the interaction between test type and graph category.
We will compare the base model to a model that includes graph type as a fixed effect (as shown below).
base_model <- glmer(
    accuracy ~ 1 + graph_type * test_type + (1 | item_id),
    family = "binomial",
    data = data
)


##### 2d. What is the relationship between different item task types and overall accuracy?
To evaluate whether different task types (e.g., retrieve value, find extremum, etc.) lead to differences in performance, we will visualize point and interval estimates across the tests, alongside a scatterplot representing individual item accuracy on each task type. Since there may be disagreements between tests within the same task type, we will also examine the interaction of test type.
We will compare the base model to a model that includes graph type as a fixed effect (as shown below).
base_model <- glmer(
    accuracy ~ 1 + task_type * test_type + (1 | item_id),
    family = "binomial",
    data = data
)


##### 3. Explaining Error Patterns

##### 3a. How well do different factor-based models predict individual participant error patterns?

In order to visualize how ho


##### 3b. How well do factors obtained through factor-based models recover the groupings of items used in existing top-down categories?

Let us define a coherence score for each "top-down" feature value, such that "0" is minimally coherent and "1" is maximally coherent. This score ought to be "1" when all of the items that are "supposed" to belong to that "top-down" feature value (e.g., all the items that make use of bubble charts) have been assigned to the same factor. This score ought to be minimized ("0") when the items are uniformly dispersed across the different factors. 

Thus we are looking for measures of "concentration" or "dispersion" that are well defined for  discrete variables. There are a bunch of these that are possible to use, but we can start with some of the most widely used ones that are appropriate:
Simpson's diversity index (kinda classical/textbook vibes, so it's not like probably the optimal metric, but it gets the job done)
Entropy (really theoretically nice; acts kinda weird under bootstrapping so… :\ )
Gini index

We compute these measures as-is. We also compute a "normalized" version of them such that it is 0 when uniform and 1 when all items are contained by a single factor. 

Then we rank the values of each "top-down" feature according to this "coherence score." (For each top-down feature.) We can then name-check the ones near the top vs. the ones near the bottom. 

[With respect to our power analysis subplot] Let's compare the ranking we get under missing data vs. ranking we get when we have all the data. 


##### 3c. What is the relationship between different heuristic feature values

What we want: A measure of association between heuristic features. 

Let's start with constructing an "adjacency matrix" visualization. It is square. 
K feature values x K features values.

Two ways to do it:
Using the raw factor loadings
Using the factor group assignments (discretized)

Under raw factor loadings: We could take the average factor loading vector (this is probably weird, but we can try it) across items, for a given heuristic feature value. (E.g., so if there are 5 bubble chart items, each with its own 3-element factor loading vector, we're averaging within-factor across the 5 items, to end up with a final 3-element factor loading vector that "summarizes" the factor loadings for that heuristic feature value.) Then, we can compute how similar those average factor loading vectors are between different feature values. What this will give us at the end is a way of computing the similarity between any two feature values… so that we can construct a similarity matrix between feature values. 

Under the factor group assignments: Each heuristic feature value induces a <f1, f2, f3> vector of counts, such that sum over this vector = the number of items belonging to that heuristic feature value. And each element represents how many items have been assigned to a particular factor. You can then normalize these counts so that it is a relative frequency distribution (sums to 1, nice to work with). You can take this normalized vector and then also compute how similar it is to a different normalized vector — this reflects "how similar the factor assignments are for two different categories of item — e.g., bubble chart ← → scatter plot, bubble chart ← → pie chart). This can also yield a similarity matrix that we can look at. 

