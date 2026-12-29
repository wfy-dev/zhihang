from __future__ import annotations
from io import BytesIO
from pathlib import Path

import logging
import re
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from .models import EducationItem, ProjectItem, ResumeProfile

# 配置日志
logger = logging.getLogger(__name__)

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_PATTERN = re.compile(r"(?:\+?86[-\s]?)?(1[3-9]\d{9})")
CITY_PATTERN = re.compile(r"(?:现居地|所在城市|意向城市|城市)[:：\s]*([^\s,，；;]+)")
ROLE_PATTERN = re.compile(r"(?:求职意向|目标岗位|应聘岗位)[:：\s]*([^\n\r,，；;]+)")
SALARY_PATTERN = re.compile(
    r"(?:期望薪资|薪资期望)[:：\s]*([^\n\r,，；;]+)|((?:\d{1,2}k|\d{4,6})\s*[-~—到]\s*(?:\d{1,2}k|\d{4,6})|面议)",
    re.IGNORECASE,
)

SKILL_SEPARATORS = r"[、,，/|；;·\s]+"
SKILL_HINTS = (
    "python",
    "java",
    "go",
    "c++",
    "javascript",
    "typescript",
    "vue",
    "react",
    "spring",
    "mysql",
    "postgresql",
    "redis",
    "docker",
    "kubernetes",
    "算法",
    "机器学习",
    "深度学习",
)
PROFILE_HINT_WORDS = ("姓名", "电话", "邮箱", "求职", "教育", "项目", "技能", "简历", "resume")
# 支持的文件格式（文本+图片）
SUPPORTED_RESUME_EXTENSIONS = {'.txt', '.md', '.pdf', '.docx', '.jpg', '.jpeg', '.png', '.bmp'}
SUPPORTED_RESUME_EXTENSIONS_TEXT = '、'.join(sorted(SUPPORTED_RESUME_EXTENSIONS))


def decode_resume_bytes(content: bytes) -> str:
    for encoding in ("utf-8", "gbk", "latin-1"):
        try:
            decoded = content.decode(encoding)
            if decoded.strip():
                return decoded
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="ignore")


def extract_resume_text(
    content: bytes,
    source_file_name: str = '',
    content_type: str | None = None,
) -> str:
    file_ext = Path(source_file_name).suffix.lower().strip()
    if file_ext and file_ext not in SUPPORTED_RESUME_EXTENSIONS:
        raise ValueError(f'暂不支持的简历格式：{file_ext}。当前支持 {SUPPORTED_RESUME_EXTENSIONS_TEXT}')

    file_format = _detect_resume_format(file_ext=file_ext, content_type=content_type, content=content)
    
    # 图片文件不需要本地提取文本，会通过百度AI OCR解析
    if file_format == 'image':
        logger.info(f"检测到图片格式（{file_ext}），将使用百度AI智能结构化解析")
        return ""  # 返回空字符串，由main.py中的parse_resume处理
    
    if file_format in {'txt', 'md'}:
        extracted = decode_resume_bytes(content)
    elif file_format == 'pdf':
        extracted = _extract_pdf_text(content)
    elif file_format == 'docx':
        extracted = _extract_docx_text(content)
    else:
        extracted = decode_resume_bytes(content)

    if not extracted.strip():
        raise ValueError('简历内容为空，无法解析。')
    return extracted


def _detect_resume_format(file_ext: str, content_type: str | None, content: bytes) -> str:
    normalized_type = (content_type or '').lower()
    
    # 检查文件扩展名
    if file_ext in {'.txt', '.md', '.pdf', '.docx'}:
        return file_ext[1:]
    
    # 检查图片格式
    if file_ext in {'.jpg', '.jpeg', '.png', '.bmp'}:
        return 'image'
    
    # 通过Content-Type检测
    if 'pdf' in normalized_type or content.startswith(b'%PDF-'):
        return 'pdf'
    
    if 'wordprocessingml.document' in normalized_type:
        return 'docx'
    
    # 检测图片类型
    if any(img_type in normalized_type for img_type in ['image/jpeg', 'image/png', 'image/bmp']):
        return 'image'
    
    # 检测图片魔数（Magic Number）
    if content.startswith(b'\xff\xd8\xff'):  # JPEG
        return 'image'
    if content.startswith(b'\x89PNG\r\n\x1a\n'):  # PNG
        return 'image'
    if content.startswith(b'BM'):  # BMP
        return 'image'
    
    return 'txt'


