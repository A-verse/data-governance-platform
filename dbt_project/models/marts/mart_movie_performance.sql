select
    m.movie_id,
    m.movie_title,
    m.genres,
    count(r.rating) as rating_count,
    round(avg(r.rating), 3) as average_rating,
    count(distinct r.user_id) as unique_raters
from {{ ref('dim_movies') }} m
left join {{ ref('fct_ratings') }} r using (movie_id)
group by m.movie_id, m.movie_title, m.genres
