Assigment 

for setup install the requirements  file "pip install -r requirements.txt"

Data cleaning and null handling:
-missing unit pice was handled by using the median price of products using only other products with the sam sku within the same month at other stoes if that critera isnt met the previous year is checked 

-zero units sold was flagged to comply with the "dont invent sales" rules and to comply with any busniess logic of why the sales could be reported as zero 



insights and observations:
-a high percentage of revenue was attrbuited to bulk products 
-spring show as the highest demand


Modeling and data preprocessing:
-rows with the zero flag row was removed 
-every month in each year is label encoded 
-one hot encoding was applied for catagerical data
-train test split was applied chronlogically where test include the last three months of the last year april may and june
-promotions were excluded due to possible data leakage 

-basline was calculaed using the average
-used mean absoulte error to compare 
-models are saved in the folder
-tree based models showed a higher error rate that linear regression 
-why is the could be wrrong: limited history
                             assuming the relationship between the data points is linear   


How to run:
-notebook: open Part_A-B.ipynb and Run All
-insights: python3 part_C.py 2025-02 HAIL   (city optional, period format YYYY-MM)
-tests: python3 part_C.py test
-example outputs: outputs/insights_normal.json and outputs/insights_empty.json
-no LLM is used not needed in this use case
AI tools: 
some busniess insights we explained using AI tools 