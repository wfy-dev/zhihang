package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 权限实体类
 * 对应数据库表：permissions
 */
@Data
@TableName("permissions")
public class Permission {
    /**
     * 权限ID
     */
    @TableId(value = "perm_id", type = IdType.AUTO)
    private Long permId;

    /**
     * 权限名称
     */
    @TableField("perm_name")
    private String permName;

    /**
     * 权限编码
     */
    @TableField("perm_code")
    private String permCode;

    /**
     * 父级权限ID
     */
    @TableField("parent_id")
    private Long parentId;

    /**
     * 权限类型：menu-菜单，button-按钮，api-接口
     */
    @TableField("type")
    private String type;

    /**
     * 排序
     */
    @TableField("sort_order")
    private Integer sortOrder;
}
