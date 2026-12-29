import re

# 修复test_resume.py
with open('test_resume.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 替换错误的API路径
content = content.replace('"/resumes"', '"/api/resume/list"')
content = content.replace('"/resumes/upload"', '"/api/resume/profile"')
content = content.replace('"/resume/parse"', '"/api/resume/parse"')

with open('test_resume.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ test_resume.py 路径已修复')

# 修复test_job.py  
with open('test_job.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('"/jobs/search"', '"/api/jobs/search"')
content = content.replace('"/jobs/"', '"/api/jobs/"')

with open('test_job.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ test_job.py 路径已修复')
