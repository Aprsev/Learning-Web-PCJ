import sqlite3
conn = sqlite3.connect('pylearn.db')
c = conn.cursor()

# 强制将 file_path 以 .c 结尾的题目语言设为 c
c.execute("UPDATE problems SET language='c' WHERE file_path LIKE '%.c'")
print(f"Fixed C problems: {c.rowcount}")

# 强制将 file_path 以 .java 结尾的题目语言设为 java
c.execute("UPDATE problems SET language='java' WHERE file_path LIKE '%.java'")
print(f"Fixed Java problems: {c.rowcount}")

conn.commit()
conn.close()