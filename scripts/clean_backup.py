
import re

file_path = "infra/backup.sql"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Remove table-level collation
content = re.sub(r'COLLATE=utf8mb4_general_ci', '', content)
# Remove column-level collation
content = re.sub(r'COLLATE utf8mb4_general_ci', '', content)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Cleaned backup.sql")
