import random, math
import pandas as pd
from .recommender import MovieRecommender

def evaluate_holdout(ratings, movies, test_fraction=0.2, seed=42, min_common=1):
    rng=random.Random(seed)
    train_parts=[]; test_rows=[]
    for uid, group in ratings.groupby("user_id"):
        rows=group.to_dict("records")
        if len(rows)<3:
            train_parts.extend(rows); continue
        rng.shuffle(rows)
        n=max(1,min(len(rows)-1,int(len(rows)*test_fraction)))
        test_rows.extend(rows[:n]); train_parts.extend(rows[n:])
    train=pd.DataFrame(train_parts,columns=ratings.columns)
    test=pd.DataFrame(test_rows,columns=ratings.columns)
    model=MovieRecommender(train,movies,min_common=min_common)
    details=[]
    for row in test.to_dict("records"):
        pred=model.predict_rating(int(row["user_id"]),int(row["movie_id"]))
        if pred is not None:
            details.append({"user_id":row["user_id"],"movie_id":row["movie_id"],"actual":row["rating"],"predicted":pred,"absolute_error":abs(row["rating"]-pred)})
    if not details: return {"count":0,"mae":0,"rmse":0,"details":pd.DataFrame()}
    d=pd.DataFrame(details)
    mae=float(d.absolute_error.mean())
    rmse=math.sqrt(float(((d.actual-d.predicted)**2).mean()))
    return {"count":len(d),"mae":mae,"rmse":rmse,"details":d}
