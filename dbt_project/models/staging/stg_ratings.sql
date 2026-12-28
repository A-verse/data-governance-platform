select
    cast(userId as integer) as user_id,
    cast(movieId as integer) as movie_id,
    cast(rating as double) as rating,
    to_timestamp(cast(timestamp as bigint)) as rated_at
from {{ ref('ratings') }}