def _extract_pdf_text(content: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ModuleNotFoundError as exc:
        raise ValueError('当前环境缺少 PDF 解析依赖（pypdf），请先安装 requirements.txt 后重试。') from exc

    try:
        reader = PdfReader(BytesIO(content))
        text_parts: list[str] = []
        for page in reader.pages:
            page_text = page.extract_text() or ''
            if page_text.strip():
                text_parts.append(page_text)
        return '\n'.join(text_parts)
    except Exception as exc:
        raise ValueError('PDF 解析失败，请确认文件未加密且内容可复制。') from exc


def _extract_docx_text(content: bytes) -> str:
    try:
        with ZipFile(BytesIO(content)) as archive:
            document_xml = archive.read('word/document.xml')
    except BadZipFile as exc:
        raise ValueError('DOCX 文件损坏或格式不正确。') from exc
    except KeyError as exc:
        raise ValueError('DOCX 文件结构异常，未找到正文内容。') from exc

    try:
        root = ElementTree.fromstring(document_xml)
    except ElementTree.ParseError as exc:
        raise ValueError('DOCX 文档内容解析失败。') from exc

    namespace = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    text_nodes = root.findall('.//w:t', namespace)
    text_parts = [node.text.strip() for node in text_nodes if node.text and node.text.strip()]
    return '\n'.join(text_parts)


def parse_resume_text(text: str, source_file_name: str = "") -> ResumeProfile:
    """
    简历解析入口函数（飞桨优先 + 本地降级）

    策略：
    1. 首先尝试使用飞桨AI服务进行解析
    2. 如果飞桨服务不可用或返回失败，自动降级到本地规则解析
    3. 记录日志以便监控飞桨服务的可用性

    Args:
        text: 简历文本内容
        source_file_name: 原始文件名（可选）

    Returns:
        标准化的简历数据对象
    """
    # 尝试飞桨解析
    paddle_result = _try_paddle_parse(text, source_file_name)
    
    if paddle_result:
        logger.info(f"✅ 使用飞桨AI解析成功: {source_file_name or 'unknown'}")
        return paddle_result
    
    # 降级到本地解析
    logger.info(f"📝 使用本地规则解析: {source_file_name or 'unknown'} (飞桨已禁用或不可用)")
    return _local_parse_resume(text, source_file_name)


def _try_paddle_parse(text: str, source_file_name: str = "") -> ResumeProfile | None:
    """
    尝试使用飞桨API解析简历

    Args:
        text: 简历文本
        source_file_name: 文件名

    Returns:
        飞桨解析结果，失败返回None
    """
    try:
        from .paddle_service import get_paddle_client
        
        paddle_client = get_paddle_client()
        paddle_result = paddle_client.parse_resume(text, source_file_name)
        
        if paddle_result:
            # 将飞桨响应转换为项目内部格式
            return _convert_paddle_to_profile(paddle_result, source_file_name)
        
        return None
        
    except ImportError as e:
        logger.warning(f"飞桨服务模块未导入: {e}")
        return None
    except Exception as e:
        logger.error(f"飞桨解析异常: {e}", exc_info=True)
        return None


def _convert_paddle_to_profile(paddle_response, source_file_name: str) -> ResumeProfile:
    """
    将飞桨API响应转换为项目内部ResumeProfile格式

    Args:
        paddle_response: 飞桨API返回的标准化响应
        source_file_name: 文件名

    Returns:
        转换后的简历对象
    """
    # 构建教育经历列表
    educations = []
    for edu_data in paddle_response.educations:
        educations.append(EducationItem(
            school=edu_data.get('school', ''),
            degree=edu_data.get('degree', ''),
            major=edu_data.get('major', ''),
            start_date=edu_data.get('start_date', ''),
            end_date=edu_data.get('end_date', '')
        ))

    # 构建项目经历列表
    projects = []
    for proj_data in paddle_response.projects:
        projects.append(ProjectItem(
            name=proj_data.get('name', ''),
            role=proj_data.get('role', ''),
            highlights=proj_data.get('highlights', '')
        ))

    return ResumeProfile(
        name=paddle_response.name or "",
        phone=paddle_response.phone or "",
        email=paddle_response.email or "",
        city=paddle_response.city or "",
        target_role=paddle_response.target_role or "",
        target_salary=paddle_response.target_salary or "",
        skills=paddle_response.skills or [],
        educations=educations,
        projects=projects,
        raw_text=paddle_response.raw_text or "",
        source_file_name=source_file_name
    )


def _local_parse_resume(text: str, source_file_name: str = "") -> ResumeProfile:
    """
    本地规则解析器（降级方案）

    使用正则表达式和启发式规则提取简历信息

    Args:
        text: 简历文本
        source_file_name: 文件名

    Returns:
        本地解析的简历对象
    """
    normalized_text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in normalized_text.split("\n") if line.strip()]

    name = _extract_name(lines)
    email = _extract_first_match(EMAIL_PATTERN, normalized_text)
    phone = _extract_first_match(PHONE_PATTERN, normalized_text)
    city = _extract_group(CITY_PATTERN, normalized_text)
    target_role = _extract_group(ROLE_PATTERN, normalized_text)
    target_salary = _extract_salary(normalized_text)
    skills = _extract_skills(lines, normalized_text)
    educations = _extract_educations(lines)
    projects = _extract_projects(lines)

    return ResumeProfile(
        name=name,
        phone=phone,
        email=email,
        city=city,
        target_role=target_role,
        target_salary=target_salary,
        skills=skills,
        educations=educations,
        projects=projects,
        raw_text=normalized_text[:12000],
        source_file_name=source_file_name,
    )


