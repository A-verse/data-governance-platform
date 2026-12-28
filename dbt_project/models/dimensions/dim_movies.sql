select
    m.movie_id,
    m.movie_title,
    m.genres,
    m.genre_array,
    l.imdb_id,
    l.tmdb_id
from {{ ref('stg_movies') }} m
left join {{ ref('stg_links') }} l using (movie_id)
