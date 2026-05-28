[text](https://dahldoescards.substack.com/p/stats-that-predict-mlb-success)
Mitchell (2014-2018), Anderson (2019), Carleton (2007)

This project is a collection of previous MLB data being used in collaboration with some research findings done by professionals (research I didn't want to do myself), thank you to DAHL on dahldoescards.substack.com for providing a lot of the research reviewing. 

I am using the data they found on each statistical predictor to find some of my personal favorite picks in the following seasons. 

**How to Access**

1. source venv/bin/activate
2. python main/setup/pull_all_data.py || python main/setup/pull_broken.py
3. python main/Single_batter_dataset.py || python main/pull_active_rosters.py
4. python main/model_training.py
5. python Visualization.py

6. View png image created

**Results**

- By tweaking the bounds of the model, I used the parameters:
    1. Number of Estimators = 750
    2. Learning Rate = 0.005
    3. Max Tree Depth = 6
    4. Subsample = 0.8
    5. Column Samples by Tree = 0.4
    -- To get within around 0.06 of the players actual OPS

This was able to accurately predict some of the player trends we saw this year based entirely on fundamentals like Average Exit Velocity and rate stats

Overall:
    Biggest Progressors:
        1. Ben Rice
        2. Jordan Walker
    Biggest Regressors:
        1. Cal Raleigh
        2. Aaron Judge

The model was able to more accurately predict the return back to earth for a lot of the more productive hitting catchers from last season. Miguel Amaya, Joey Loperfido,  Jonathan Aranada, and especially Cal Raleigh were all above league average OPS numbers in 2025, and the model correctly predicted that each of them would return to league average or below.

Additionally, players like Aaron Judge and Shohei Ohtani that posted some historic seasons in terms of OPS are both predicted to return to more appropriate (yet still league leading) numbers.

Some limitations:
- Based purely on the data I was using, the model favored a lot of players that had abysmal seasons in terms of OPS in 2025. 
- Several players that were replaced for the 2026 season were put in the big progressors section, simply because players with those OPS numbers before would be taken off of active rosters before getting significant plate appearances.
- Because there is so much randomness in this sport, for most players projected to succeed, the margin of error is generally greater than their projected improvement from the previous year. 