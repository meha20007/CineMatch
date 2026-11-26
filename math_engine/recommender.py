import math
import pandas as pd
from ds.topk import top_k

class MovieRecommender:
    def __init__(self, ratings, movies, min_common=1):
        # min_common: two viewers must have rated at least this many films in common before their
        # similarity counts. 1 keeps the textbook behaviour; a larger value avoids "100% similar"
        # from a single shared film when the data is sparse.
        self.min_common=max(1,int(min_common))
        self.ratings=ratings.copy()
        self.movies=movies.copy()
        self.user_means=self.ratings.groupby("user_id").rating.mean().to_dict()
        self.user_items={}
        self.item_users={}
        for row in self.ratings.itertuples(index=False):
            self.user_items.setdefault(int(row.user_id),{})[int(row.movie_id)]=float(row.rating)
            self.item_users.setdefault(int(row.movie_id),{})[int(row.user_id)]=float(row.rating)

    @staticmethod
    def dot(a,b):
        return sum(x*y for x,y in zip(a,b))

    @staticmethod
    def norm(a):
        return math.sqrt(sum(x*x for x in a))

    def common_movie_ids(self,u,v):
        return sorted(set(self.user_items.get(u,{})) & set(self.user_items.get(v,{})))

    def common_centered_vectors(self,u,v):
        ids=self.common_movie_ids(u,v)
        mu=self.user_means.get(u,0); mv=self.user_means.get(v,0)
        return ([self.user_items[u][i]-mu for i in ids],
                [self.user_items[v][i]-mv for i in ids])

    def cosine_similarity(self,u,v):
        a,b=self.common_centered_vectors(u,v)
        if not a: return 0.0,0
        if len(a)<self.min_common: return 0.0,len(a)
        na,nb=self.norm(a),self.norm(b)
        if na==0 or nb==0: return 0.0,len(a)
        return self.dot(a,b)/(na*nb),len(a)

    def compare_user_similarity(self,u):
        rows=[]
        for v in self.user_items:
            if v==u: continue
            ids=self.common_movie_ids(u,v)
            if not ids: continue
            a,b=self.common_centered_vectors(u,v)
            cosine,_=self.cosine_similarity(u,v)
            # Plain Euclidean distance on mean-centred common-rating vectors.
            distance=math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
            distance_similarity=1/(1+distance)
            rows.append({"other_user":v,"common_movies":len(ids),"cosine_similarity":cosine,
                         "euclidean_distance":distance,"distance_based_similarity":distance_similarity})
        return pd.DataFrame(rows).sort_values("cosine_similarity",ascending=False) if rows else pd.DataFrame()

    def predict_rating(self,u,movie_id):
        if u not in self.user_means: return None
        numerator=0.0; denominator=0.0
        for v,rating in self.item_users.get(movie_id,{}).items():
            if v==u: continue
            sim,_=self.cosine_similarity(u,v)
            if sim==0: continue
            numerator += sim*(rating-self.user_means[v])
            denominator += abs(sim)
        if denominator==0: return None
        prediction=self.user_means[u]+numerator/denominator
        return max(0.5,min(5.0,prediction))

    def recommend(self,u,n=5):
        seen=set(self.user_items.get(u,{}))
        candidates=[]
        for movie in self.movies.itertuples(index=False):
            mid=int(movie.movie_id)
            if mid in seen: continue
            pred=self.predict_rating(u,mid)
            if pred is not None:
                candidates.append({"movie_id":mid,"title":movie.title,"genres":movie.genres,
                                   "predicted_rating":round(pred,3),
                                   "supporting_users":len(self.item_users.get(mid,{}))})
        return pd.DataFrame(top_k(candidates,n,key=lambda x:x["predicted_rating"]))
