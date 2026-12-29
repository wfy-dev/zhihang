package gzu.org.zhihangmanager.common;

/**
 * 权限代码常量类
 * 统一管理所有权限代码，避免硬编码
 */
public final class PermissionCodeConstants {

    // ==================== 系统管理权限 ====================
    
    /** 系统管理 - 用户管理 */
    public static final String SYS_USER_MANAGE = "sys:user:manage";
    /** 系统管理 - 角色管理 */
    public static final String SYS_ROLE_MANAGE = "sys:role:manage";
    /** 系统管理 - 菜单管理 */
    public static final String SYS_MENU_MANAGE = "sys:menu:manage";
    
    // ==================== 企业资质审核权限 ====================
    
    /** 企业资质审核 - 查看列表 */
    public static final String SYS_COMPANY_AUDIT = "sys:company:audit";
    /** 企业资质审核 - 审核操作（高危） */
    public static final String SYS_COMPANY_AUDIT_ACTION = "sys:company:audit_action";
    /** 企业资质审核 - 拉黑下线（高危） */
    public static final String SYS_COMPANY_BLACKLIST = "sys:company:blacklist";
    
    // ==================== 求职者管理权限 ====================
    
    /** 求职者管理 - 查看列表 */
    public static final String SYS_SEEKER_LIST = "sys:seeker:list";
    /** 求职者管理 - 查看详情 */
    public static final String SYS_SEEKER_DETAIL = "sys:seeker:detail";
    /** 求职者管理 - 监控预警 */
    public static final String SYS_SEEKER_MONITOR = "sys:seeker:monitor";
    
    // ==================== 岗位管理权限 ====================
    
    /** 岗位管理 - 审核岗位 */
    public static final String SYS_JOB_AUDIT = "sys:job:audit";
    /** 岗位管理 - 下架岗位（高危） */
    public static final String SYS_JOB_BAN = "sys:job:ban";
    
    // ==================== 客诉仲裁权限 ====================
    
    /** 客诉仲裁 - 查看列表 */
    public static final String SYS_COMPLANT_ARBITRATION = "sys:complaint:arbitration";
    /** 客诉仲裁 - 下发裁决（高危） */
    public static final String SYS_COMPLANT_VERDICT = "sys:complaint:verdict";
    
    // ==================== AI质量监控权限 ====================
    
    /** AI质量监控 - 查看偏差统计 */
    public static final String SYS_AI_QUALITY = "sys:ai:quality";
    /** AI模型管理 - 版本控制 */
    public static final String SYS_AI_MODEL = "sys:ai:model";
    
    // ==================== 题库管理权限 ====================
    
    /** 题库管理 - 查看题库 */
    public static final String SYS_QUESTION_BANK = "sys:question:bank";
    /** 题库管理 - 编辑题目 */
    public static final String SYS_QUESTION_EDIT = "sys:question:edit";
    /** 题库管理 - 删除题目（高危） */
    public static final String SYS_QUESTION_ACTION = "sys:question:action";
    
    // ==================== 内容审核权限 ====================
    
    /** 内容审核 - 经验审核 */
    public static final String SYS_CONTENT_EXPERIENCE = "sys:content:experience";
    /** 内容审核 - 新闻发布 */
    public static final String SYS_CONTENT_NEWS = "sys:content:news";
    
    // ==================== 运维告警权限 ====================
    
    /** 运维告警 - 查看告警 */
    public static final String SYS_OPS_ALERT = "sys:ops:alert";
    /** 运维告警 - 健康监控 */
    public static final String SYS_OPS_HEALTH = "sys:ops:health";
    /** 运维告警 - 备份恢复（高危） */
    public static final String SYS_OPS_BACKUP = "sys:ops:backup";
    
    // ==================== 资源管理权限 ====================
    
    /** 资源管理 - 查看资源 */
    public static final String SYS_RESOURCE_VIEW = "sys:resource:view";
    /** 资源管理 - 编辑资源 */
    public static final String SYS_RESOURCE_EDIT = "sys:resource:edit";
    
    // ==================== 数据大屏权限 ====================
    
    /** 数据大屏 - 查看运营大屏 */
    public static final String SYS_SCREEN_VIEW = "sys:screen:view";
    /** 数据大屏 - 查看安全监控 */
    public static final String SYS_SCREEN_SECURITY = "sys:screen:security";
    /** 数据大屏 - 查看数据分析 */
    public static final String SYS_SCREEN_ANALYTICS = "sys:screen:analytics";
    
    // ==================== 工作台权限 ====================
    
    /** 工作台 - 查看统计数据 */
    public static final String SYS_DASHBOARD_VIEW = "sys:dashboard:view";
    
    // ==================== 外部数据管理权限 ====================
    
    /** 外部数据 - 基础台账导入 */
    public static final String SYS_EXTERNAL_RECORD1_IMPORT = "sys:external:record1:import";
    /** 外部数据 - 基础台账查询 */
    public static final String SYS_EXTERNAL_RECORD1_LIST = "sys:external:record1:list";
    /** 外部数据 - 基础台账匹配用户 */
    public static final String SYS_EXTERNAL_RECORD1_MATCH = "sys:external:record1:match";
    /** 外部数据 - 详细服务台账导入 */
    public static final String SYS_EXTERNAL_RECORD2_IMPORT = "sys:external:record2:import";
    /** 外部数据 - 详细服务台账查询 */
    public static final String SYS_EXTERNAL_RECORD2_LIST = "sys:external:record2:list";
    /** 外部数据 - 详细服务台账匹配用户 */
    public static final String SYS_EXTERNAL_RECORD2_MATCH = "sys:external:record2:match";
    
    // ==================== 数据认领管理权限 ====================
    
    /** 数据认领 - 审核管理 */
    public static final String ADMIN_DATA_CLAIM_REVIEW = "admin:data-claim:review";
    
    // 私有构造函数，防止实例化
    private PermissionCodeConstants() {
        throw new UnsupportedOperationException("常量类不能实例化");
    }
}
