select
    cast(movieId as integer) as movie_id,
    trim(title) as movie_title,
    trim(genres) as genres,
    string_split(trim(genres), '|') as genre_array
from {{ ref('movies') }}
