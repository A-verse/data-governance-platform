select cast(tagId as integer) as tag_id, trim(tag) as tag_name
from {{ ref('genome_tags') }}