def _extract_name(lines: list[str]) -> str:
    """
    提取姓名的增强版函数
    
    策略：
    1. 优先从简历头部（前8行）查找纯中文名字
    2. 排除包含关键词的行（如"电话"、"邮箱"等）
    3. 支持2-4个字符的中文姓名
    4. 如果第一行很短且是纯中文，很可能是姓名
    """
    # 首先检查第一行（简历通常第一行就是姓名）
    if lines:
        first_line = lines[0].strip()
        # 如果第一行很短（2-6字符）且主要是中文，很可能是姓名
        if 2 <= len(first_line) <= 6:
            # 只保留中文字符和点号
            cleaned = re.sub(r"[^\u4e00-\u9fa5·]", "", first_line)
            if 2 <= len(cleaned) <= 4:  # 中文姓名通常2-4个字
                return cleaned
    
    # 遍历前8行查找姓名
    for line in lines[:8]:
        if len(line) > 24:
            continue
        
        lower_line = line.lower()
        # 排除包含关键词的行
        if any(word.lower() in lower_line for word in PROFILE_HINT_WORDS):
            continue
        
        # 清理非中文字符
        cleaned = re.sub(r"[^A-Za-z\u4e00-\u9fa5·\s]", "", line).strip()
        
        # 检查是否是纯中文或中英文混合的名字
        chinese_chars = re.findall(r"[\u4e00-\u9fa5]", cleaned)
        if len(chinese_chars) >= 2 and len(chinese_chars) <= 4:
            # 返回清理后的名字
            name = ''.join(chinese_chars)
            if 2 <= len(name) <= 4:
                return name
    
    return ""


def _extract_first_match(pattern: re.Pattern[str], text: str) -> str:
    match = pattern.search(text)
    if not match:
        return ""
    for group in match.groups():
        if group:
            return group.strip()
    return match.group(0).strip()


