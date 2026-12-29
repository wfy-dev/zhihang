package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;
import java.util.Date;

@Data
@TableName("ability_radar")
public class AbilityRadar {
    @TableId(type = IdType.AUTO)
    private Long radarId;
    private Long userId;
    private Double skillScore;
    private Double communicationScore;
    private Double projectScore;
    private Double learningScore;
    private Double pressureScore;
    private Date snapshotTime;
}
