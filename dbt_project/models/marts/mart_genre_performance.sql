with movie_genres as (
    select movie_id, unnest(genre_array) as genre
    from {{ ref('dim_movies') }}
    where genres <> '(no genres listed)'
), genre_ratings as (
    select g.genre, r.rating
    from movie_genres g
    join {{ ref('fct_ratings') }} r using (movie_id)
)
select
    genre,
    count(*) as rating_count,
    round(avg(rating), 3) as average_rating
from genre_ratings
group by genre