def _extract_group(pattern: re.Pattern[str], text: str) -> str:
    match = pattern.search(text)
    if not match:
        return ""
    value = next((group for group in match.groups() if group), "")
    return value.strip()


def _extract_salary(text: str) -> str:
    match = SALARY_PATTERN.search(text)
    if not match:
        return ""
    values = [group for group in match.groups() if group]
    if values:
        return values[0].strip()
    return match.group(0).strip()


def _extract_skills(lines: list[str], text: str) -> list[str]:
    skill_candidates: list[str] = []
    for line in lines:
        if any(keyword in line for keyword in ("技能", "Skill", "skill", "技术栈", "Tech")):
            parts = re.split(SKILL_SEPARATORS, line)
            skill_candidates.extend(parts)

    text_lower = text.lower()
    for hint in SKILL_HINTS:
        if hint in text_lower:
            skill_candidates.append(hint)

    cleaned: list[str] = []
    seen: set[str] = set()
    for item in skill_candidates:
        normalized = item.strip().strip(":：")
        if not normalized:
            continue
        if normalized.lower() in {"技能", "skill", "skills", "技术栈"}:
            continue
        key = normalized.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(normalized)

    return cleaned[:20]


def _extract_educations(lines: list[str]) -> list[EducationItem]:
    """
    提取教育经历的增强版函数
    
    支持格式：
    - 贵州大学 本科 软件工程 2021-09 ~ 2025-06
    - 相关课程：数据结构、算法设计、操作系统...
    """
    education_lines = [
        line for line in lines if re.search(r"(大学|学院|学校|University|College|本科|硕士|博士|大专)", line, re.IGNORECASE)
    ]
    educations: list[EducationItem] = []
    
    for i, line in enumerate(education_lines[:5]):
        # 提取学校名称
        school_match = re.search(r"([A-Za-z\u4e00-\u9fa5·\s]{2,}(大学|学院|University|College))", line, re.IGNORECASE)
        
        # 提取学历
        degree_match = re.search(r"(本科|硕士|博士|大专|学士|Master|Bachelor|PhD)", line, re.IGNORECASE)
        
        # 提取专业
        major_match = re.search(r"(?:专业|major)[:：\s]*([A-Za-z\u4e00-\u9fa5·\s]{2,20})", line, re.IGNORECASE)
        
        # 提取日期
        date_matches = re.findall(r"(20\d{2}[./-]?(?:0?[1-9]|1[0-2])?)", line)
        start_date = date_matches[0] if len(date_matches) > 0 else ""
        end_date = date_matches[1] if len(date_matches) > 1 else ""
        
        # 尝试从下一行提取课程信息
        courses = []
        if i + 1 < len(lines):
            next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
            # 检查下一行是否包含"相关课程"或"课程"
            if "相关课程" in next_line or "课程" in next_line:
                # 提取冒号后的内容
                course_match = re.search(r"(?:相关课程|课程)[:：]\s*(.+)", next_line)
                if course_match:
                    course_text = course_match.group(1).strip()
                    # 按顿号、逗号分隔课程
                    courses = [c.strip() for c in re.split(r"[、,，]", course_text) if c.strip()]
        
        educations.append(
            EducationItem(
                school=school_match.group(1).strip() if school_match else "",
                degree=degree_match.group(1).strip() if degree_match else "",
                major=major_match.group(1).strip() if major_match else "",
                start_date=start_date,
                end_date=end_date,
                courses=courses,
            )
        )
    
    return educations


def _extract_projects(lines: list[str]) -> list[ProjectItem]:
    project_lines = [line for line in lines if re.search(r"(项目|Project|负责|职责)", line, re.IGNORECASE)]
    projects: list[ProjectItem] = []
    for line in project_lines[:5]:
        title = line
        if "：" in line:
            title = line.split("：", maxsplit=1)[-1].strip() or line
        elif ":" in line:
            title = line.split(":", maxsplit=1)[-1].strip() or line
        projects.append(
            ProjectItem(
                name=title[:40],
                role="",
                highlights=line[:120],
            )
        )
    return projects
