-- Where a brand's cost figures came from (B-1): the kind of source and the snippet that backs them.
-- One source per brand: all of a brand's figures come from the single page in cost_source_url.
-- Not enforced as "required when a cost is set" here (the pipeline validates that), so existing rows still migrate.
ALTER TABLE brands
    ADD COLUMN cost_source_type text CHECK (cost_source_type IN ('official', 'media', 'blog')),
    ADD COLUMN cost_quoted_text text;
