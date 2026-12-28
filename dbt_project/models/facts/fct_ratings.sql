select user_id, movie_id, rating, rated_at
from {{ ref('stg_ratings') }}
where rating between 0.5 and 5.0
