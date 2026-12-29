"""
百度AI智能结构化解析服务客户端

提供与百度AI开放平台的智能结构化API集成，支持从图片/PDF中提取简历结构化信息。
当API服务不可用时，自动降级到本地解析器。
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any, Optional

import httpx
from pydantic import BaseModel

# 配置日志
logger = logging.getLogger(__name__)


class PaddleConfig:
    """百度AI API配置"""
    # API端点
    BASE_URL = "https://aip.baidubce.com"
    TOKEN_ENDPOINT = "/oauth/2.0/token"
    
    # 智能结构化API（用于简历解析）
    # 可以智能提取图片/PDF中的字段结构化信息，返回key-value对
    SMART_STRUCT_ENDPOINT = "/rest/2.0/ocr/v1/smart_struct"
    
    # 应用凭证（从环境变量读取）
    APP_ID = os.getenv("PADDLE_APP_ID", "")
    API_KEY = os.getenv("PADDLE_API_KEY", "")
    SECRET_KEY = os.getenv("PADDLE_SECRET_KEY", "")
    
    # 是否启用百度智能结构化解析
    ENABLE_SMART_STRUCT = True  # 启用智能结构化解析

    # 超时配置（秒）
    REQUEST_TIMEOUT = 30  # OCR处理可能需要更长时间
    TOKEN_CACHE_DURATION = 29 * 24 * 3600  # Access Token有效期约29天，提前1天刷新


class TokenCache:
    """Access Token缓存"""
    _token: Optional[str] = None
    _expires_at: float = 0

    @classmethod
    def get_token(cls) -> Optional[str]:
        """获取有效的Access Token"""
        if cls._token and time.time() < cls._expires_at:
            return cls._token
        return None

    @classmethod
    def set_token(cls, token: str, expires_in: int):
        """设置Access Token并计算过期时间"""
        cls._token = token
        # 提前1小时过期，避免边界情况
        cls._expires_at = time.time() + expires_in - 3600


class ResumeParseResponse(BaseModel):
    """飞桨简历解析响应模型"""
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    target_role: Optional[str] = None
    target_salary: Optional[str] = None
    skills: list[str] = []
    educations: list[dict[str, Any]] = []
    projects: list[dict[str, Any]] = []
    work_experiences: list[dict[str, Any]] = []
    raw_text: Optional[str] = None


class PaddleClient:
    """飞桨API客户端"""

    def __init__(self, config: PaddleConfig = None):
        self.config = config or PaddleConfig()
        self._http_client: Optional[httpx.Client] = None

    def _get_http_client(self) -> httpx.Client:
        """获取HTTP客户端（单例模式）"""
        if self._http_client is None:
            import os
            
            # 尝试从环境变量读取代理配置
            http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
            https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
            
            logger.info(f"初始化飞桨HTTP客户端，代理配置: {'HTTP=' + http_proxy if http_proxy else '无'} / {'HTTPS=' + https_proxy if https_proxy else '无'}")
            
            # 兼容不同版本的httpx
            client_kwargs = {
                "base_url": self.config.BASE_URL,
                "timeout": httpx.Timeout(self.config.REQUEST_TIMEOUT, connect=15.0),
                "headers": {"Content-Type": "application/json"},
            }
            
            # 如果有代理配置，使用mounts（新版httpx）
            if http_proxy or https_proxy:
                try:
                    # 新版httpx使用mounts
                    from httpx import Proxy, AsyncProxyTransport
                    if https_proxy:
                        client_kwargs["proxy"] = Proxy(https_proxy)
                    elif http_proxy:
                        client_kwargs["proxy"] = Proxy(http_proxy)
                except (ImportError, AttributeError):
                    # 旧版httpx使用proxies参数
                    proxies = {}
                    if http_proxy:
                        proxies["http://"] = http_proxy
                    if https_proxy:
                        proxies["https://"] = https_proxy
                    client_kwargs["proxies"] = proxies if proxies else None
            
            self._http_client = httpx.Client(**client_kwargs)
        return self._http_client

    def get_access_token(self) -> Optional[str]:
        """
        获取Access Token

        Returns:
            Access Token字符串，失败返回None
        """
        # 检查缓存
        cached_token = TokenCache.get_token()
        if cached_token:
            return cached_token

        try:
            client = self._get_http_client()
            response = client.get(
                self.config.TOKEN_ENDPOINT,
                params={
                    "grant_type": "client_credentials",
                    "client_id": self.config.API_KEY,
                    "client_secret": self.config.SECRET_KEY
                }
            )
            response.raise_for_status()
            data = response.json()

            access_token = data.get("access_token")
            expires_in = data.get("expires_in", 2592000)  # 默认30天

            if access_token:
                TokenCache.set_token(access_token, expires_in)
                logger.info("成功获取飞桨Access Token")
                return access_token
            else:
                logger.error(f"飞桨Token响应中缺少access_token: {data}")
                return None

        except httpx.ConnectError as e:
            logger.error(f"飞桨API连接失败（网络问题）: {str(e)}")
            logger.error("可能的原因：1) 需要配置代理 2) 防火墙阻止访问 3) API地址错误")
            return None
        except httpx.TimeoutException as e:
            logger.error(f"飞桨API请求超时: {str(e)}")
            return None
        except httpx.HTTPStatusError as e:
            logger.error(f"飞桨API HTTP错误: {e.response.status_code} - {e.response.text}")
            return None
        except Exception as e:
            logger.error(f"获取飞桨Access Token失败: {type(e).__name__}: {str(e)}")
            import traceback
            logger.debug(traceback.format_exc())
            return None

    def parse_resume(self, resume_text: str, file_name: str = "", image_data: Optional[bytes] = None) -> Optional[ResumeParseResponse]:
        """
        调用百度智能结构化API解析简历

        Args:
            resume_text: 简历文本内容（用于降级）
            file_name: 原始文件名
            image_data: 图片/PDF的二进制数据（可选，如果提供则优先使用OCR）

        Returns:
            解析后的简历数据，失败返回None
        """
        # 检查是否启用智能结构化解析
        if not self.config.ENABLE_SMART_STRUCT:
            logger.info("智能结构化解析已禁用")
            return None
        
        # 如果没有图片数据，跳过OCR
        if not image_data:
            logger.info("未提供图片数据，跳过智能结构化解析")
            return None
        
        # 获取Access Token
        access_token = self.get_access_token()
        if not access_token:
            logger.error("无法获取Access Token，降级到本地解析")
            return None

        try:
            import base64
            
            client = self._get_http_client()
            
            # 将图片转为base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # 构建请求体（智能结构化API使用form-data格式）
            data = {
                "image": image_base64,
                "return_relation": "true"  # 返回结构化对应关系
            }

            # 发送请求（注意：智能结构化API使用application/x-www-form-urlencoded）
            response = client.post(
                self.config.SMART_STRUCT_ENDPOINT,
                params={"access_token": access_token},
                data=data,  # 使用data而不是json
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            # 记录响应状态
            logger.info(f"智能结构化API响应: status={response.status_code}")
            
            # 检查状态码
            if response.status_code != 200:
                logger.error(f"智能结构化API HTTP错误: status={response.status_code}")
                logger.error(f"响应内容: {response.text[:1000]}")
                return None
            
            # 检查响应是否为空
            response_text = response.text.strip()
            if not response_text:
                logger.error("智能结构化API返回空响应")
                return None
            
            # 尝试解析JSON
            try:
                result_data = response.json()
            except Exception as e:
                logger.error(f"智能结构化API JSON解析失败: {e}")
                logger.error(f"响应原始内容: {response_text[:1000]}")
                return None
            
            # 检查是否有错误
            error_code = result_data.get("error_code")
            if error_code:
                error_msg = result_data.get("error_msg", "未知错误")
                logger.error(f"智能结构化API返回错误: error_code={error_code}, error_msg={error_msg}")
                return None
            
            # 解析返回的结构化数据
            parsed_data = self._parse_smart_struct_response(result_data)
            
            logger.info(f"✅ 智能结构化解析成功: {file_name or 'unknown'}")
            return parsed_data

        except httpx.TimeoutException:
            logger.error("智能结构化API请求超时，降级到本地解析")
            return None
        except httpx.HTTPStatusError as e:
            logger.error(f"智能结构化API HTTP错误: status={e.response.status_code}")
            return None
        except Exception as e:
            logger.error(f"智能结构化解析异常: {str(e)}", exc_info=True)
            return None

    def _parse_smart_struct_response(self, response_data: dict[str, Any]) -> ResumeParseResponse:
        """
        解析智能结构化API的响应
        
        Args:
            response_data: API返回的完整JSON数据
            
        Returns:
            标准化的简历数据
        """
        try:
            words_result = response_data.get("words_result", {})
            
            # 初始化字段
            name = ""
            phone = ""
            email = ""
            city = ""
            target_role = ""
            target_salary = ""
            skills = []
            educations = []
            projects = []
            
            # 尝试从struct_info中提取（新版API）
            struct_info = words_result.get("struct_info", {})
            groups = struct_info.get("group", [])
            
            if groups:
                logger.info(f"检测到{len(groups)}个结构化组")
                
                # 遍历所有key-value对，提取信息
                for group in groups:
                    key_list = group.get("key", [])
                    value_list = group.get("value", [])
                    
                    if not key_list or not value_list:
                        continue
                    
                    # 提取key和value的文字
                    key_text = "".join([item.get("word", "") for item in key_list]).strip()
                    value_text = "".join([item.get("word", "") for item in value_list]).strip()
                    
                    if not key_text or not value_text:
                        continue
                    
                    # 根据key匹配对应的value
                    if "姓名" in key_text or "名字" in key_text:
                        name = value_text
                    elif "电话" in key_text or "手机" in key_text or "联系方式" in key_text:
                        phone = value_text
                    elif "邮箱" in key_text or "邮件" in key_text or "E-mail" in key_text:
                        email = value_text
                    elif "城市" in key_text or "现居" in key_text or "意向城市" in key_text:
                        city = value_text
                    elif "职位" in key_text or "岗位" in key_text or "求职意向" in key_text:
                        target_role = value_text
                    elif "薪资" in key_text or "期望薪资" in key_text:
                        target_salary = value_text
                    elif "技能" in key_text or "专长" in key_text:
                        # 技能可能是多个，用逗号或顿号分隔
                        skills = [s.strip() for s in re.split(r'[、,，/|；;]', value_text) if s.strip()]
            
            # 如果没有从结构化信息中提取到，尝试从line_info中提取（旧版API）
            line_info = words_result.get("line_info", [])
            if not name and not phone and not email and line_info:
                logger.info("从struct_info未提取到足够信息，尝试从line_info中提取")
                text_lines = [item.get("word", "") for item in line_info if item.get("word")]
                full_text = "\n".join(text_lines)
                
                # 使用简单的规则提取
                import re as regex
                # 提取手机号
                phone_match = regex.search(r'(1[3-9]\d{9})', full_text)
                if phone_match:
                    phone = phone_match.group(1)
                
                # 提取邮箱
                email_match = regex.search(r'[\w.-]+@[\w.-]+\.\w+', full_text)
                if email_match:
                    email = email_match.group(0)
                
                # 提取姓名（通常在第一行或第二行）
                lines = [l.strip() for l in full_text.split('\n') if l.strip()]
                for i, line in enumerate(lines[:3]):
                    if len(line) <= 10 and not any(c.isdigit() for c in line):
                        name = line
                        break
                
                # 提取目标岗位
                role_patterns = [r'意向岗位[:：]?\s*(\S+)', r'求职意向[:：]?\s*(\S+)', r'目标岗位[:：]?\s*(\S+)']
                for pattern in role_patterns:
                    match = regex.search(pattern, full_text)
                    if match:
                        target_role = match.group(1).strip()
                        break
                
                # 提取技能列表（从"相关技能"部分）
                skills_section = regex.search(r'相关技能\s*([\s\S]+?)(?:项目经历|工作经历|$)', full_text)
                if skills_section:
                    skills_text = skills_section.group(1).strip()
                    # 提取编程语言和技能
                    skill_matches = regex.findall(r'(Python|Java|C/C\+\+|SQL|NumPy|Pandas|Scikit-learn|PyTorch|TensorFlow|MySQL|Redis|Docker|Git|Linux|Vue|Spring|Hadoop|Spark)[\s，,]*', skills_text, re.IGNORECASE)
                    skills = list(set(skill_matches))
                
                # 提取教育经历
                edu_pattern = r'(\d{4}\.\d{2}\s*-\s*\d{4}\.\d{2})\s*([\u4e00-\u9fa5]+)\s*\|\s*([\u4e00-\u9fa5]+)'
                edu_matches = regex.findall(edu_pattern, full_text)
                for start_end, school, degree in edu_matches:
                    educations.append({
                        "school": school.strip(),
                        "degree": degree.strip(),
                        "major": "",
                        "start_date": start_end.split('-')[0].strip().replace('.', '-'),
                        "end_date": start_end.split('-')[1].strip().replace('.', '-')
                    })
                
                # 提取专业（如果有）
                major_pattern = r'([\u4e00-\u9fa5]+)\s*\|\s*([\u4e00-\u9fa5]+)\s*\|\s*[\u4e00-\u9fa5]+'
                major_match = regex.search(major_pattern, full_text)
                if major_match and educations:
                    educations[0]["major"] = major_match.group(1).strip()
                
                # 提取项目经历
                project_section = regex.search(r'项目经历\s*([\s\S]+?)(?:相关技能|工作经历|$)', full_text)
                if project_section:
                    project_text = project_section.group(1).strip()
                    # 按项目分隔（通常以•开头）
                    project_blocks = regex.findall(r'•\s*([^\n]+(?:\n(?!\s*•)[^\n]*)*)', project_text)
                    for block in project_blocks[:5]:  # 最多取5个项目
                        # 提取项目名称（通常是第一个冒号前的内容）
                        name_match = regex.match(r'([^\n：:]+)', block)
                        if name_match:
                            proj_name = name_match.group(1).strip()
                            # 提取描述
                            desc_match = regex.search(r'：(.+)', block)
                            proj_desc = desc_match.group(1).strip() if desc_match else block.strip()
                            
                            projects.append({
                                "name": proj_name,
                                "role": "",
                                "highlights": proj_desc
                            })
            
            return ResumeParseResponse(
                name=name or None,
                phone=phone or None,
                email=email or None,
                city=city or None,
                target_role=target_role or None,
                target_salary=target_salary or None,
                skills=skills,
                educations=educations,
                projects=projects,
                work_experiences=[],
                raw_text=None
            )
            
        except Exception as e:
            logger.error(f"解析智能结构化响应失败: {e}", exc_info=True)
            return ResumeParseResponse()

    def _normalize_paddle_response(self, paddle_result: dict[str, Any]) -> ResumeParseResponse:
        """
        将飞桨API响应标准化为项目内部格式

        Args:
            paddle_result: 飞桨API返回的result字段

        Returns:
            标准化的简历数据
        """
        # 基本信息
        basic_info = paddle_result.get("basic_info", {}) or {}
        name = basic_info.get("name", "") or ""
        phone = basic_info.get("phone", "") or ""
        email = basic_info.get("email", "") or ""
        city = basic_info.get("city", "") or ""

        # 求职意向
        intention = paddle_result.get("intention", {}) or {}
        target_role = intention.get("position", "") or ""
        target_salary = intention.get("salary", "") or ""

        # 技能列表
        skills_raw = paddle_result.get("skills", []) or []
        skills = [skill.get("name", "") for skill in skills_raw if skill.get("name")]

        # 教育经历
        educations_raw = paddle_result.get("education", []) or []
        educations = []
        for edu in educations_raw:
            educations.append({
                "school": edu.get("school", "") or "",
                "degree": edu.get("degree", "") or "",
                "major": edu.get("major", "") or "",
                "start_date": edu.get("start_time", "") or "",
                "end_date": edu.get("end_time", "") or ""
            })

        # 项目经历
        projects_raw = paddle_result.get("project", []) or []
        projects = []
        for proj in projects_raw:
            projects.append({
                "name": proj.get("project_name", "") or "",
                "role": proj.get("project_role", "") or "",
                "highlights": proj.get("project_desc", "") or ""
            })

        # 工作经历（如果有的话）
        work_experiences_raw = paddle_result.get("work", []) or []
        work_experiences = []
        for work in work_experiences_raw:
            work_experiences.append({
                "company": work.get("company", "") or "",
                "position": work.get("position", "") or "",
                "start_date": work.get("start_time", "") or "",
                "end_date": work.get("end_time", "") or "",
                "description": work.get("work_desc", "") or ""
            })

        # 原始文本
        raw_text = paddle_result.get("raw_text", "") or ""

        return ResumeParseResponse(
            name=name,
            phone=phone,
            email=email,
            city=city,
            target_role=target_role,
            target_salary=target_salary,
            skills=skills,
            educations=educations,
            projects=projects,
            work_experiences=work_experiences,
            raw_text=raw_text
        )

    def close(self):
        """关闭HTTP客户端"""
        if self._http_client:
            self._http_client.close()
            self._http_client = None


# 全局单例客户端
_paddle_client: Optional[PaddleClient] = None


def get_paddle_client() -> PaddleClient:
    """获取全局飞桨客户端实例"""
    global _paddle_client
    if _paddle_client is None:
        _paddle_client = PaddleClient()
    return _paddle_client


def close_paddle_client():
    """关闭全局飞桨客户端"""
    global _paddle_client
    if _paddle_client:
        _paddle_client.close()
        _paddle_client = None
