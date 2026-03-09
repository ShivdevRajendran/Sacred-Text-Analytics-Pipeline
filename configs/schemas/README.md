schema_version (string)
verse_id (string, unique)
text_id (string) <work>_<edition_or_translator>_<source>
tradition (string) 
source_system (string) 
source_uri (string nullable ok) 
ingested_at (timestamp) 
section_type (string) 
section_id (string) 
section_num (int nullable ok) 
section_title (string nullable ok) 
verse_num (int nullable ok) 
speaker (string nullable ok) 
text (string non-empty)

Derived: 
char_count (int) 
word_count (int) 
line_count (int) 
has_speaker (boolean)


root
 |-- chapter_num: integer (nullable = true)
 |-- chapter_title: string (nullable = true)
 |-- stanza_num: integer (nullable = true)
 |-- speaker: string (nullable = true)
 |-- text: string (nullable = true)
 |-- verse_id: string (nullable = true) 
 |-- stanza_id: string (nullable = true) (only for gita)