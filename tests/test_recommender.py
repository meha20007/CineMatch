from utils.data import demo_data
from math_engine.recommender import MovieRecommender
from ds.topk import top_k

def test_identical_vector_similarity_is_one():
    users,movies,ratings=demo_data()
    # Directly test core vector math.
    assert MovieRecommender.dot([1,2,3],[1,2,3])==14
    assert round(MovieRecommender.norm([3,4]),5)==5

def test_top_k():
    data=[{"score":2},{"score":9},{"score":5}]
    assert [x["score"] for x in top_k(data,2,key=lambda x:x["score"])]==[9,5]

def test_recommender_runs():
    users,movies,ratings=demo_data()
    model=MovieRecommender(ratings,movies)
    sim,count=model.cosine_similarity(1,2)
    assert count>=0
    recs=model.recommend(1,5)
    assert len(recs)<=5


def test_min_common_ignores_tiny_overlaps():
    import pandas as pd
    ratings = pd.DataFrame([(1, 1, 5), (1, 2, 1), (2, 1, 5), (2, 2, 1), (2, 3, 4)],
                           columns=["user_id", "movie_id", "rating"])
    movies = pd.DataFrame({"movie_id": [1, 2, 3], "title": list("abc"), "genres": ["x"] * 3})
    assert MovieRecommender(ratings, movies).cosine_similarity(1, 2)[0] > 0.9           # default: textbook
    strict = MovieRecommender(ratings, movies, min_common=3)
    assert strict.cosine_similarity(1, 2) == (0.0, 2)                                    # only 2 films in common
