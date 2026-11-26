# Project 18: Cosine-Similarity Recommender – Report Outline

1. **Problem statement and real-world context**
   - Explain information overload in movie platforms.
   - State the objective: recommend unseen movies from similar users' rating patterns.

2. **Mathematical model**
   - User-item rating matrix.
   - Per-user mean rating.
   - Mean-centred rating vectors.
   - Dot product, Euclidean norm and cosine similarity:
     `sim(u,v) = dot(x_u, x_v) / (norm(x_u) * norm(x_v))`
   - State how co-rated items and missing ratings are handled.

3. **Algorithms and explanation**
   - Mean-centering.
   - Cosine similarity.
   - Similarity-weighted rating prediction.
   - Top-k selection using a min-heap.

4. **Database design**
   - Users(user_id)
   - Movies(movie_id, title, genres)
   - Ratings(user_id, movie_id, rating)
   - Recommendations(user_id, movie_id, predicted_rating, created_at)
   - Add an ER diagram and sample SQL queries.

5. **Data structures and complexity**
   - Hash maps for user/movie rating lookup.
   - Heap for top-k recommendations.
   - Discuss time and space complexity using measured dataset sizes.

6. **Results and validation**
   - Top five recommendations for at least five users.
   - Holdout evaluation with MAE and RMSE.
   - Compare cosine similarity with plain Euclidean distance.
   - Discuss limitations, including cold-start and sparse ratings.

7. **Linear Algebra concept map**
   - Connect vectors, dot product, norms, cosine similarity and matrices to code modules.

8. **Team contributions and references**
   - Record actual work done by each member.
   - Cite MovieLens and other sources used.
